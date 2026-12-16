import time
from dataclasses import dataclass

from pipeline.config import is_live_ai_configured
from pipeline.guardrails import (
    contains_crisis_language,
    contains_injection_attempt,
    crisis_signposting_response,
    injection_refusal_response,
)
from pipeline.llm import generate_ai_response, generate_demo_response
from pipeline.pii_redaction import redact_pii

ERROR_MESSAGE = (
    "Sorry, I couldn't reach the AI service just now. Please try again later. "
    "If you need urgent help, contact an appropriate health or support service."
)


@dataclass
class PipelineResult:
    route: str            # crisis | injection | demo | ai | error
    redacted_input: str   # exactly what was sent to the AI ("" if nothing was sent)
    response: str
    seconds: float


def run_pipeline(user_message: str) -> PipelineResult:
    start = time.perf_counter()

    def done(route: str, sent: str, response: str) -> PipelineResult:
        return PipelineResult(route, sent, response, round(time.perf_counter() - start, 2))

    # Deterministic local checks run first; nothing leaves the app for these routes.
    if contains_crisis_language(user_message):
        return done("crisis", "", crisis_signposting_response())
    if contains_injection_attempt(user_message):
        return done("injection", "", injection_refusal_response())

    # Only the redacted version is passed to the AI provider.
    safe_message = redact_pii(user_message)

    if not is_live_ai_configured():
        return done("demo", safe_message, generate_demo_response(safe_message))

    try:
        return done("ai", safe_message, generate_ai_response(safe_message))
    except Exception:
        # Do not expose provider error details or secrets in the UI.
        return done("error", safe_message, ERROR_MESSAGE)


def get_assistant_response(user_message: str) -> str:
    """Used by app.py: returns only the response text."""
    return run_pipeline(user_message).response