"""
app.py
Dynamic AI Chatbot - Streamlit Interface
Combines chatbot_engine.py (Gemini + memory) and sentiment_utils.py
"""

import streamlit as st
import time
from datetime import datetime
from chatbot_engine import create_chatbot, get_response
from sentiment_utils import analyze_sentiment

# ---------- Page Config ----------
st.set_page_config(
    page_title="Dynamic AI Chatbot",
    page_icon="🤖",
    layout="wide",
)

# ---------- Session State Initialization ----------
if "chat_session" not in st.session_state:
    st.session_state.chat_session = create_chatbot(temperature=0.7)

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- Sidebar ----------
with st.sidebar:
    st.title("🤖 Chatbot Settings")

    temperature = st.slider(
        "Response creativity",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Lower = more focused/predictable. Higher = more creative/random.",
    )

    if st.button("🔄 Apply New Creativity Setting"):
        st.session_state.chat_session = create_chatbot(temperature=temperature)
        st.success("Chatbot reset with new settings!")

    st.divider()

    if st.button("🗑️ Clear Conversation"):
        st.session_state.messages = []
        st.session_state.chat_session = create_chatbot(temperature=temperature)
        st.rerun()

    st.divider()

    if st.session_state.messages:
        chat_text = "\n\n".join(
            [f"{m['role'].upper()} ({m['timestamp']}): {m['content']}" for m in st.session_state.messages]
        )
        st.download_button(
            label="📥 Export Chat",
            data=chat_text,
            file_name=f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
        )

# ---------- Main Tabs ----------
tab1, tab2 = st.tabs(["💬 Chat", "📊 Analytics"])

# ---------- TAB 1: CHAT ----------
with tab1:
    st.title("🤖 Dynamic AI Chatbot")
    st.caption("Powered by Google Gemini | Built for Zidio Internship")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if msg["role"] == "user" and "sentiment" in msg:
                s = msg["sentiment"]
                st.caption(f"{s['emoji']} {s['label']} (polarity: {s['polarity']})")

    user_input = st.chat_input("Type your message here...")

    if user_input:
        timestamp = datetime.now().strftime("%H:%M:%S")
        sentiment = analyze_sentiment(user_input)

        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "sentiment": sentiment,
            "timestamp": timestamp,
        })

        with st.chat_message("user"):
            st.write(user_input)
            st.caption(f"{sentiment['emoji']} {sentiment['label']} (polarity: {sentiment['polarity']})")

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                start_time = time.time()
                bot_reply = get_response(st.session_state.chat_session, user_input)
                elapsed = round(time.time() - start_time, 2)
            st.write(bot_reply)
            st.caption(f"⏱️ Response time: {elapsed}s")

        st.session_state.messages.append({
            "role": "assistant",
            "content": bot_reply,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "response_time": elapsed,
        })

# ---------- TAB 2: ANALYTICS ----------
with tab2:
    st.title("📊 Conversation Analytics")

    if not st.session_state.messages:
        st.info("Start chatting to see analytics here!")
    else:
        user_msgs = [m for m in st.session_state.messages if m["role"] == "user"]
        bot_msgs = [m for m in st.session_state.messages if m["role"] == "assistant"]

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Messages", len(st.session_state.messages))
        col2.metric("Your Messages", len(user_msgs))

        avg_response_time = (
            round(sum(m.get("response_time", 0) for m in bot_msgs) / len(bot_msgs), 2)
            if bot_msgs else 0
        )
        col3.metric("Avg Response Time", f"{avg_response_time}s")

        st.divider()

        st.subheader("Sentiment Breakdown")
        sentiment_counts = {"Positive": 0, "Negative": 0, "Neutral": 0}
        for m in user_msgs:
            if "sentiment" in m:
                sentiment_counts[m["sentiment"]["label"]] += 1
        st.bar_chart(sentiment_counts)

        st.subheader("Sentiment Trend (Polarity Over Conversation)")
        polarities = [m["sentiment"]["polarity"] for m in user_msgs if "sentiment" in m]
        if polarities:
            st.line_chart(polarities)