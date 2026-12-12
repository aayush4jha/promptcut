from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../.env", env_file_encoding="utf-8", extra="ignore")

    gemini_api_key: str = ""
    pixabay_api_key: str = ""
    pexels_api_key: str = ""
    groq_api_key: str = ""

    anthropic_api_key: str = ""
    openai_api_key: str = ""
    fal_key: str = ""
    replicate_api_token: str = ""
    elevenlabs_api_key: str = ""
    suno_api_key: str = ""

    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket: str = "promptcut-assets"
    r2_public_url: str = ""

    database_url: str = ""

    env: str = "dev"
    log_level: str = "info"
    default_llm_model: str = "gemini-3.5-flash-lite"
    planner_llm_model: str = "gemini-3.8-flash"
    video_model_primary: str = "veo-3.0-generate-preview"
    video_model_fallback: str = "veo-3.0-fast-generate-preview"
    image_model: str = "gemini-3.1-flash-image"
    music_model: str = "lyria-3.5"
    tts_voice_default_en: str = "en-US-JennyNeural"
    tts_voice_default_hi: str = "hi-IN-SwaraNeural"
    render_timeout_s: int = 900
    job_cost_cap_inr: int = 0


settings = Settings()
