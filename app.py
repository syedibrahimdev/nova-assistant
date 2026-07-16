import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()
url = os.getenv("N8N_WEBHOOK_URL")

st.set_page_config(page_title="Personal Assistant", page_icon="🤝", layout="centered")

if not url:
    st.error("N8N_WEBHOOK_URL not set. Copy .env.example to .env and add your webhook URL.")
    st.stop()

# --- Sidebar: capabilities + controls ---
with st.sidebar:
    st.header("🤝 Personal Assistant")
    st.markdown("""
    **What I can help with:**
    - 🔍 Answer questions (live web search)
    - 📅 Manage your calendar
    - 📧 Read emails & draft replies
    - ✅ Manage tasks & to-dos
    - 📝 Take quick notes
    - 💰 Track expenses & budgeting
    """)
    st.divider()
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --- Main chat area ---
st.title("💬 Chat with your assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    avatar = "🧑" if message["role"] == "user" else "🤝"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

user_message = st.chat_input("Ask me anything, or tell me what to do...")

if user_message:
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_message)
    st.session_state.messages.append({"role": "user", "content": user_message})

    with st.chat_message("assistant", avatar="🤝"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(url, json={"message": user_message}, timeout=60)
                ai_response = response.json()[0]["output"]
            except Exception:
                ai_response = "Sorry, something went wrong reaching the assistant. Please try again."
        st.markdown(ai_response)

    st.session_state.messages.append({"role": "assistant", "content": ai_response})