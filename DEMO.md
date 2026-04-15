# Demo Guide — Free Travel Chatbot

## What We Built

A full-stack AI chatbot that answers questions about free and budget travel,
powered by a curated knowledge base (wiki) and Claude AI.

**Live at (local):**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

---

## What We Learned

### 1. LLM Wiki Pattern (Andrej Karpathy)
Instead of throwing raw PDFs at an LLM, we maintain a structured markdown
knowledge base. Claude reads sources, extracts key ideas, and writes clean
wiki pages with cross-links. This knowledge base becomes the AI's brain.

**Why it matters:** Clean, structured knowledge → better, more accurate answers.

### 2. Wiki as System Prompt
All 16 wiki pages (~42,000 characters) are loaded at server startup into
Claude's system prompt. The LLM "knows" the entire knowledge base for every
conversation — no retrieval system needed at this scale.

**Lesson:** RAG (vector search) is only needed when the knowledge base is too
large for the context window. For a focused domain, a single system prompt is
simpler and more reliable.

### 3. Streaming (SSE — Server-Sent Events)
Instead of waiting for the full response before showing it, we stream tokens
one by one from Claude → FastAPI → browser. The user sees text appearing in
real time, just like ChatGPT.

**Tech:** `text/event-stream`, `data: {"text": "chunk"}\n\n` format.

### 4. Separation of Concerns
- Backend (FastAPI/Python): all AI logic, API key, streaming
- Frontend (Next.js/React): pure UI, no secrets, no AI code
- This makes the system easy to scale, test, and redeploy independently

### 5. Free vs Paid Tier via Model Selection
- Free users → `claude-haiku-4-5` (fast, cheap: ~$0.0008/1K tokens)
- Paid users → `claude-sonnet-4-6` (smarter, more detailed)
- One line change in `claude_client.py` controls this

### 6. Virtual Environments for Python
Using `.venv` isolates project dependencies from the global Python installation.
Prevents version conflicts — critical when multiple AI projects share one machine.

---

## Project Structure

```
c:\Agentic Workflow\LLM WIKI\
│
├── raw/                         # Source documents (read-only)
│   ├── How to travel for free...md
│   ├── 15 Genius Ways...md
│   └── ... (5 sources total)
│
├── wiki/                        # Knowledge base (maintained by Claude)
│   ├── index.md                 # Table of contents (16 pages)
│   ├── house-sitting.md
│   ├── couchsurfing.md
│   ├── work-exchange.md
│   ├── credit-card-rewards.md
│   ├── free-flights.md
│   ├── budget-travel.md
│   ├── digital-nomad.md
│   ├── freelancing.md
│   ├── teaching-english-abroad.md
│   ├── travel-jobs.md
│   └── log.md                   # Append-only change history
│
├── backend/                     # FastAPI Python server
│   ├── main.py                  # API routes, CORS, startup
│   ├── wiki_loader.py           # Reads wiki/*.md into one string
│   ├── claude_client.py         # Anthropic SDK, streaming logic
│   ├── requirements.txt         # Python dependencies
│   └── .env                     # ANTHROPIC_API_KEY (not in git)
│
├── frontend/                    # Next.js React app
│   ├── app/
│   │   ├── page.tsx             # Landing page
│   │   └── chat/page.tsx        # Chat interface + streaming fetch
│   └── components/
│       ├── ChatWindow.tsx       # Message list, auto-scroll
│       ├── ChatInput.tsx        # Textarea, Enter to send
│       └── Message.tsx          # User vs assistant bubbles
│
├── CLAUDE.md                    # Instructions for Claude Code
├── ROADMAP.md                   # Future improvements
└── .gitignore                   # Excludes .venv, .env, node_modules
```

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   User's Browser                     │
│                                                     │
│   Landing Page (/)          Chat Page (/chat)       │
│   Next.js static            Next.js + React state   │
└──────────────────┬──────────────────────────────────┘
                   │ POST /api/chat (streaming fetch)
                   │ SSE: data: {"text": "..."}\n\n
                   ▼
┌─────────────────────────────────────────────────────┐
│              FastAPI Backend (Python)                │
│                                                     │
│  main.py          wiki_loader.py    claude_client.py│
│  ┌─────────┐      ┌─────────────┐  ┌─────────────┐ │
│  │ /api/   │ ───► │ Load 16     │  │ Call Claude │ │
│  │ chat    │      │ wiki pages  │  │ API with    │ │
│  │         │      │ at startup  │  │ streaming   │ │
│  └─────────┘      └─────────────┘  └──────┬──────┘ │
└──────────────────────────────────────────┼─────────┘
                                           │ HTTPS
                                           ▼
                              ┌─────────────────────┐
                              │   Anthropic API      │
                              │   Claude Haiku       │
                              │   (free tier model)  │
                              └─────────────────────┘
```

**Request flow:**
1. User types question → frontend sends `POST /api/chat` with message + history
2. FastAPI receives it → passes wiki (system prompt) + history + message to Claude
3. Claude streams tokens back → FastAPI wraps each token as SSE event
4. Browser reads stream → appends each token to the last message in real time

---

## How to Run Locally

### Backend
```bash
cd backend
source .venv/Scripts/activate  # Windows
pip install -r requirements.txt
uvicorn main:app --reload
# Running at http://localhost:8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
# Running at http://localhost:3000
```

---

## API Reference

### `GET /api/health`
```json
{ "status": "ok", "wiki_pages_loaded": 16 }
```

### `POST /api/chat`
Request:
```json
{
  "message": "How do I get free accommodation?",
  "history": [
    { "role": "user", "content": "..." },
    { "role": "assistant", "content": "..." }
  ]
}
```
Response: `text/event-stream`
```
data: {"text": "You can"}
data: {"text": " get free"}
data: {"text": " accommodation through [work-exchange]..."}
data: [DONE]
```

---

## Reusable Pattern

This same codebase works for **any knowledge domain**:

| Domain | Swap `wiki/` with | Use case |
|---|---|---|
| HR chatbot | Company handbook | Employee Q&A |
| Legal assistant | Policy documents | Internal compliance |
| Product support | User manuals | Customer self-service |
| Onboarding bot | Training materials | New hire assistant |

**Business model:** Sell setup + hosting to organizations that want their own
AI assistant trained on their internal documents.
