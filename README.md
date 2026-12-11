# 🤝 Nova — AI Personal Assistant Agent

Nova is an autonomous AI assistant that manages your inbox, calendar, tasks, notes, and expenses through natural conversation. Built with **n8n**, **Google Gemini**, and **Streamlit**, Nova gives a single conversational agent 17 tools across 6 integrations (web search, Gmail, Calendar, Tasks, Docs, Sheets) plus a calculator, instead of just answering questions.

![Chat Demo](docs/images/chat-demo.gif)

---

## Why Nova

Most "AI assistant" demos can only talk. Nova acts — it reads your Gmail, checks and creates calendar events, logs and totals your expenses, keeps running notes, manages a to-do list, and pulls live information from the web, all through one chat interface with no manual switching between apps.

---

## Features

| Capability | What it does |
|---|---|
| 🔍 **Web Search** | Answers factual/current questions via live search when its own knowledge isn't enough |
| 📅 **Calendar** | Creates events, fetches single or multiple events, understands relative dates ("tomorrow", "next Monday") |
| 📧 **Email** | Reads and summarizes your inbox, and drafts and sends replies |
| ✅ **Tasks** | Creates, lists, and deletes to-dos |
| 📝 **Notes** | Creates, reads, and appends to notes (the append-only rule is enforced by the prompt) |
| 💰 **Expenses** | Logs expenses to Google Sheets and computes totals/averages with the Calculator tool |

---

## Architecture

```
Streamlit UI  →  n8n Webhook  →  AI Agent (Gemini 3.1 Flash-Lite)  →  Tool calls
                                        ↓                          (Gmail, Calendar,
                                  Short-term memory                 Tasks, Docs,
                                        ↓                          Sheets, Search)
                                Respond to Webhook  →  back to Streamlit
```

- **Frontend** — Streamlit chat UI with session-based conversation history
- **Agent core** — a single n8n AI Agent node running Gemini, wired to purpose-built tools for each integration
- **State** — Google Sheets used as lightweight structured storage for expense records
- **Memory** — 15-message window memory keyed by a per-browser-session `session_id`, so separate users and cleared conversations don't share context

---

## Engineering highlights

A few problems that came up during development and how they were solved — included here because the debugging is as much the point as the feature list:

- **Temporal grounding** — LLMs don't reliably "know" the current date on their own. Fixed by resolving the real date at the workflow level (via an n8n expression) and injecting it directly into each user message, rather than hoping the model would infer it correctly.
- **Reliable multi-step execution** — the agent would sometimes describe an action instead of completing it (e.g. retrieving expense data but stopping short of calculating a total). Solved with explicit multi-step execution examples in the system prompt so the agent completes full tool chains — retrieve, compute, then respond — instead of pausing mid-task.
- **Tool wiring checked by tests** — the system prompt and node names had drifted (e.g. prompt said `Create_Calendar_Event`, node was `Create_Calender_Event`; `Get_Notes` was described but not connected). `tests/test_workflow.py` now fails if any tool named in the prompt isn't a connected node.
- **Webhook security** — the webhook requires a header token (n8n Header Auth credential); the app sends it from `.env`.
- **Deterministic expense IDs** — IDs come from a timestamp expression instead of the LLM guessing "highest ID + 1".
- **Preventing stale data leakage** — the agent occasionally reused numbers mentioned earlier in a conversation instead of re-fetching current data. Fixed with an explicit rule requiring fresh tool calls for any calculation or summary, rather than trusting conversational memory for factual values.

---

## Setup

### Prerequisites
- An [n8n](https://n8n.io) instance (cloud or self-hosted)
- Google Gemini API key
- Google OAuth credentials with Gmail, Calendar, Tasks, and Docs/Sheets scopes
- A search API key (e.g. SerpApi) for the web search tool
- Python 3.10+

### Install
```bash
git clone https://github.com/your-username/nova-assistant.git
cd nova-assistant
python -m venv myenv
myenv\Scripts\activate        # Windows
# source myenv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

### Configure
```bash
cp .env.example .env
```
Fill in `.env`:
```
N8N_WEBHOOK_URL=https://your-instance.app.n8n.cloud/webhook/your-webhook-id
N8N_WEBHOOK_TOKEN=<long random string>
N8N_WEBHOOK_AUTH_HEADER=X-Nova-Token
```
Generate a token with `python -c "import secrets; print(secrets.token_urlsafe(32))"`.

### Import the workflow
Import `nova_workflow.json` into n8n, attach your own credentials to each tool node, and create a **Header Auth** credential named `Nova webhook token` (header name `X-Nova-Token`, value = your `N8N_WEBHOOK_TOKEN`) on the Webhook node. Then activate the workflow.

### Run
```bash
streamlit run app.py
python test_webhook.py "What's on my calendar today?"   # optional end-to-end smoke test
```

### Tests
Static checks on the workflow JSON plus app tests with the webhook mocked (no n8n needed):
```bash
pip install -r requirements-dev.txt
pytest
```

---

## Tech stack

`Streamlit` · `n8n` · `Google Gemini` · `Google Workspace APIs (Gmail, Calendar, Tasks, Docs, Sheets)` · `SerpApi`

---

## Roadmap

- [ ] Proactive daily digest (schedule-triggered summary of calendar, tasks, and expenses)
- [ ] Persistent long-term memory across sessions
- [ ] Draft-then-confirm approval flow for outgoing emails and task deletion, enforced at the workflow level (currently only the prompt asks the model to confirm)
- [ ] Store expense amounts as numbers (currently `"Rs. X,XXX"` strings) and support backdated expenses
- [ ] Richer UI: formatted tables for expenses/calendar data instead of plain text