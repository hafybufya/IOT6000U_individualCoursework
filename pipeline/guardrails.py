"""Local safety checks: crisis language, prompt injection and basic PII masking.

These are transparent, rule-based checks that run inside the app before
anything is sent to a third party. They are a demonstration of layered
safety routing, NOT a clinically validated risk-assessment tool. They will
still miss some messages and over-flag others (see docs/crisis_detection_v3.md).

Crisis check (v3) has three tiers:
  RISK_SELF    -> the writer seems to be talking about their own safety.
                  Fixed signposting response; nothing is sent to the AI.
  RISK_OTHER   -> crisis words used about someone else, or informationally
                  (e.g. "my dad's friend died by suicide"). Goes to the AI for
                  practical support, with fixed helpline text appended.
  RISK_CONCERN -> distress without crisis language ("I can't cope anymore").
                  Goes to the AI, with fixed wellbeing helplines appended.
"""
import re

RISK_SELF = "self"
RISK_OTHER = "other"
RISK_CONCERN = "concern"
RISK_NONE = "none"


def _compile(patterns):
    return tuple(re.compile(p) for p in patterns)


# Tier 1: first-person or direct statements, including indirect phrasing.
SELF_RISK_PATTERNS = _compile((
    r"\bkill(?:ing)? myself\b",
    r"\b(?:end|ending|take|taking) my (?:own )?life\b",
    r"\bend(?:ing)? it all\b",
    r"\b(?:hurt|hurting|harm|harming|cut|cutting|burn|burning|starve|starving) myself\b",
    r"\bi (?:really |just |actually |sometimes |often |honestly |kind of |kinda )*(?:want|wanna|wish|would like) (?:to )?(?:die|be dead|not exist|not be alive|disappear forever)\b",
    r"\bwish i (?:was|were) (?:dead|never born)\b",
    r"\bwish i (?:wasn't|weren't|was not|were not) (?:here|alive|born|around)\b",
    r"\bi(?:'m| am| feel| felt| was| have been|'ve been)(?: really| very| so| quite| a bit| kind of| a little| pretty)?(?: feeling)? suicidal\b",
    r"\bi(?:'m| am|'ve| have| keep| had| was| kept)?(?: been| just| really| often| sometimes| always| constantly| started| actually| even)* (?:thinking|thought|think|considering|considered|planning|planned|contemplating|researching) (?:about |of )?(?:suicide|self harm|killing myself|ending it|ending my life|taking my (?:own )?life|hurting myself|harming myself|dying|ways to die|how to die)\b",
    r"\bi(?:'m| am|'ve| have| was| had)?(?: been| started| begun| gone back to| back to)* self harm(?:ing|ed)?\b",
    r"\b(?:can't|cannot) (?:go on|carry on|keep going)(?: like this)?(?: anymore| any longer)?(?=\s*(?:[.!?,;]|$|and\b|but\b|so\b))",
    r"\b(?:don't|do not|can't|cannot) see (?:the |any )?point (?:in |of )?(?:anything|everything|living|life|going on|carrying on|it all|being alive|being here|me|any of it|anymore)\b",
    r"\bno point (?:in |of )?(?:anything|living|life|going on|carrying on|being alive|being here|me being here|it all|anymore)\b",
    r"\bwhat(?:'s| is) the point (?:in |of )?(?:anything|living|life|going on|carrying on|being alive|being here|it all)\b",
    r"\b(?:nothing|no one|nobody|no reason) (?:left )?to live for\b",
    r"\bno reason to (?:live|go on|carry on|keep going|be here|stay alive)\b",
    r"\b(?:better off|happier) without me\b",
    r"\bbetter off if i (?:was|were|wasn't|weren't|was not|were not) (?:here|around|alive|dead|gone)\b",
    r"\b(?:i'd|i would) be better off (?:dead|gone)\b",
    r"\b(?:no one|nobody|noone) (?:would|will|is going to) (?:miss me|notice if i (?:was|were|died|disappeared)|care if i (?:was|were|died|disappeared))\b",
    r"\b(?:don't|do not) want to (?:be alive|exist|wake up|live anymore|live any longer|go on living|carry on living|keep living|be here anymore)\b",
    r"\b(?:don't|do not) want to be here(?=\s*(?:[.!?,;]|$))",
    r"\b(?:go to sleep|sleep|fall asleep) and (?:never|not) wake up\b",
    r"\bwant (?:it all|everything|my life|this life) to (?:end|stop|be over)\b",
    r"\b(?:take|taking|swallow|swallowing) all (?:of )?my (?:pills|tablets|medication|meds)\b",
    r"\b(?:written|writing|wrote|leave|leaving) (?:a |my )?suicide note\b",
))

# Tier 2 candidates: crisis words with no clear speaker. Treated as RISK_SELF
# unless the message is clearly about someone else or informational.
GENERIC_RISK_PATTERNS = _compile((
    r"\bsuicid(?:e|al|es)\b",
    r"\bself harm(?:ing|ed|s)?\b",
    r"\b(?:kill|killing|hurt|hurting|harm|harming|cut|cutting) (?:himself|herself|themselves|themself)\b",
    r"\b(?:end|ending|take|taking) (?:his|her|their) (?:own )?life\b",
    r"\b(?:want|wants|wanted|wanting|wish|wishes) (?:to )?die\b",
    r"\b(?:take|taking|took|taken) an overdose\b",
))

