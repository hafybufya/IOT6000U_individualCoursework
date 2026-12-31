"""Shared navigation bar and chat component used by every page."""
import streamlit as st

from pipeline.config import is_live_ai_configured
from pipeline.modes import REPLY_LANGUAGES, get_mode
from pipeline.orchestrator import run_pipeline
from pipeline.speech import speech_language
from ui.speech import read_aloud_button, tts_settings
from ui.theme import apply_theme, hero

NAV_ITEMS = (
    ("general", "🏠 Home"),
    ("translation", "🌿 Translation Lounge"),
    ("emotional", "💗 Emotional Support"),
    ("medical", "🩺 Medical Support"),
)


def _state_keys(mode: str) -> tuple[str, str]:
    # Each page has its own conversation: what is displayed, and what the AI remembers.
    return f"display_{mode}", f"memory_{mode}"


def nav_bar(current: str) -> None:
    pages = st.session_state.get("_pages", {})
    cols = st.columns([0.8, 1.35, 1.35, 1.2])
    for col, (key, label) in zip(cols, NAV_ITEMS):
        with col:
            if st.button(label, key=f"nav_{key}", width="stretch",
                         type="primary" if key == current else "secondary"):
                if key != current and key in pages:
                    st.switch_page(pages[key])


def sidebar(mode: str) -> None:
    display_key, memory_key = _state_keys(mode)
    with st.sidebar:
        st.header("About this prototype")
        st.write(
            "4CarersAI explores how a carer-focused assistant could offer general "
            "information, supportive wording and signposting."
        )
        st.write("Avoid entering real names, addresses, NHS numbers or other identifying details.")
        st.caption(
            "Response mode: AI API" if is_live_ai_configured()
            else "Response mode: demo (no API key configured)"
        )
        st.caption(
            "Memory: the assistant remembers this page's conversation (personal "
            "details removed) until you clear it or close the tab. Nothing is saved to disk."
        )
        if st.button("🧹 Clear this conversation", key=f"clear_{mode}"):
            st.session_state[display_key] = []
            st.session_state[memory_key] = []
            st.rerun()
        st.divider()
        tts_settings()


def chat(mode: str, show_language_picker: bool = False) -> None:
    display_key, memory_key = _state_keys(mode)
    st.session_state.setdefault(display_key, [])
    st.session_state.setdefault(memory_key, [])

    reply_language = None
    if show_language_picker:
        reply_language = st.selectbox("Reply language", REPLY_LANGUAGES, key=f"lang_{mode}")

    for message in st.session_state[display_key]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                lang = message.get("speech_lang") or speech_language(message["content"])
                read_aloud_button(message["content"], lang, mode)

    user_input = st.chat_input(get_mode(mode).placeholder, key=f"input_{mode}")
    if not user_input:
        return

    st.session_state[display_key].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Preparing a response..."):
            result = run_pipeline(
                user_input,
                history=st.session_state[memory_key],
                mode=mode,
                reply_language=reply_language,
            )
        st.markdown(result.response)
        lang = speech_language(result.response, reply_language)
        read_aloud_button(result.response, lang, mode)

    st.session_state[display_key].append(
        {"role": "assistant", "content": result.response, "speech_lang": lang}
    )
    # Only redacted text (or a placeholder for locally handled messages) is remembered.
    st.session_state[memory_key].extend(result.memory_turns)


def render_page(mode: str, panel_html: str = "", show_language_picker: bool = False) -> None:
    m = get_mode(mode)
    apply_theme(mode)
    nav_bar(mode)
    sidebar(mode)
    hero(m.icon, m.title, m.tagline)
    if panel_html:
        st.markdown(panel_html, unsafe_allow_html=True)
    chat(mode, show_language_picker=show_language_picker)
