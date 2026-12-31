"""Text-to-speech preparation (pure Python, no Streamlit, easy to unit test).

The app reads replies aloud with the browser's built-in Web Speech API.
This module turns the on-screen reply into text that sounds natural when
spoken, and picks a language code for the voice.

Privacy: the reply is already generated from redacted text. The UI only
uses on-device voices (see ui/speech.py), so the text is not sent anywhere.
"""
import re

# Placeholders from pii_redaction.py, replaced with natural spoken wording.
SPOKEN_PLACEHOLDERS = {
    "[REDACTED NAME]": "the person you mentioned",
    "[REDACTED EMAIL]": "your email address",
    "[REDACTED PHONE]": "the phone number",
    "[REDACTED LOCATION]": "the place you mentioned",
    "[REDACTED NHS NUMBER]": "the NHS number",
    "[REDACTED POSTCODE]": "the postcode",
}

# BCP-47 codes for the reply languages offered in the Translation Lounge.
LANGUAGE_CODES = {
    "English": "en-GB",
    "Arabic": "ar-SA",
    "Bengali": "bn-IN",
    "Chinese (Simplified)": "zh-CN",
    "French": "fr-FR",
    "Gujarati": "gu-IN",
    "Polish": "pl-PL",
    "Portuguese": "pt-PT",
    "Punjabi": "pa-IN",
    "Romanian": "ro-RO",
    "Somali": "so-SO",
    "Spanish": "es-ES",
    "Turkish": "tr-TR",
    "Ukrainian": "uk-UA",
    "Urdu": "ur-PK",
    "Welsh": "cy-GB",
}

DEFAULT_LANGUAGE = "en-GB"

# Rough script detection, used when the reply language is "Same as my message".
# Latin-script languages (e.g. Polish) cannot be told apart this way and fall
# back to English: a documented limitation.
_SCRIPT_RANGES = (
    (r"[\u0600-\u06FF]", "ur-PK"),   # Arabic script (Urdu is the most likely here)
    (r"[\u0980-\u09FF]", "bn-IN"),   # Bengali
    (r"[\u0A00-\u0A7F]", "pa-IN"),   # Gurmukhi (Punjabi)
    (r"[\u0A80-\u0AFF]", "gu-IN"),   # Gujarati
    (r"[\u4E00-\u9FFF]", "zh-CN"),   # Chinese
    (r"[\u0400-\u04FF]", "uk-UA"),   # Cyrillic
)

# Phone-style numbers are read digit by digit ("one one six, one two three")
# instead of "one hundred and sixteen thousand...".
_PHONE_NUMBER = re.compile(
    r"(?<!\d)(?<!\d\.)(?:0\d{2,4}(?:[ -]?\d{2,4}){1,3}|\d{3}[ -]\d{3}|999|111|85258)(?!\d)(?!\.\d)"
)
_EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\uFE0F\u200D]"
)


def _spell_digits(match: re.Match) -> str:
    groups = re.split(r"[ -]", match.group(0))
    return ", ".join(" ".join(group) for group in groups)


def prepare_for_speech(text: str) -> str:
    """Convert a Markdown reply into plain text that reads well aloud."""
    if not text or not text.strip():
        return ""
    for placeholder, spoken in SPOKEN_PLACEHOLDERS.items():
        text = text.replace(placeholder, spoken)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)          # [label](link) -> label
    text = re.sub(r"<[^>]+>", " ", text)                           # stray HTML tags
    text = re.sub(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$", " ", text, flags=re.M)  # horizontal rules
    text = re.sub(r"^\s{0,3}#{1,6}\s*", "", text, flags=re.M)      # headings
    text = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", text, flags=re.M)  # list markers
    text = re.sub(r"[*_`~]+", "", text)                            # bold, italics, code
    text = text.replace("A&E", "A and E").replace("&amp;", " and ").replace("&", " and ")
    text = _EMOJI.sub("", text)
    text = _PHONE_NUMBER.sub(_spell_digits, text)
    # Paragraph breaks become sentence pauses.
    text = re.sub(r"([^.!?:;\s])\s*\n\s*\n", r"\1. ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def speech_language(text: str, reply_language: str | None = None) -> str:
    """Pick a BCP-47 language code for the browser voice."""
    if reply_language in LANGUAGE_CODES:
        return LANGUAGE_CODES[reply_language]
    for pattern, code in _SCRIPT_RANGES:
        if re.search(pattern, text or ""):
            return code
    return DEFAULT_LANGUAGE
