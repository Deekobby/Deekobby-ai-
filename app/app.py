"""
DEEKOBBY AI Research Assistant
Streamlit web app entry point.
"""

import streamlit as st
from prompts import MODES, WELCOME_MESSAGE
from llm_client import get_ai_response, is_live_mode_configured

st.set_page_config(
    page_title="DEEKOBBY AI Research Assistant",
    page_icon="🩺",
    layout="centered",
)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 🩺 DEEKOBBY AI")
    st.caption("Research Assistant for Nurses, Researchers & Students")

    mode_name = st.radio(
        "Choose a mode",
        list(MODES.keys()),
        format_func=lambda m: m,
    )
    st.info(MODES[mode_name]["description"])

    st.divider()
    if is_live_mode_configured():
        st.success("✅ Live AI mode active")
    else:
        st.warning("🧪 Demo mode (no API key set)\nSee README.md to enable full AI responses.")

    st.divider()
    if st.button("🗑️ Clear chat"):
        st.session_state.chat_by_mode = {}
        st.rerun()

    st.divider()
    st.caption(
        "⚠️ Educational/research support tool only. Not a diagnostic device. "
        "Do not enter identifiable patient information."
    )

# ---------- Session state ----------
if "chat_by_mode" not in st.session_state:
    st.session_state.chat_by_mode = {}

if mode_name not in st.session_state.chat_by_mode:
    st.session_state.chat_by_mode[mode_name] = []

history = st.session_state.chat_by_mode[mode_name]

# ---------- Header ----------
st.title("DEEKOBBY AI Research Assistant")
st.caption(f"Mode: **{mode_name}**")

if not history:
    st.markdown(WELCOME_MESSAGE)

# ---------- Render chat history ----------
for turn in history:
    with st.chat_message(turn["role"]):
        st.markdown(turn["content"])

# ---------- Chat input ----------
user_message = st.chat_input(f"Ask something in {mode_name} mode…")

if user_message:
    history.append({"role": "user", "content": user_message})
    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            system_prompt = MODES[mode_name]["system_prompt"]
            # pass prior turns only (exclude the just-added user_message, sent separately)
            prior_turns = history[:-1]
            response = get_ai_response(system_prompt, mode_name, prior_turns, user_message)
            st.markdown(response)

    history.append({"role": "assistant", "content": response})
