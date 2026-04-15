"""
FastAPI backend for the Travel Wiki Chatbot.

Endpoints:
  GET  /api/health  — health check
  POST /api/chat    — streaming chat response (Server-Sent Events)
"""
import json
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from wiki_loader import load_wiki
from claude_client import stream_response

load_dotenv()

app = FastAPI(title="Travel Wiki Chatbot API")

# Allow requests from the Next.js dev server and any local origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load the wiki once when the server starts — stays in memory for all requests
wiki_content = load_wiki()
print(f"[startup] Loaded wiki — {len(wiki_content):,} characters across all pages")


# ---------- Request / Response models ----------

class HistoryMessage(BaseModel):
    role: str      # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[HistoryMessage] = []


# ---------- Endpoints ----------

@app.get("/api/health")
def health():
    return {"status": "ok", "wiki_pages_loaded": wiki_content.count("=== PAGE:")}


@app.post("/api/chat")
def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    history = [{"role": m.role, "content": m.content} for m in req.history]

    def event_stream():
        try:
            for chunk in stream_response(req.message, history, wiki_content):
                # SSE format: each event is "data: <json>\n\n"
                yield f"data: {json.dumps({'text': chunk})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        finally:
            yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
