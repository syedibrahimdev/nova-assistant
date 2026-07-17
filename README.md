# 🤝 Nova — AI Personal Assistant Agent

Nova is an autonomous AI assistant that manages your inbox, calendar, tasks, notes, and expenses through natural conversation. Built with **n8n**, **Google Gemini**, and **Streamlit**, Nova orchestrates six real tools through a single conversational agent instead of just answering questions.

![Chat Demo](docs/images/chat-demo.gif)

---

## Why Nova

Most "AI assistant" demos can only talk. Nova acts — it reads your Gmail, checks and creates calendar events, logs and totals your expenses (even with messy currency formatting), keeps running notes, manages a to-do list, and pulls live information from the web, all through one chat interface with no manual switching between apps.

---

## Features

| Capability | What it does |
|---|---|
| 🔍 **Web Search** | Answers factual/current questions via live search when its own knowledge isn't enough |
| 📅 **Calendar** | Creates events, fetches single or multiple events, understands relative dates ("tomorrow", "next Monday") |
| 📧 **Email** | Reads and summarizes your inbox, and drafts and sends replies |
| ✅ **Tasks** | Creates, lists, and deletes to-dos |
| 📝 **Notes** | Creates and appends to notes — never silently overwrites existing content |
| 💰 **Expenses** | Logs expenses and computes totals/averages, correctly parsing currency-formatted numbers like `Rs. 1,200` |

---

## Architecture

```
Streamlit UI  →  n8n Webhook  →  AI Agent (Gemini 3.5 Flash)  →  Tool calls
                                        ↓                          (Gmail, Calendar,
                                  Short-term memory                 Tasks, Docs,
                                        ↓                          Sheets, Search)
                                Respond to Webhook  →  back to Streamlit
```

- **Frontend** — Streamlit chat UI with session-based conversation history
- **Agent core** — a single n8n AI Agent node running Gemini, wired to purpose-built tools for each integration
- **State** — Google Sheets used as lightweight structured storage for expense records
- **Memory** — short-term conversational context so follow-up questions work naturally

---

## Engineering highlights

A few problems that came up during development and how they were solved — included here because the debugging is as much the point as the feature list:

- **Temporal grounding** — LLMs don't reliably "know" the current date on their own. Fixed by resolving the real date at the workflow level (via an n8n expression) and injecting it directly into each user message, rather than hoping the model would infer it correctly.
- **Reliable multi-step execution** — the agent would sometimes describe an action instead of completing it (e.g. retrieving expense data but stopping short of calculating a total). Solved with explicit multi-step execution examples in the system prompt so the agent completes full tool chains — retrieve, compute, then respond — instead of pausing mid-task.
- **Currency-aware calculations** — the default calculator tool can't parse strings like `"Rs. 1,200"`. Replaced it with a custom code-based tool that strips currency symbols and commas before computing sums, averages, and other aggregates.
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
Add your n8n **production** webhook URL to `.env`:
```
N8N_WEBHOOK_URL=https://your-instance.app.n8n.cloud/webhook/your-webhook-id
```

### Import the workflow
Import `nova_workflow.json` into n8n, attach your own credentials to each tool node, and activate the workflow.

### Run
```bash
streamlit run app.py
```

---

## Tech stack

`Streamlit` · `n8n` · `Google Gemini` · `Google Workspace APIs (Gmail, Calendar, Tasks, Docs, Sheets)` · `SerpApi`

---

## Roadmap

- [ ] Proactive daily digest (schedule-triggered summary of calendar, tasks, and expenses)
- [ ] Persistent long-term memory across sessions
- [ ] Draft-then-confirm approval flow for outgoing emails, enforced at the workflow level rather than by the model alone
- [ ] Richer UI: formatted tables for expenses/calendar data instead of plain text