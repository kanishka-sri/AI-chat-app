import os
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")

MAX_MESSAGES = 10

MODEL_OPTIONS = ["gemini-2.5-flash-lite", "gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-4-hydrogen", "Custom..."]


def friendly_error(e):
    text = str(e)
    if "429" in text:
        return "Daily free quota reached for this model. Choose another model in the sidebar or try again later."
    if "503" in text:
        return "The model is busy right now. Please wait a minute and try again."
    if "API key" in text or "401" in text or "403" in text:
        return "The API key was rejected. Check the key in .env or Streamlit Secrets."
    return f"Something went wrong: {text}"


st.set_page_config(page_title="AI Chat App", page_icon="💬")
st.title("💬 AI Chat App")

# Sidebar: settings
st.sidebar.header("Settings")
choice = st.sidebar.selectbox("Model", MODEL_OPTIONS)
if choice == "Custom...":
    MODEL = st.sidebar.text_input("Custom model ID", "gemini-4-hydrogen")
else:
    MODEL = choice

instructions = st.sidebar.text_area(
    "Custom instructions",
    "You are a helpful assistant. Keep answers short and clear.",
)
temperature = st.sidebar.slider("Temperature", 0.0, 2.0, 0.7, 0.1)
max_tokens = st.sidebar.slider("Max output tokens", 50, 2000, 500, 50)
price_in = st.sidebar.number_input("Price per 1M input tokens ($)", value=0.10)
price_out = st.sidebar.number_input("Price per 1M output tokens ($)", value=0.40)

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []
    st.session_state.tokens_in = 0
    st.session_state.tokens_out = 0
    st.session_state.count = 0

if st.sidebar.button("Clear chat"):
    st.session_state.messages = []
    st.session_state.tokens_in = 0
    st.session_state.tokens_out = 0
    st.session_state.count = 0
    st.rerun()

# Show chat history
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["text"])

user_text = st.chat_input("Type your message")

# Message limit per session
if user_text and st.session_state.count >= MAX_MESSAGES:
    st.warning(f"Message limit reached ({MAX_MESSAGES}). Click 'Clear chat' to start again.")
    user_text = None

if user_text:
    st.session_state.count += 1
    st.session_state.messages.append({"role": "user", "text": user_text})
    with st.chat_message("user"):
        st.write(user_text)

    is_error = False
    try:
        client = genai.Client(api_key=API_KEY)

        contents = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part(text=m["text"])],
            )
            for m in st.session_state.messages
            if not m.get("error")
        ]

        usage_holder = {}

        def stream_reply():
            for attempt in range(3):
                started = False
                try:
                    for chunk in client.models.generate_content_stream(
                        model=MODEL,
                        contents=contents,
                        config=types.GenerateContentConfig(
                            system_instruction=instructions,
                            temperature=temperature,
                            max_output_tokens=max_tokens,
                        ),
                    ):
                        if chunk.usage_metadata:
                            usage_holder["u"] = chunk.usage_metadata
                        if chunk.text:
                            started = True
                            yield chunk.text
                    return
                except Exception as e:
                    if "503" in str(e) and not started and attempt < 2:
                        time.sleep(2 * (attempt + 1))
                        continue
                    raise

        with st.chat_message("assistant"):
            reply = st.write_stream(stream_reply())

        u = usage_holder.get("u")
        if u:
            st.session_state.tokens_in += u.prompt_token_count or 0
            st.session_state.tokens_out += u.candidates_token_count or 0
    except Exception as e:
        reply = friendly_error(e)
        is_error = True
        with st.chat_message("assistant"):
            st.write(reply)

    st.session_state.messages.append(
        {"role": "assistant", "text": reply, "error": is_error}
    )

# Usage and cost
cost = (
    st.session_state.tokens_in * price_in
    + st.session_state.tokens_out * price_out
) / 1_000_000
st.sidebar.markdown("---")
st.sidebar.write(f"Messages used: {st.session_state.count} / {MAX_MESSAGES}")
st.sidebar.write(f"Input tokens: {st.session_state.tokens_in}")
st.sidebar.write(f"Output tokens: {st.session_state.tokens_out}")
st.sidebar.write(f"Estimated cost: ${cost:.6f}")