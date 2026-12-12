from fastapi import APIRouter, HTTPException

from models.brief import BriefRequest, ParsedBrief
from services.brief_parser import parse_brief

router = APIRouter(prefix="/brief", tags=["brief"])


@router.post("/parse", response_model=ParsedBrief)
def parse(req: BriefRequest) -> ParsedBrief:
    try:
        return parse_brief(req.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Brief parse failed: {e}") from e
