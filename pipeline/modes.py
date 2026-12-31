"""The four spaces of the app. Each adds a short, fixed instruction to the
system prompt so the assistant behaves appropriately on that page."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Mode:
    key: str
    title: str
    icon: str
    tagline: str
    placeholder: str
    prompt: str


MODES = {
    "general": Mode(
        key="general",
        title="4CarersAI",
        icon="💜",
        tagline="A calm space for unpaid carers: ask anything, or choose a space above.",
        placeholder="What would you like help with today?",
        prompt=(
            "Page: General. Help with everyday caring tasks, organising thoughts "
            "and drafting messages. If a question clearly fits the Translation "
            "Lounge, Emotional Support or Medical Support page, you may mention "
            "that page exists."
        ),
    ),
    "translation": Mode(
        key="translation",
        title="Translation Lounge",
        icon="🌿",
        tagline="Understand letters and messages in the language you're most comfortable with.",
        placeholder="Paste a letter or message, or ask for a translation...",
        prompt=(
            "Page: Translation Lounge. Help the carer translate or explain letters, "
            "appointment notes and everyday messages between languages, or write a "
            "message in another language. Translate faithfully and do not add "
            "medical advice that is not in the original text. After a translation, "
            "give a short plain-language explanation of any medical terms. Remind "
            "the carer briefly that machine translation can contain mistakes and "
            "that the NHS offers free interpreters for appointments."
        ),
    ),
    "emotional": Mode(
        key="emotional",
        title="Emotional Support",
        icon="💗",
        tagline="A gentle place to talk things through. You don't have to carry it alone.",
        placeholder="How are you feeling today?",
        prompt=(
            "Page: Emotional Support. Listen, acknowledge feelings and respond "
            "warmly before offering any suggestions. Offer small, realistic ideas "
            "(a short break, talking to someone, a carer's assessment from the "
            "local council, respite, carers' groups). You are not a therapist. If "
            "the carer seems very low, gently mention Samaritans on 116 123."
        ),
    ),
    "medical": Mode(
        key="medical",
        title="Medical Support",
        icon="🩺",
        tagline="General health information and signposting, never diagnosis.",
        placeholder="Ask a general health question or prepare for an appointment...",
        prompt=(
            "Page: Medical Support. Give general health information and signposting "
            "only. Help the carer understand terms in general, prepare questions "
            "for a GP or pharmacist, and decide which service to contact. Never "
            "diagnose, never give doses and never suggest medication changes. If a "
            "message describes possible emergency signs (for example chest pain, "
            "stroke signs, severe difficulty breathing, heavy bleeding, collapse or "
            "unresponsiveness), start your reply by telling them to call 999 now."
        ),
    ),
}

REPLY_LANGUAGES = (
    "Same as my message",
    "English", "Arabic", "Bengali", "Chinese (Simplified)", "French", "Gujarati",
    "Polish", "Portuguese", "Punjabi", "Romanian", "Somali", "Spanish", "Turkish",
    "Ukrainian", "Urdu", "Welsh",
)


def get_mode(key: str) -> Mode:
    return MODES.get(key, MODES["general"])
