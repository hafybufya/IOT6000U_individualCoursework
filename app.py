"""4CarersAI entry point. Run with: python -m streamlit run app.py

Pages are registered here and the built-in sidebar menu is hidden; navigation
uses the Home / Translation / Emotional / Medical buttons at the top of each page.
"""
import streamlit as st

from ui.views import emotional_page, home_page, medical_page, translation_page

st.set_page_config(page_title="4CarersAI", page_icon="💜", layout="centered")

PAGES = {
    "general": st.Page(home_page, title="Home", icon="🏠", url_path="home", default=True),
    "translation": st.Page(translation_page, title="Translation Lounge", icon="🌿", url_path="translation"),
    "emotional": st.Page(emotional_page, title="Emotional Support", icon="💗", url_path="emotional"),
    "medical": st.Page(medical_page, title="Medical Support", icon="🩺", url_path="medical"),
}
st.session_state["_pages"] = PAGES  # used by the top navigation buttons

st.navigation(list(PAGES.values()), position="hidden").run()
