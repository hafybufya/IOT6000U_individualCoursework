"""Colours, CSS and helpline panels for each page."""
import streamlit as st

THEMES = {
    "general": {"bg": "#F7F5FC", "card": "#FFFFFF", "accent": "#5B4B8A", "soft": "#ECE8F6", "text": "#2B2540"},
    "translation": {"bg": "#EAF8F1", "card": "#FFFFFF", "accent": "#2E8B6E", "soft": "#CDEFE0", "text": "#173B30"},
    "emotional": {"bg": "#FDEEF4", "card": "#FFFFFF", "accent": "#C2477A", "soft": "#F9D3E2", "text": "#4A1F31"},
    "medical": {"bg": "#F1ECFA", "card": "#FFFFFF", "accent": "#6B46C1", "soft": "#DDD0F5", "text": "#2A1B4D"},
}


def apply_theme(mode: str) -> None:
    t = THEMES.get(mode, THEMES["general"])
    st.markdown(
        f"""
        <style>
        .stApp {{ background: linear-gradient(180deg, {t['bg']} 0%, #FFFFFF 140%); }}
        .block-container {{ padding-top: 1.6rem; max-width: 860px; }}
        h1, h2, h3, p, li, label, .stMarkdown {{ color: {t['text']}; }}
        h1 {{ font-weight: 700; letter-spacing: -0.5px; }}
        div.stButton > button {{
            border-radius: 999px; border: 1.5px solid {t['accent']};
            color: {t['accent']}; background: {t['card']}; font-weight: 600;
            transition: all .15s ease-in-out;
        }}
        div.stButton > button:hover {{ background: {t['soft']}; border-color: {t['accent']}; color: {t['accent']}; }}
        div.stButton > button[kind="primary"] {{ background: {t['accent']}; color: #FFFFFF; }}
        div.stButton > button[kind="primary"]:hover {{ color: #FFFFFF; filter: brightness(1.08); }}
        [data-testid="stChatMessage"] {{
            background: {t['card']}; border-radius: 16px; border: 1px solid {t['soft']};
            box-shadow: 0 1px 3px rgba(0,0,0,0.04); padding: 0.75rem 1rem;
        }}
        [data-testid="stChatInput"] textarea {{ border-color: {t['accent']}; }}
        [data-testid="stSidebar"] {{ background: {t['soft']}; }}
        .cai-hero {{
            background: {t['card']}; border-left: 6px solid {t['accent']};
            border-radius: 14px; padding: 1rem 1.25rem; margin: 0.5rem 0 1rem 0;
            box-shadow: 0 1px 4px rgba(0,0,0,0.05);
        }}
        .cai-panel {{
            background: {t['soft']}; border-radius: 14px; padding: 0.9rem 1.1rem;
            margin-bottom: 1rem; font-size: 0.95rem;
        }}
        .cai-panel b {{ color: {t['accent']}; }}
        .cai-urgent {{
            background: #FFFFFF; border: 2px solid #C0392B; border-radius: 14px;
            padding: 0.8rem 1.1rem; margin-bottom: 0.8rem;
        }}
        .cai-card {{
            background: {t['card']}; border-radius: 14px; padding: 0.9rem; height: 100%;
            border-top: 5px solid var(--c); box-shadow: 0 1px 4px rgba(0,0,0,0.06);
        }}
        .cai-small {{ font-size: 0.82rem; opacity: 0.8; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(icon: str, title: str, tagline: str) -> None:
    st.markdown(f"# {icon} {title}")
    st.markdown(f'<div class="cai-hero">{tagline}</div>', unsafe_allow_html=True)


# Numbers checked against public websites at time of writing; re-verify
# before submission (see docs/helplines_sources.md).
EMOTIONAL_HELPLINES_HTML = """
<div class="cai-panel">
<b>Need to talk to someone now?</b><br>
📞 <b>Samaritans</b>: 116 123 (free, 24/7) or jo@samaritans.org<br>
💬 <b>Shout</b>: text SHOUT to 85258 (free, 24/7 text support)<br>
🧠 <b>NHS 111, mental health option</b>: call 111 (England, 24/7)<br>
📘 <b>Mind Infoline</b>: 0300 123 3393 (information and signposting)<br>
🤝 <b>Carers UK Helpline</b>: 0808 808 7777 (advice for unpaid carers)<br>
🌙 <b>CALM</b>: 0800 58 58 58 (5pm to midnight, every day)<br>
🌱 <b>Papyrus HOPELINE247</b>: 0800 068 4141 (for under-35s, or if you're worried about a young person)<br>
<span class="cai-small">If you or someone else is in immediate danger, call <b>999</b>.
4CarersAI is not monitored by a person and cannot respond to emergencies.</span>
</div>
"""

MEDICAL_URGENT_HTML = """
<div class="cai-urgent">
🚨 <b>Emergency? Call 999</b> or go to A&amp;E. For example: chest pain, signs of a stroke
(face drooping, arm weakness, speech problems), severe difficulty breathing, heavy bleeding,
collapse or unresponsiveness. <b>Don't wait for a reply here.</b>
</div>
<div class="cai-panel">
📞 <b>NHS 111</b>: call 111 or use 111.nhs.uk when you need urgent help but it isn't an emergency (24/7).<br>
🏥 <b>Your GP practice</b>: for ongoing or non-urgent concerns and medication reviews.<br>
💊 <b>Your local pharmacist</b>: for questions about medicines and minor illnesses, no appointment needed.<br>
<span class="cai-small">4CarersAI gives general information only. It cannot diagnose, prescribe or give doses.</span>
</div>
"""

TRANSLATION_PANEL_HTML = """
<div class="cai-panel">
🌍 <b>Good to know</b>: the NHS provides <b>free interpreters</b> for appointments. You can ask your GP
practice or hospital to book one. Machine translation can make mistakes, so please check
important details (dates, medicines, doses) with the service that sent the letter.
</div>
"""

GENERAL_PANEL_HTML = """
<div class="cai-panel">
💡 <b>You can ask about</b>: drafting an email to a GP or council, planning a busy week,
understanding carer's assessments, or just thinking something through.<br>
<span class="cai-small">Emergency: <b>999</b> · Urgent medical help: <b>NHS 111</b> ·
Someone to talk to: <b>Samaritans 116 123</b></span>
</div>
"""
