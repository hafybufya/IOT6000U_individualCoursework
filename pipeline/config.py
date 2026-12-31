import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

# Conversation memory: how many earlier messages (user + assistant) are sent
# with each new request. 12 = the last 6 exchanges. Keeps cost predictable.
MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", "12"))

# Second safety layer: OpenAI's free moderation endpoint, used only on the
# already-redacted text when live AI is configured. Set to "false" to disable.
ENABLE_MODERATION = os.getenv("ENABLE_MODERATION", "true").strip().lower() in ("1", "true", "yes")


def is_live_ai_configured() -> bool:
    """Return True when an API key has been configured."""
    return bool(OPENAI_API_KEY)
