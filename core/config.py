import os
from pathlib import Path
from typing import Dict, List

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


def load_secret_file(path_value: str | os.PathLike[str]) -> str:
    """Read a secret from a local file that stays out of git.

    The value is never logged. Missing or unreadable files simply yield an empty
    string so the app can start without a key.
    """
    try:
        path = Path(path_value)
        if path.is_file():
            return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""
    return ""


def _llm_key_file_default(filename: str = "api.key") -> str:
    return str(Path(__file__).resolve().parent.parent / "data" / filename)


_KEY_FILE_CACHE: Dict[str, str] = {}


def _load_key_file(path_value: str | os.PathLike[str]) -> str:
    """Read the DPAPI-encrypted key file (empty string when absent/unreadable)."""
    from core import secrets

    path = Path(path_value)
    cached = _KEY_FILE_CACHE.get(str(path))
    if cached is not None:
        return cached
    value = secrets.load_encrypted(path)
    _KEY_FILE_CACHE[str(path)] = value
    return value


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

    # API Keys (the LLM key is handled below by the LLM block)

    # LLM (DeepSeek through the Deploy OpenAI-compatible gateway, pay as you go)
    # Endpoint: POST {LLM_BASE_URL}/chat/completions (OpenAI chat completions).
    # Key resolution order:
    #   1. LLM_API_KEY environment variable (shell / CI only, never in a file)
    #   2. data/api.key  - DPAPI-encrypted, readable only by this Windows user
    #   3. data/api.txt  - legacy plaintext (migrate with tools/set_api_key.py)
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.deploy.com/api/v1")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "deepseek-ai/deepseek-v4.1-flash-1214")
    LLM_KEY_FILE: Path = Path(
        os.getenv("LLM_KEY_FILE") or _llm_key_file_default("api.key")
    )
    LLM_API_KEY_FILE: Path = Path(
        os.getenv("LLM_API_KEY_FILE") or _llm_key_file_default("api.txt")
    )
    LLM_API_KEY: str = (
        os.getenv("LLM_API_KEY", "").strip()
        or _load_key_file(LLM_KEY_FILE)
        or load_secret_file(LLM_API_KEY_FILE)
    )
    LLM_API_KEY_SOURCE: str = (
        "env" if os.getenv("LLM_API_KEY", "").strip()
        else ("dpapi" if _load_key_file(LLM_KEY_FILE) else ("file" if LLM_API_KEY else ""))
    )
    #: Kill-switch: "true" hides the key from the app (tests, offline demos).
    LLM_DISABLED: bool = os.getenv("LLM_DISABLED", "").strip().lower() in {"1", "true", "yes", "on"}

    # --- TTS ---------------------------------------------------------------
    # edge = default engine, pocket = local/GPU engine and fallback
    TTS_ENGINE: str = os.getenv("TTS_ENGINE", "edge").strip().lower()
    TTS_FALLBACK: str = os.getenv("TTS_FALLBACK", "pocket").strip().lower()
    TTS_VOICE: str = os.getenv("TTS_VOICE", "fr-FR-DeniseNeural")
    TTS_VOICE_F: str = os.getenv("TTS_VOICE_F", "fr-FR-DeniseNeural")
    TTS_VOICE_M: str = os.getenv("TTS_VOICE_M", "fr-FR-HenriNeural")
    TTS_RATE: str = os.getenv("TTS_RATE", "+0%")
    TTS_RATE_FALLBACK: str = os.getenv("TTS_RATE_FALLBACK", "edge").strip().lower()
    #: bake = synthesise at normal speed and time-stretch the audio here, so the
    #: slowness is inside the file and no browser can ignore it (default);
    #: playback = synthesise at normal speed, client applies the playback rate;
    #: engine = hand a slowed request to TTS_RATE_FALLBACK (network dependent).
    TTS_SLOW_STRATEGY: str = os.getenv("TTS_SLOW_STRATEGY", "bake").strip().lower()
    TTS_SLOW_RATE: str = os.getenv("TTS_SLOW_RATE", "-25%")
    #: Pocket TTS samples every take, so the same sentence comes back at a
    #: different speed each time (measured 13-20 letters/second on day 51).
    #: Normalising every take towards TTS_TEMPO_TARGET keeps the lesson even;
    #: the factor is clamped so WSOLA stays transparent.
    TTS_TEMPO_NORMALIZE: bool = _env_bool("TTS_TEMPO_NORMALIZE", True)
    TTS_TEMPO_TARGET: float = _env_float("TTS_TEMPO_TARGET", 16.0)
    TTS_TEMPO_MIN_FACTOR: float = _env_float("TTS_TEMPO_MIN_FACTOR", 0.85)
    TTS_TEMPO_MAX_FACTOR: float = _env_float("TTS_TEMPO_MAX_FACTOR", 1.25)
    TTS_CACHE_ENABLED: bool = _env_bool("TTS_CACHE_ENABLED", True)
    TTS_CACHE_DIR: Path = Path(
        os.getenv("TTS_CACHE_DIR", str(BASE_DIR / "audio_cache"))
    )
    TTS_MAX_CHARS: int = _env_int("TTS_MAX_CHARS", 1500)
    #: Load the local model at startup so the first "listen" click is not slow.
    TTS_WARMUP: bool = _env_bool("TTS_WARMUP", True)

    # --- Piper (legacy, off by default) ------------------------------------
    # Pocket TTS replaced it: same offline idea, far better voice. Enable only
    # on a machine with neither network nor a working Pocket install.
    PIPER_ENABLED: bool = _env_bool("PIPER_ENABLED", False)
    PIPER_VOICE: str = os.getenv("PIPER_VOICE", "fr_FR-siwis-medium")
    PIPER_MODEL_DIR: Path = Path(
        os.getenv("PIPER_MODEL_DIR", str(BASE_DIR / "models" / "piper"))
    )
    PIPER_AUTO_DOWNLOAD: bool = _env_bool("PIPER_AUTO_DOWNLOAD", True)

    # --- STT (local; engine chosen below) ----------------------------------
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

    # --- STT engine selection: kyutai (default) | faster-whisper (legacy) --
    # Kyutai STT replaced faster-whisper: same offline idea, better on French
    # learner speech. Whisper stays for comparison tools (verify_kyutai.py) and
    # for a machine where the Kyutai model cannot run — set WHISPER_ENABLED=true.
    STT_ENGINE: str = os.getenv("STT_ENGINE", "kyutai").strip().lower()
    WHISPER_ENABLED: bool = _env_bool("WHISPER_ENABLED", False)

    # --- Kyutai STT (delayed streams modeling) -----------------------------
    KYUTAI_MODEL: str = os.getenv("KYUTAI_MODEL", "kyutai/stt-1b-en_fr").strip()
    KYUTAI_DEVICE: str = os.getenv("KYUTAI_DEVICE", "cuda").strip().lower()
    KYUTAI_DTYPE: str = os.getenv("KYUTAI_DTYPE", "bfloat16").strip()

    # --- Silero VAD (speech detection in front of Kyutai) ------------------
    # moshi ships no VAD and Kyutai has no VAD model, so the streaming decoder
    # is handed the whole file: silence around the sentence costs latency and
    # invites invented words.
    STT_VAD: bool = _env_bool("STT_VAD", True)
    STT_VAD_THRESHOLD: float = _env_float("STT_VAD_THRESHOLD", 0.5)
    STT_VAD_MIN_SPEECH_MS: int = _env_int("STT_VAD_MIN_SPEECH_MS", 250)
    #: Padding kept around a detected span: cutting close to the onset eats the
    #: first consonant ("Je cherche" -> "cherche").
    STT_VAD_PAD_MS: int = _env_int("STT_VAD_PAD_MS", 250)
    STT_VAD_MODEL: str = os.getenv("STT_VAD_MODEL", "").strip()

    # --- Kyutai Pocket TTS (CPU only, no speaking-rate control) ------------
    POCKET_ENABLED: bool = _env_bool("POCKET_ENABLED", True)
    POCKET_LANGUAGE: str = os.getenv("POCKET_LANGUAGE", "french").strip()
    #: Female / male defaults used when a request falls back to pocket. The ids
    #: are measured French voices, then picked by ear (see tools/probe_voices.py).
    POCKET_VOICE_F: str = os.getenv("POCKET_VOICE_F", "pocket-fr-anna").strip()
    POCKET_VOICE_M: str = os.getenv("POCKET_VOICE_M", "pocket-fr-charles").strip()
    POCKET_CLONE_WAV: str = os.getenv("POCKET_CLONE_WAV", "").strip()
    POCKET_QUANTIZE: bool = _env_bool("POCKET_QUANTIZE", False)
    #: auto (default) uses the GPU when torch sees one: 4.1x real time vs
    #: 2.5x on the CPU, ~450 MB of VRAM. cpu is the explicit opt-out.
    POCKET_DEVICE: str = os.getenv("POCKET_DEVICE", "auto").strip()

    # --- Shared model cache for the Kyutai engines (gitignored models/) ----
    MODELS_DIR: Path = Path(os.getenv("MODELS_DIR", str(BASE_DIR / "models")))
    MODELS_HF_HOME: Path = Path(os.getenv("HF_HOME", str(MODELS_DIR / "huggingface")))

    # App Settings
    DEV_MODE: bool = os.getenv("DEV_MODE", "false").lower() == "true"

    # CORS
    CORS_ORIGINS: List[str] = ["*"]

    def __repr__(self) -> str:
        """Never print secrets, whatever gets logged."""
        return (
            "Settings("
            f"LLM_MODEL={self.LLM_MODEL!r}, LLM_BASE_URL={self.LLM_BASE_URL!r}, "
            f"LLM_API_KEY={'set' if self.LLM_API_KEY else 'unset'}"
            f"{' from ' + self.LLM_API_KEY_SOURCE if self.LLM_API_KEY_SOURCE else ''}, "
            f"TTS_ENGINE={self.TTS_ENGINE!r}, STT_MODEL={self.STT_MODEL!r})"
        )

    @property
    def has_llm_key(self) -> bool:
        return bool(self.LLM_API_KEY)


settings = Settings()

# Ensure directories exist
settings.STATIC_DIR.mkdir(exist_ok=True)
settings.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
settings.TTS_DIR.mkdir(parents=True, exist_ok=True)
settings.TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
settings.MODELS_HF_HOME.mkdir(parents=True, exist_ok=True)
