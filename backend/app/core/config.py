from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env", override=False)


@dataclass(frozen=True)
class AISettings:
    mode: str
    api_key: str
    base_url: str
    model: str


def get_ai_settings() -> AISettings:
    return AISettings(
        mode=os.getenv("AI_MODE", "mock").strip().lower(),
        api_key=os.getenv("AI_API_KEY", "").strip(),
        base_url=os.getenv("AI_BASE_URL", "").strip(),
        model=os.getenv("AI_MODEL", "").strip(),
    )


def get_database_path() -> Path:
    configured = os.getenv("QUOTE_DB_PATH")
    if configured:
        return Path(configured).expanduser().resolve()
    return BACKEND_DIR / "data" / "quotes.db"
