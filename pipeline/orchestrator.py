from pipeline.config import is_live_ai_configured
from pipeline.guardrails import (
    contains_crisis_language,
    crisis_signposting_response,
    redact_obvious_pii,
)
from pipeline.llm import generate_ai_response, generate_demo_response


def get_assistant_response(user_message: str) -> str:
    """Run the prototype's simple input-to-response pipeline."""
    if contains_crisis_language(user_message):
        return crisis_signposting_response()

    # The original text is not stored by this function. Only the redacted
    # version is passed to the AI provider.
    safe_message = redact_obvious_pii(user_message)

    if not is_live_ai_configured():
        return generate_demo_response(safe_message)

    try:
        return generate_ai_response(safe_message)
    except Exception:
        # Do not expose provider error details or secrets in the UI.
        return (
            "Sorry, I couldn't reach the AI service just now. "
            "Please try again later. If you need urgent help, contact "
            "an appropriate health or support service."
        )
