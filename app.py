import logging
import os
import uuid

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("nova")

WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")
WEBHOOK_TOKEN = os.getenv("N8N_WEBHOOK_TOKEN")
AUTH_HEADER = os.getenv("N8N_WEBHOOK_AUTH_HEADER", "X-Nova-Token")
REQUEST_TIMEOUT_S = 60
ERROR_REPLY = "Sorry, something went wrong reaching the assistant. Please try again."

st.set_page_config(page_title="Personal Assistant", page_icon="🤝", layout="centered")

if not WEBHOOK_URL or not WEBHOOK_TOKEN:
    st.error(
        "N8N_WEBHOOK_URL and N8N_WEBHOOK_TOKEN must be set. "
        "Copy .env.example to .env and fill them in."
    )
    st.stop()


def new_session_id() -> str:
    return uuid.uuid4().hex


def ask_assistant(message: str, session_id: str) -> str:
    """Send one user message to the n8n webhook and return the agent's reply."""
    try:
        response = requests.post(
            WEBHOOK_URL,
            json={"message": message, "session_id": session_id},
            headers={AUTH_HEADER: WEBHOOK_TOKEN},
            timeout=REQUEST_TIMEOUT_S,
        )
        response.raise_for_status()
        return response.json()[0]["output"]
    except requests.Timeout:
        logger.warning("Webhook timed out after %ss", REQUEST_TIMEOUT_S)
    except requests.HTTPError as exc:
        logger.error("Webhook returned HTTP %s", exc.response.status_code)
    except requests.RequestException as exc:
        logger.error("Webhook request failed: %s", type(exc).__name__)
    except (ValueError, KeyError, IndexError, TypeError):
        logger.error("Unexpected webhook response shape")
    return ERROR_REPLY


# One memory session per browser session; "Clear conversation" starts a new one
# so the agent's server-side memory is cleared along with the visible history.
if "session_id" not in st.session_state:
    st.session_state.session_id = new_session_id()
if "messages" not in st.session_state:
    st.session_state.messages = []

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
        st.session_state.session_id = new_session_id()
        st.rerun()

# --- Main chat area ---
st.title("💬 Chat with your assistant")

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
            ai_response = ask_assistant(user_message, st.session_state.session_id)
        st.markdown(ai_response)

    st.session_state.messages.append({"role": "assistant", "content": ai_response})
