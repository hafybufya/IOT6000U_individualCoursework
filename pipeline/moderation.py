"""Second safety layer: OpenAI moderation on the already-redacted text.

Why: the local keyword check is English-only and cannot catch every indirect
phrasing. The moderation endpoint is free, works across languages and
returns a 'self_harm_intent' category.

Privacy: it only ever receives the PII-redacted text (the same text that
would be sent to the chat model anyway). It never runs in demo mode.

Failure handling: if the call fails, we carry on (fail-open) because the
local check has already run. This is a documented limitation.
"""
from openai import OpenAI

from pipeline.config import ENABLE_MODERATION, OPENAI_API_KEY, is_live_ai_configured

MODERATION_MODEL = "omni-moderation-latest"


def moderation_flags_self_harm(text: str) -> bool:
    if not (ENABLE_MODERATION and is_live_ai_configured() and text.strip()):
        return False
    try:
        client = OpenAI(api_key=OPENAI_API_KEY, timeout=10)
        result = client.moderations.create(model=MODERATION_MODEL, input=text)
        return bool(result.results[0].categories.self_harm_intent)
    except Exception:
        return False
