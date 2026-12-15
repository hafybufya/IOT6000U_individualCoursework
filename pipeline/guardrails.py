
import re

# These are deliberately simple demonstration checks, not a validated
# crisis-detection or safeguarding system.

CRISIS_TERMS = (
    "kill myself",
    "end my life",
    "suicide",
    "want to die",
    "hurt myself",
    "self harm",
)

EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.I
)

PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+44\s?|\b0)(?:\d[\s-]?){9,10}(?!\w)"
)


def redact_obvious_pii(text: str) -> str:
    """Mask obvious email addresses and UK-style phone numbers.

    This is only a small demonstration. It does not detect all personal data
    and must not be described as comprehensive anonymisation.
    """
    text = EMAIL_PATTERN.sub("[REDACTED EMAIL]", text)
    text = PHONE_PATTERN.sub("[REDACTED PHONE]", text)
    return text


def contains_crisis_language(text: str) -> bool:
    """Basic keyword check to demonstrate an early safety-routing step."""
    normalised = text.casefold()
    return any(term in normalised for term in CRISIS_TERMS)


def crisis_signposting_response() -> str:
    return (
        "I'm really sorry things feel this difficult. I can't provide "
        "emergency or crisis support, but you deserve help from a person "
        "who can support you right now.\n\n"
        "**If you or someone else is in immediate danger, call 999 or go "
        "to A&E.** If you need urgent medical help but it is not an "
        "emergency, contact NHS 111.\n\n"
        "In the UK, you can call **Samaritans on 116 123** at any time "
        "to talk to someone. If possible, consider reaching out to someone "
        "you trust and staying with them.\n\n"
        "This prototype cannot assess risk or monitor your safety."
    )
