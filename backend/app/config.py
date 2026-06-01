import os
from dataclasses import dataclass


def _env_bool(key: str, default: str = "false") -> bool:
    return os.getenv(key, default).lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class Settings:
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen2.5:32b")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    debate_rounds: int = int(os.getenv("DEBATE_ROUNDS", "5"))
    min_debate_rounds: int = int(os.getenv("MIN_DEBATE_ROUNDS", "1"))
    max_debate_rounds: int = int(os.getenv("MAX_DEBATE_ROUNDS", "10"))
    max_content_chars: int = int(os.getenv("MAX_CONTENT_CHARS", "48000"))
    max_upload_bytes: int = int(os.getenv("MAX_UPLOAD_BYTES", str(15 * 1024 * 1024)))
    session_ttl_seconds: int = int(os.getenv("SESSION_TTL_SECONDS", "3600"))
    agent_max_retries: int = int(os.getenv("AGENT_MAX_RETRIES", "2"))
    rate_limit_per_minute: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))
    ollama_timeout_seconds: float = float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "300"))
    use_ollama_stream: bool = _env_bool("USE_OLLAMA_STREAM", "true")


settings = Settings()
