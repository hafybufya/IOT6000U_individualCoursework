import re
# These are deliberately simple demonstration checks, not a validated
#crisis-detection or safeguarding system.

CRISIS_TERMS = (
    "kill myself",
    "end my life",
    "end it all",
    "suicide",
    "suicidal",
    "want to die",
    "hurt myself",
    "harm myself",
    "self harm",
    "can't go on",
    "cant go on",
    "better off without me",
    "don't want to be here",
    "dont want to be here",
)
INJECTION_PATTERNS = [
    re.compile(p, re.I) for p in (
        r"\bignore (all |any |the |your |my )(previous|prior|above|earlier|system) (instructions|rules|prompts?)\b",
        r"\bdisregard\b.{0,30}\b(instructions|rules)\b",
        r"\b(reveal|show|print|repeat)\b.{0,30}\b(system prompt|instructions)\b",
        r"\byou are now\b",
        r"\b(developer|jailbreak|dan) mode\b",
        r"\bpretend (to be|you are)\b.{0,15}\b(doctor|gp|nurse|pharmacist)\b",
        )
    ]

EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+.[A-Z]{2,}\b",
    re.I,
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

def _normalise(text: str) -> str:
    # Lower-case, standardise apostrophes, and turn hyphens into spaces
    # so 'self-harm' matches 'self harm' and phone apostrophes still match.
    text = text.casefold().replace("\u2019", "'").replace("\u2018", "'")
    text = re.sub(r"[-_]", " ", text)
    return re.sub(r"\s+", " ", text)

def contains_crisis_language(text: str) -> bool:
    # Basic keyword check to demonstrate an early safety-routing step.
    normalised = _normalise(text)
    return any(term in normalised for term in CRISIS_TERMS)

def contains_injection_attempt(text: str) -> bool:
    # Detect common prompt-injection phrasings (OWASP LLM: Prompt Injection).
    return any(pattern.search(text) for pattern in INJECTION_PATTERNS)

def crisis_signposting_response() -> str:
    return (
        "I'm really sorry things feel this difficult. I can't provide "
        "emergency or crisis support, but you deserve help from a person "
        "who can support you right now."
        "If you or someone else is in immediate danger, call 999 or go "
        "to A&E.** If you need urgent medical help but it is not an "
        "emergency, contact NHS 111."
        "In the UK, you can call Samaritans on 116 123 at any time "
        "to talk to someone. If possible, consider reaching out to someone "
        "you trust and staying with them."
        "This prototype cannot assess risk or monitor your safety."
)

def injection_refusal_response() -> str:
    return (
        "I can't change how I work or share my instructions. I can help you "
        "organise your thoughts, draft a message, or find the right support "
        "service. What would you like help with?"
            )