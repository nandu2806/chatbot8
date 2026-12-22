import os
import uuid

import streamlit as st
from dotenv import load_dotenv
from groq import Groq


st.set_page_config(
    page_title="NEXA AI | Smart Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = "openai/gpt-oss-120b"
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

if "conversations" not in st.session_state:
    first_id = str(uuid.uuid4())
    st.session_state.conversations = {
        first_id: {"title": "New Conversation", "messages": []}
    }
    st.session_state.active_chat = first_id

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


st.markdown(
    """
<style>
.stApp {
    background: linear-gradient(135deg, #080d1a, #111827);
    color: #f8fafc;
}
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
[data-testid="stSidebar"] {
    background: #0b1220;
    border-right: 1px solid #253047;
}
[data-testid="stSidebar"] * {
    color: #e2e8f0;
}
h1, h2, h3 {
    color: #f8fafc !important;
}
[data-testid="stChatMessage"] {
    background: #172235;
    border: 1px solid #293750;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 14px;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #f1f5f9 !important;
    line-height: 1.7;
}
[data-testid="stChatInput"] {
    background-color: #ffffff !important;
    border: 2px solid #818cf8 !important;
    border-radius: 15px !important;
}
[data-testid="stChatInput"] textarea {
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
    background-color: #ffffff !important;
    caret-color: #4f46e5 !important;
}
.stButton > button {
    background: linear-gradient(90deg, #6366f1, #9333ea);
    color: #ffffff !important;
    border: none;
    border-radius: 10px;
    font-weight: 600;
}
.welcome-card {
    background: linear-gradient(135deg, #172554, #312e81);
    padding: 30px;
    border-radius: 20px;
    border: 1px solid #475569;
    text-align: center;
    margin-bottom: 25px;
}
.welcome-card p {
    color: #e0e7ff !important;
}
.brand {
    font-size: 27px;
    font-weight: 800;
    color: #818cf8 !important;
}
.subtitle {
    color: #a5b4fc !important;
}
.status {
    color: #34d399 !important;
}
.footer {
    text-align: center;
    color: #94a3b8;
    font-size: 12px;
    padding: 25px 0 5px 0;
}
</style>
""",
    unsafe_allow_html=True,
)


with st.sidebar:
    st.markdown('<div class="brand">✦ NEXA AI</div>', unsafe_allow_html=True)
    st.caption("YOUR INTELLIGENT AI ASSISTANT")
    st.markdown("---")

    if st.button("＋ New Chat", use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.conversations[new_id] = {
            "title": "New Conversation",
            "messages": [],
        }
        st.session_state.active_chat = new_id
        st.session_state.pending_prompt = None
        st.rerun()

    st.markdown("### Conversation History")
    chat_ids = list(st.session_state.conversations.keys())
    for chat_id in reversed(chat_ids):
        title = st.session_state.conversations[chat_id]["title"]
        if st.button(
            f"💬 {title}",
            key=f"history_{chat_id}",
            use_container_width=True,
        ):
            st.session_state.active_chat = chat_id
            st.session_state.pending_prompt = None
            st.rerun()

    st.markdown("---")
    st.markdown("### Settings")
    status = "● AI Engine Ready" if GROQ_API_KEY else "● API Key Missing"
    st.markdown(f'<p class="status">{status}</p>', unsafe_allow_html=True)
    st.caption(f"Model: {MODEL_NAME}")

    if st.button("🗑 Clear Current Chat", use_container_width=True):
        conversation = st.session_state.conversations[
            st.session_state.active_chat
        ]
        conversation["messages"] = []
        conversation["title"] = "New Conversation"
        st.session_state.pending_prompt = None
        st.rerun()

    st.markdown("---")
    st.caption("Powered by Python • Streamlit • Groq")


st.markdown(
    """
<div style="text-align:center; padding:10px 0 20px 0;">
<h1 style="font-size:42px;">✨ NEXA AI ASSISTANT</h1>
<p class="subtitle">
Your intelligent companion for learning, creativity and productivity.
</p>
</div>
""",
    unsafe_allow_html=True,
)

if not GROQ_API_KEY:
    st.error(
        "Groq API key not found. "
        "Please add GROQ_API_KEY to your .env file."
    )
    st.stop()

active_id = st.session_state.active_chat
conversation = st.session_state.conversations[active_id]
messages = conversation["messages"]

if not messages:
    st.markdown(
        """
<div class="welcome-card">
<h2>Welcome to NEXA AI 👋</h2>
<p>Ask questions, explore ideas, write content, learn programming and solve problems.</p>
<p>I'm here to help you think smarter and work faster.</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown("### What would you like to explore?")
    col1, col2, col3 = st.columns(3)
    suggestions = [
        ("💻 Learn Python", "Explain Python programming for beginners."),
        ("🧠 AI & Technology", "What is Artificial Intelligence? Explain simply."),
        ("✍️ Content Writing", "Help me write a professional email."),
    ]
    for column, (label, prompt_text) in zip([col1, col2, col3], suggestions):
        with column:
            if st.button(label, use_container_width=True):
                st.session_state.pending_prompt = prompt_text
                st.rerun()

for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_prompt = st.chat_input("Message NEXA AI... Ask me anything!")

if st.session_state.pending_prompt:
    user_prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if user_prompt and user_prompt.strip():
    user_prompt = user_prompt.strip()
    messages.append({"role": "user", "content": user_prompt})

    if conversation["title"] == "New Conversation":
        conversation["title"] = (
            user_prompt[:35] + "..." if len(user_prompt) > 35 else user_prompt
        )

    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        with st.spinner("NEXA AI is thinking..."):
            try:
                system_message = {
                    "role": "system",
                    "content": (
                        "You are NEXA AI, a helpful, intelligent, "
                        "friendly and professional AI assistant. "
                        "Answer clearly and accurately. "
                        "Use simple English when appropriate. "
                        "Format answers using Markdown, headings, "
                        "lists and code blocks when useful."
                    ),
                }
                response = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=[system_message, *messages],
                    temperature=0.7,
                    max_completion_tokens=2048,
                )
                ai_response = (
                    response.choices[0].message.content
                    or "I could not generate a response. Please try again."
                )
                st.markdown(ai_response)
                messages.append({"role": "assistant", "content": ai_response})
            except Exception as error:
                messages.pop()
                st.error(
                    "Unable to generate a response. "
                    "Please check your API key, internet connection "
                    "and Groq model availability."
                )
                st.caption(f"Technical details: {error}")
                st.rerun()

st.markdown(
    """
<div class="footer">
NEXA AI © 2026 | Built with Python, Streamlit & Groq
<br><br>
AI can make mistakes. Verify important information.
</div>
""",
    unsafe_allow_html=True,
)
