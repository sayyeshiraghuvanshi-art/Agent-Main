"""
Configuration management for openenv-email-triage.

Reads settings from environment variables with sensible defaults.
No external API keys required — uses the local AI API server.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Central configuration object."""

    # Local AI API (runs on port 8001)
    local_ai_url: str = os.getenv("LOCAL_AI_URL", "http://localhost:8001")

    # Environment behaviour
    max_steps_per_episode: int = int(os.getenv("MAX_STEPS", "10"))
    random_seed: int = int(os.getenv("RANDOM_SEED", "42"))

    # Server
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "7860"))

    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