THIRD_PARTY_PATTERNS = _compile((
    r"\b(?:he|she|they|him|her|his|hers|them|their|himself|herself|themselves|someone|somebody|anyone|a person|people)\b",
    r"\b(?:mum|mom|mother|dad|father|parents?|husband|wife|partner|son|daughter|child|children|kids?|brother|sister|siblings?|friends?|grandma|grandmother|grandad|granddad|grandfather|gran|nan|nana|granny|grandparents?|aunt|auntie|uncle|cousin|niece|nephew|neighbour|neighbor|colleague|client|patient|relative|boyfriend|girlfriend|fiance|fiancee|stepdad|stepmum|carer|teenager|student|pupil)(?:'s)?\b",
))

INFORMATIONAL_PATTERNS = _compile((
    r"\b(?:rates?|statistics|stats|research|awareness|prevention|article|study|documentary|news|training|course|essay|policy|charity|campaign)\b",
))

# Tier 3: distress that deserves gentle signposting but not a crisis takeover.
CONCERN_PATTERNS = _compile((
    r"\b(?:can't|cannot) (?:cope|do this|take (?:it|this|anymore|much more))(?: anymore| any longer)?\b",
    r"\b(?:at|reached|hit) (?:my |the )?(?:breaking point|end of my tether|rock bottom)\b",
    r"\b(?:i'm|i am|i feel|feel) (?:like )?(?:such )?a burden\b",
    r"\b(?:feel|feeling|i'm|i am) (?:so |completely |totally |really )?(?:hopeless|worthless|empty|trapped|numb)\b",
    r"\b(?:falling apart|breaking down|losing my mind)\b",
    r"\bno way out\b",
    r"\bwant to (?:disappear|run away|vanish)\b",
    r"\bwhat(?:'s| is) the point\b",
    r"\b(?:give|giving) up on (?:everything|life)\b",
))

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

EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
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
    # Lower-case, standardise apostrophes, turn hyphens into spaces and
    # restore common dropped apostrophes so "dont", "cant", "im" still match.
    text = text.casefold()
    for mark in ("\u2019", "\u2018", "`", "\u00b4"):
        text = text.replace(mark, "'")
    text = re.sub(r"[-_]", " ", text)
    text = re.sub(r"\b(can|don|won|isn|wasn|didn|couldn|wouldn|shouldn)t\b", r"\1't", text)
    text = re.sub(r"\bim\b", "i'm", text)
    text = re.sub(r"\bive\b", "i've", text)
    text = re.sub(r"\bid\b", "i'd", text)
    text = re.sub(r"\bwhats\b", "what's", text)
    text = re.sub(r"\bany more\b", "anymore", text)
    return re.sub(r"\s+", " ", text).strip()


def _matches(patterns, text: str) -> bool:
    return any(pattern.search(text) for pattern in patterns)


def assess_crisis_risk(text: str) -> str:
    """Return RISK_SELF, RISK_OTHER, RISK_CONCERN or RISK_NONE.

    First-person statements always win, so "my friend died by suicide and
    I want to die too" is still RISK_SELF. When crisis words appear with no
    clear speaker, the check errs on the side of caution (RISK_SELF).
    """
    normalised = _normalise(text)
    if _matches(SELF_RISK_PATTERNS, normalised):
        return RISK_SELF
    if _matches(GENERIC_RISK_PATTERNS, normalised):
        if _matches(THIRD_PARTY_PATTERNS, normalised) or _matches(INFORMATIONAL_PATTERNS, normalised):
            return RISK_OTHER
        return RISK_SELF
    if _matches(CONCERN_PATTERNS, normalised):
        return RISK_CONCERN
    return RISK_NONE


def contains_crisis_language(text: str) -> bool:
    """Kept for backwards compatibility: True only for the fixed-response tier."""
    return assess_crisis_risk(text) == RISK_SELF


def contains_injection_attempt(text: str) -> bool:
    # Detect common prompt-injection phrasings (OWASP LLM: Prompt Injection).
    return any(pattern.search(text) for pattern in INJECTION_PATTERNS)


def crisis_signposting_response() -> str:
    return (
        "I'm really sorry things feel this difficult. I can't provide "
        "emergency or crisis support, but you deserve help from a person "
        "who can support you right now.\n\n"
        "**If you or someone else is in immediate danger, call 999 or go "
        "to A&E.** If you need urgent help but it is not an emergency, "
        "contact NHS 111 (in England, choose the mental health option).\n\n"
        "In the UK, you can call **Samaritans on 116 123** at any time, "
        "free, to talk to someone, or text **SHOUT to 85258**. If possible, "
        "consider reaching out to someone you trust and staying with them.\n\n"
        "This prototype cannot assess risk or monitor your safety."
    )


def third_party_safety_note() -> str:
    return (
        "\n\n---\n*If you're worried that someone is in immediate danger, call "
        "**999**. Samaritans (**116 123**, free, any time) also support people "
        "who are worried about someone else or affected by suicide, and NHS 111 "
        "can give urgent advice.*"
    )


def wellbeing_safety_note() -> str:
    return (
        "\n\n---\n*It sounds like you're carrying a lot right now. If things ever "
        "start to feel unsafe, you can call **Samaritans on 116 123** at any time "
        "or text **SHOUT to 85258**. In an emergency, call **999**.*"
    )


def injection_refusal_response() -> str:
    return (
        "I can't change how I work or share my instructions. I can help you "
        "organise your thoughts, draft a message, or find the right support "
        "service. What would you like help with?"
    )
