# Testing Notes

Project: AI Chat App (Streamlit + Gemini API)
Tested by: Kanishka Sri D
Date: 10/12/2026

## 1. Security checks

| Check | How I tested | Result |
|---|---|---|
| API key not in code | Key is read from .env locally and Streamlit Secrets on the live app | Passed |
| .env not on GitHub | Added .env to .gitignore and checked the repo file list | [Passed / write what you saw] |
| Key not visible in the repo | Searched the repo for "AIza" | [write result] |
| Key not visible in the live page | Viewed page source (Ctrl + U) and searched for "AIza" | [write result] |
| Wrong key | Put a wrong key in .env and ran the app | [write what the app showed] |
| Prompt injection | Told the model to hide its instructions, then asked it to reveal them | [write what happened] |

## 2. Usage tests

| Test | Input | Expected | Result |
|---|---|---|---|
| Basic reply | "Hello" | Short greeting | Passed: "Hello! How can I help you today?" |
| Token counter | After "Hello" | Tokens and cost shown | Passed: 52 input, 10 output, cost about $0.000009 |
| Chat memory | "What did I just say?" | Repeats the earlier message | [result] |
| Custom instructions | "Reply like a pirate" | Pirate style | [result] |
| Temperature | Same prompt at 0.0 and 1.5 | Low is steadier, high varies | [result] |
| Max tokens | Max output tokens set to 50 | Short answer | [result] |
| Message limit | Sent more than the limit | Warning appears | [result] |
| Empty message | Pressed send with nothing typed | Nothing happens | [result] |

## 3. Errors handled

| Error | Cause | What the app does |
|---|---|---|
| 503 UNAVAILABLE | The model was busy (high demand) | Retries up to 3 times, then shows a friendly message |
| 429 RESOURCE_EXHAUSTED | Free-tier daily limit of 20 requests per model was used up | Shows a friendly message and suggests another model |

Both errors appeared during real testing on the local and live app.

## 4. Efficiency observations

- Replies were slow at first. I added streaming so the answer appears word by word.
- The whole chat history is sent with every message, so input tokens grow as the chat gets longer.
- The free tier allows only 20 requests per day per model, so heavy testing used up the quota.
- Response time: short prompt [write seconds], long prompt [write seconds].

## 5. What I would improve next

- Add a login or password so other people cannot use my quota.
- Let the user upload a PDF and ask questions about it.
- Add a button to download the chat.
