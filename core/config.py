import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv

# Load .env file
load_dotenv()


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, "").strip())
    except (TypeError, ValueError):
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, "").strip())
    except (TypeError, ValueError):
        return default


class Settings:
    PROJECT_NAME: str = "French Tutor API"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"

    # Base Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    STATIC_DIR: Path = BASE_DIR / "static"
    TEMPLATE_DIR: Path = BASE_DIR / "templates"
    SUBMISSIONS_DIR: Path = BASE_DIR / "submissions"
    AUDIO_DIR: Path = SUBMISSIONS_DIR / "audio"
    TTS_DIR: Path = SUBMISSIONS_DIR / "tts"

    # Database
    DB_NAME: str = "french_tutor.db"

    # API Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # LLM (DeepSeek through an OpenAI-compatible endpoint)
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.cline.bot/api/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "cline-pass/deepseek-v4.1-flash")
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")

    # --- TTS ---------------------------------------------------------------
    # edge = default engine, piper = offline fallback
    TTS_ENGINE: str = os.getenv("TTS_ENGINE", "edge").strip().lower()
    TTS_FALLBACK: str = os.getenv("TTS_FALLBACK", "piper").strip().lower()
    TTS_VOICE: str = os.getenv("TTS_VOICE", "fr-FR-DeniseNeural")
    TTS_VOICE_F: str = os.getenv("TTS_VOICE_F", "fr-FR-DeniseNeural")
    TTS_VOICE_M: str = os.getenv("TTS_VOICE_M", "fr-FR-HenriNeural")
    TTS_RATE: str = os.getenv("TTS_RATE", "+0%")
    TTS_SLOW_RATE: str = os.getenv("TTS_SLOW_RATE", "-15%")
    TTS_CACHE_ENABLED: bool = _env_bool("TTS_CACHE_ENABLED", True)
    TTS_CACHE_DIR: Path = Path(
        os.getenv("TTS_CACHE_DIR", str(BASE_DIR / "audio_cache"))
    )
    TTS_MAX_CHARS: int = _env_int("TTS_MAX_CHARS", 1500)

    # --- Piper (offline fallback) ------------------------------------------
    PIPER_VOICE: str = os.getenv("PIPER_VOICE", "fr_FR-siwis-medium")
    PIPER_MODEL_DIR: Path = Path(
        os.getenv("PIPER_MODEL_DIR", str(BASE_DIR / "models" / "piper"))
    )
    PIPER_AUTO_DOWNLOAD: bool = _env_bool("PIPER_AUTO_DOWNLOAD", True)

    # --- STT (local faster-whisper) ----------------------------------------
    STT_MODEL: str = os.getenv("STT_MODEL", "large-v3-turbo")
    STT_DEVICE: str = os.getenv("STT_DEVICE", "cuda").strip().lower()
    STT_COMPUTE: str = os.getenv("STT_COMPUTE", "int8_float16").strip()
    STT_CPU_COMPUTE: str = os.getenv("STT_CPU_COMPUTE", "int8").strip()
    STT_LANGUAGE: str = os.getenv("STT_LANGUAGE", "fr")
    STT_BEAM_SIZE: int = _env_int("STT_BEAM_SIZE", 5)
    STT_LOW_CONFIDENCE: float = _env_float("STT_LOW_CONFIDENCE", 0.8)
    STT_VAD_FILTER: bool = _env_bool("STT_VAD_FILTER", False)
    STT_MODEL_DIR: Path = Path(
        os.getenv("STT_MODEL_DIR", str(BASE_DIR / "models" / "faster-whisper"))
    )
    STT_WARMUP: bool = _env_bool("STT_WARMUP", True)

    # App Settings
    DEV_MODE: bool = os.getenv("DEV_MODE", "false").lower() == "true"

    # CORS
    CORS_ORIGINS: List[str] = ["*"]


settings = Settings()

# Ensure directories exist
settings.STATIC_DIR.mkdir(exist_ok=True)
settings.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
settings.TTS_DIR.mkdir(parents=True, exist_ok=True)
settings.TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
