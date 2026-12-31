"""One function per page. app.py registers these with st.navigation."""
import streamlit as st

from ui.chat import render_page
from ui.theme import (
    EMOTIONAL_HELPLINES_HTML,
    GENERAL_PANEL_HTML,
    MEDICAL_URGENT_HTML,
    TRANSLATION_PANEL_HTML,
)

DISCLAIMER = (
    "This is an educational proof of concept, not a medical service. It cannot "
    "diagnose conditions, provide emergency care or replace a healthcare professional."
)


def home_page() -> None:
    render_page("general", GENERAL_PANEL_HTML)
    if not st.session_state.get("display_general"):
        st.info(DISCLAIMER)
        c1, c2, c3 = st.columns(3)
        cards = (
            (c1, "#2E8B6E", "🌿 Translation Lounge", "Understand letters or write messages in another language."),
            (c2, "#C2477A", "💗 Emotional Support", "Talk things through, with helplines always on screen."),
            (c3, "#6B46C1", "🩺 Medical Support", "General health information and NHS signposting."),
        )
        for col, colour, title, text in cards:
            with col:
                st.markdown(
                    f'<div class="cai-card" style="--c:{colour}"><b>{title}</b><br>'
                    f'<span class="cai-small">{text}</span></div>',
                    unsafe_allow_html=True,
                )


def translation_page() -> None:
    render_page("translation", TRANSLATION_PANEL_HTML, show_language_picker=True)


def emotional_page() -> None:
    render_page("emotional", EMOTIONAL_HELPLINES_HTML)


def medical_page() -> None:
    render_page("medical", MEDICAL_URGENT_HTML)
