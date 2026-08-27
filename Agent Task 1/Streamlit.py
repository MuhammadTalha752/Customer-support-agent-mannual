"""
Run with: streamlit run streamlit_app.py
A chat UI for the AppInSnap support agent -- talks directly to agent.py,
no need to run the FastAPI server separately.
"""
import uuid
import streamlit as st

from core.agent import handle_message
from database.database import init_db

st.set_page_config(page_title="AppInSnap Support", page_icon="💬", layout="centered")

init_db()

# --- Session setup ---------------------------------------------------------
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "user_id" not in st.session_state:
    st.session_state.user_id = f"user_{st.session_state.session_id[:8]}"
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hi! I'm the AppInSnap support assistant. Ask me about our services, file a complaint, or check a complaint's status."}
    ]

# --- Sidebar -----------------------------------------------------------
with st.sidebar:
    st.markdown("### AppInSnap Support")
    st.caption(f"Session: `{st.session_state.session_id[:8]}`")
    st.divider()

    st.markdown("**Try asking:**")
    st.caption("• What fintech services do you offer?")
    st.caption("• I want to file a complaint about a late delivery")
    st.caption("• What's the status of complaint SNP-123456?")
    st.divider()

    if st.button("Start new conversation", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = [
            {"role": "assistant", "content": "Hi again! Starting a fresh conversation. How can I help?"}
        ]
        st.rerun()

# --- Chat history --------------------------------------------------------
st.title("AppInSnap support chat")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("tool_used"):
            st.caption(f"🔧 used: {msg['tool_used']}")

# --- Chat input ------------------------------------------------------------
if user_input := st.chat_input("Type your message..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            result = handle_message(
                session_id=st.session_state.session_id,
                user_id=st.session_state.user_id,
                message=user_input,
            )
        st.markdown(result["reply"])
        if result.get("tool_used"):
            st.caption(f"🔧 used: {result['tool_used']}")

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["reply"],
        "tool_used": result.get("tool_used"),
    })