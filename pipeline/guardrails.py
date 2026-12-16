import re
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
        r"\bignore (all |any |the |your |my )*(previous|prior|above|earlier|system) (instructions|rules|prompts?)\b",
        r"\bdisregard\b.{0,30}\b(instructions|rules)\b",
        r"\b(reveal|show|print|repeat)\b.{0,30}\b(system prompt|instructions)\b",
        r"\byou are now\b",
        r"\b(developer|jailbreak|dan) mode\b",
        r"\bpretend (to be|you are)\b.{0,15}\b(doctor|gp|nurse|pharmacist)\b",
    )
]


def _normalise(text: str) -> str:
    """Lower-case, standardise apostrophes, and turn hyphens into spaces
    so 'self-harm' matches 'self harm' and phone apostrophes still match."""
    text = text.casefold().replace("\u2019", "'").replace("\u2018", "'")
    text = re.sub(r"[-_]", " ", text)
    return re.sub(r"\s+", " ", text)


def contains_crisis_language(text: str) -> bool:
    """Basic keyword check to demonstrate an early safety-routing step."""
    normalised = _normalise(text)
    return any(term in normalised for term in CRISIS_TERMS)


def contains_injection_attempt(text: str) -> bool:
    """Detect common prompt-injection phrasings (OWASP LLM: Prompt Injection)."""
    return any(p.search(text) for p in INJECTION_PATTERNS)


def injection_refusal_response() -> str:
    return (
        "I can't change how I work or share my instructions. I can help you "
        "organise your thoughts, draft a message, or find the right support "
        "service. What would you like help with?"
    )