import streamlit as st

from pipeline.orchestrator import get_assistant_response
from pipeline.config import is_live_ai_configured

st.set_page_config(
    page_title="4CarersAI",
    page_icon="💜",
    layout="centered",
)

st.title("💜 4CarersAI")
st.caption("A prototype support assistant for unpaid carers.")

st.info(
    "This is an educational proof of concept, not a medical service. "
    "It cannot diagnose conditions, provide emergency care or replace "
    "a healthcare professional."
)

if is_live_ai_configured():
    st.caption("Response mode: AI API")
else:
    st.caption("Response mode: demo (no API key configured)")

with st.sidebar:
    st.header("About this prototype")
    st.write(
        "4CarersAI explores how a carer-focused assistant could offer "
        "general information, supportive wording and signposting."
    )
    st.write("Avoid entering real names, addresses, NHS numbers or other identifying details.")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("What would you like help with?")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Preparing a response..."):
            response = get_assistant_response(user_input)
        st.markdown(response)

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )
