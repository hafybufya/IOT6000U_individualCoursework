import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()


def is_live_ai_configured() -> bool:
    """Return True when an API key has been configured."""
    return bool(OPENAI_API_KEY)
