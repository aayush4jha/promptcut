"""Object storage abstraction. Default backend: Cloudflare R2 (S3-compatible)."""

from pathlib import Path

import boto3
from botocore.client import Config

from config import settings


def _client():
    return boto3.client(
        "s3",
        endpoint_url=f"https://{settings.r2_account_id}.r2.cloudflarestorage.com",
        aws_access_key_id=settings.r2_access_key_id,
        aws_secret_access_key=settings.r2_secret_access_key,
        config=Config(signature_version="s3v4"),
        region_name="auto",
    )


def upload_file(local_path: Path, key: str, content_type: str = "video/mp4") -> str:
    client = _client()
    client.upload_file(
        str(local_path),
        settings.r2_bucket,
        key,
        ExtraArgs={"ContentType": content_type, "ACL": "public-read"},
    )
    base = settings.r2_public_url.rstrip("/")
    return f"{base}/{key}"


def presign_url(key: str, expires_s: int = 3600) -> str:
    client = _client()
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.r2_bucket, "Key": key},
        ExpiresIn=expires_s,
    )
