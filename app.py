import os
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")

st.set_page_config(page_title="AI Chat App", page_icon="💬")
st.title("💬 AI Chat App")

# Sidebar: settings
st.sidebar.header("Settings")
MODEL = st.sidebar.text_input("Model name", "gemini-4-hydrogen")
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

if st.sidebar.button("Clear chat"):
    st.session_state.messages = []
    st.session_state.tokens_in = 0
    st.session_state.tokens_out = 0
    st.rerun()

# Show chat history
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["text"])

user_text = st.chat_input("Type your message")

if user_text:
    st.session_state.messages.append({"role": "user", "text": user_text})
    with st.chat_message("user"):
        st.write(user_text)

    is_error = False
    try:
        client = genai.Client(api_key=API_KEY)

        # Build the conversation, skipping earlier error messages
        contents = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part(text=m["text"])],
            )
            for m in st.session_state.messages
            if not m.get("error")
        ]

        response = None
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=MODEL,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=instructions,
                        temperature=temperature,
                        max_output_tokens=max_tokens,
                    ),
                )
                break
            except Exception as e:
                if "503" in str(e) and attempt < 2:
                    time.sleep(2 * (attempt + 1))
                else:
                    raise

        reply = response.text or "(empty response)"
        usage = response.usage_metadata
        st.session_state.tokens_in += usage.prompt_token_count or 0
        st.session_state.tokens_out += usage.candidates_token_count or 0
    except Exception as e:
        reply = f"Error: {e}"
        is_error = True

    st.session_state.messages.append(
        {"role": "assistant", "text": reply, "error": is_error}
    )
    with st.chat_message("assistant"):
        st.write(reply)

# Token usage and cost estimate
cost = (
    st.session_state.tokens_in * price_in
    + st.session_state.tokens_out * price_out
) / 1_000_000
st.sidebar.markdown("---")
st.sidebar.write(f"Input tokens: {st.session_state.tokens_in}")
st.sidebar.write(f"Output tokens: {st.session_state.tokens_out}")
st.sidebar.write(f"Estimated cost: ${cost:.6f}")