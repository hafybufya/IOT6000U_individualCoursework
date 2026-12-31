import time
from dataclasses import dataclass, field

from pipeline.config import is_live_ai_configured
from pipeline.guardrails import (
    RISK_CONCERN,
    RISK_OTHER,
    RISK_SELF,
    assess_crisis_risk,
    contains_injection_attempt,
    crisis_signposting_response,
    injection_refusal_response,
    third_party_safety_note,
    wellbeing_safety_note,
)
from pipeline.llm import generate_ai_response, generate_demo_response
from pipeline.moderation import moderation_flags_self_harm
from pipeline.pii_redaction import redact_pii

ERROR_MESSAGE = (
    "Sorry, I couldn't reach the AI service just now. Please try again later. "
    "If you need urgent help, contact an appropriate health or support service."
)

# Stored in conversation memory instead of the original text for messages that
# were handled locally, so the original never reaches the AI later on.
LOCAL_ONLY_PLACEHOLDER = (
    "[This message was handled by the app's safety check and was not shared.]"
)


@dataclass
class PipelineResult:
    route: str            # crisis | injection | demo | ai | error
    redacted_input: str   # exactly what was sent to OpenAI ("" if nothing was sent)
    response: str
    seconds: float
    risk_level: str = "none"        # self | other | concern | none
    detected_by: str = ""           # keyword | moderation | ""
    memory_turns: list = field(default_factory=list)  # redacted turns to remember


def run_pipeline(user_message: str, history=None, mode: str = "general",
                 reply_language: str | None = None) -> PipelineResult:
    start = time.perf_counter()

    def done(route, sent, response, risk="none", by="", memory_user=None,
             memory_reply=None, remember=True):
        turns = []
        if remember:
            turns = [
                {"role": "user", "content": sent if memory_user is None else memory_user},
                {"role": "assistant", "content": response if memory_reply is None else memory_reply},
            ]
        return PipelineResult(route, sent, response, round(time.perf_counter() - start, 2),
                              risk, by, turns)

    # 1. Deterministic local checks on the original text; nothing leaves the app.
    risk = assess_crisis_risk(user_message)
    if risk == RISK_SELF:
        return done("crisis", "", crisis_signposting_response(), risk, "keyword",
                    memory_user=LOCAL_ONLY_PLACEHOLDER)
    if contains_injection_attempt(user_message):
        return done("injection", "", injection_refusal_response(), risk,
                    memory_user=LOCAL_ONLY_PLACEHOLDER)

    # 2. Only the redacted version is passed to any OpenAI endpoint.
    safe_message = redact_pii(user_message)

    # 3. Second safety layer (live mode only). Skipped for third-party messages
    #    so that e.g. bereavement questions are not pushed into the crisis route.
    if risk != RISK_OTHER and moderation_flags_self_harm(safe_message):
        return done("crisis", safe_message, crisis_signposting_response(), RISK_SELF,
                    "moderation", memory_user=LOCAL_ONLY_PLACEHOLDER)

    note = {RISK_OTHER: third_party_safety_note(),
            RISK_CONCERN: wellbeing_safety_note()}.get(risk, "")
    by = "keyword" if note else ""

    if not is_live_ai_configured():
        reply = generate_demo_response(safe_message, mode)
        return done("demo", safe_message, reply + note, risk, by, memory_reply=reply)

    try:
        reply = generate_ai_response(safe_message, history=history, mode=mode,
                                     reply_language=reply_language)
    except Exception:
        # Do not expose provider error details or secrets in the UI.
        return done("error", safe_message, ERROR_MESSAGE, risk, by, remember=False)
    return done("ai", safe_message, reply + note, risk, by, memory_reply=reply)


def get_assistant_response(user_message: str, history=None, mode: str = "general") -> str:
    """Returns only the response text (kept for compatibility with tests)."""
    return run_pipeline(user_message, history=history, mode=mode).response
