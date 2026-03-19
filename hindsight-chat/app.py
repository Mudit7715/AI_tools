"""
Hindsight Chat — A chatbot that builds up knowledge about you over time.

Each message you send is analyzed for personal facts, preferences, and work context.
These are stored in Hindsight's memory and injected into every future response.

Prerequisites:
    1. Run Hindsight server:
       docker run -d -p 8888:8888 \
         -e OPENAI_API_KEY=$OPENAI_API_KEY \
         vectorize/hindsight

    2. Install deps:
       pip install -r requirements.txt

    3. Set env vars:
       export OPENROUTER_API_KEY=your_key_here

    4. Run:
       python app.py
       Open http://localhost:8000
"""

import os
import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from openai import OpenAI
from hindsight_client import Hindsight

# ── Config ─────────────────────────────────────────────────────────────────────
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "YOUR_OPENROUTER_API_KEY_HERE")
HINDSIGHT_URL      = os.environ.get("HINDSIGHT_URL", "http://localhost:8888")
MODEL              = os.environ.get("MODEL", "openai/gpt-4o-mini")
BANK_ID            = "user-profile"

# ── Clients ────────────────────────────────────────────────────────────────────
llm    = OpenAI(api_key=OPENROUTER_API_KEY, base_url="https://openrouter.ai/api/v1")
memory = Hindsight(base_url=HINDSIGHT_URL)
app    = FastAPI(title="Hindsight Chat")

# ── Prompts ────────────────────────────────────────────────────────────────────
CHAT_SYSTEM = """You are a personal assistant who knows this user well.
Here is what you remember about them:

{memories}

Use this context to give personalised, specific responses. Reference what you know naturally — don't recite it. If you have no memories yet, just chat normally and learn."""

EXTRACT_SYSTEM = """Extract factual statements about the user from their message.
Focus on: preferences, work context, projects, goals, personality traits, opinions.
Return one fact per line. If nothing worth storing, return exactly: NONE"""


# ── Routes ─────────────────────────────────────────────────────────────────────
class Message(BaseModel):
    content: str


@app.post("/chat")
async def chat(msg: Message):
    # 1. Recall relevant memories for this query
    try:
        recalled    = memory.recall(bank_id=BANK_ID, query=msg.content)
        results     = recalled.get("results") or []
        memory_text = "\n".join(r.get("content", "") for r in results if r.get("content"))
    except Exception:
        memory_text = ""

    memory_context = memory_text or "No memories yet — this is our first conversation."

    # 2. Generate response with memory context injected
    response = llm.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": CHAT_SYSTEM.format(memories=memory_context)},
            {"role": "user",   "content": msg.content},
        ],
    )
    reply = response.choices[0].message.content

    # 3. Extract facts from user's message and store them
    extraction = llm.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": EXTRACT_SYSTEM},
            {"role": "user",   "content": msg.content},
        ],
    )
    facts = extraction.choices[0].message.content.strip()
    if facts and facts.upper() != "NONE":
        for fact in facts.split("\n"):
            fact = fact.strip().lstrip("-•* ")
            if fact:
                memory.retain(bank_id=BANK_ID, content=fact)

    return {"reply": reply, "facts_stored": facts if facts.upper() != "NONE" else None}


@app.get("/memory")
async def get_memory():
    """Return everything Hindsight has learned about the user."""
    try:
        result  = memory.recall(bank_id=BANK_ID, query="user preferences work personality goals projects")
        results = result.get("results") or []
        items   = [r.get("content", "") for r in results if r.get("content")]
        return {"memories": items}
    except Exception as e:
        return {"memories": [], "error": str(e)}


@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_UI


# ── Inline UI ──────────────────────────────────────────────────────────────────
HTML_UI = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Hindsight Chat</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
           background: #0f0f0f; color: #e8e8e8; height: 100vh; display: flex; flex-direction: column; }

    header { padding: 14px 24px; border-bottom: 1px solid #222;
             display: flex; align-items: center; gap: 10px; background: #141414; }
    header h1 { font-size: 16px; font-weight: 600; color: #fff; }
    .badge { font-size: 11px; background: #1a3a2a; color: #4ade80; padding: 2px 8px;
             border-radius: 99px; border: 1px solid #2d6a4a; }

    .layout { display: flex; flex: 1; overflow: hidden; }

    /* Chat */
    .chat-pane { flex: 1; display: flex; flex-direction: column; }
    .messages  { flex: 1; overflow-y: auto; padding: 20px 24px; display: flex;
                 flex-direction: column; gap: 12px; }

    .msg { max-width: 72%; padding: 10px 14px; border-radius: 12px; line-height: 1.5;
           font-size: 14px; white-space: pre-wrap; word-break: break-word; }
    .msg.user { align-self: flex-end; background: #1d4ed8; color: #fff; border-bottom-right-radius: 4px; }
    .msg.bot  { align-self: flex-start; background: #1e1e1e; border: 1px solid #2a2a2a;
                border-bottom-left-radius: 4px; }
    .msg.system { align-self: center; font-size: 12px; color: #555; font-style: italic; background: none; }

    .input-row { padding: 16px 24px; border-top: 1px solid #222; display: flex; gap: 10px; background: #141414; }
    textarea   { flex: 1; background: #1e1e1e; border: 1px solid #333; border-radius: 8px;
                 color: #e8e8e8; padding: 10px 14px; font-size: 14px; resize: none;
                 outline: none; transition: border-color .2s; line-height: 1.5; }
    textarea:focus { border-color: #1d4ed8; }
    button { background: #1d4ed8; color: #fff; border: none; border-radius: 8px;
             padding: 0 20px; font-size: 14px; font-weight: 500; cursor: pointer;
             transition: background .2s; white-space: nowrap; }
    button:hover    { background: #2563eb; }
    button:disabled { background: #333; color: #666; cursor: not-allowed; }

    /* Memory panel */
    .memory-pane { width: 280px; border-left: 1px solid #222; background: #0c0c0c;
                   display: flex; flex-direction: column; overflow: hidden; }
    .memory-pane h2 { padding: 14px 16px; font-size: 12px; font-weight: 600;
                      color: #666; text-transform: uppercase; letter-spacing: .06em;
                      border-bottom: 1px solid #1a1a1a; }
    .memory-list { flex: 1; overflow-y: auto; padding: 12px; display: flex;
                   flex-direction: column; gap: 6px; }
    .memory-item { background: #141414; border: 1px solid #222; border-radius: 6px;
                   padding: 8px 10px; font-size: 12px; color: #aaa; line-height: 1.4; }
    .memory-item::before { content: "•"; color: #4ade80; margin-right: 6px; }
    .empty-memory { color: #444; font-size: 12px; text-align: center; padding: 24px 12px;
                    line-height: 1.6; }
  </style>
</head>
<body>
  <header>
    <h1>Hindsight Chat</h1>
    <span class="badge">Memory Active</span>
  </header>

  <div class="layout">
    <div class="chat-pane">
      <div class="messages" id="messages">
        <div class="msg system">Say anything. I'll remember it for next time.</div>
      </div>
      <div class="input-row">
        <textarea id="input" rows="1" placeholder="Tell me about yourself, your work, your goals…"
                  onkeydown="handleKey(event)"></textarea>
        <button id="sendBtn" onclick="send()">Send</button>
      </div>
    </div>

    <div class="memory-pane">
      <h2>What I know about you</h2>
      <div class="memory-list" id="memoryList">
        <div class="empty-memory">Nothing yet.<br/>Start chatting and I'll build up a profile.</div>
      </div>
    </div>
  </div>

  <script>
    async function send() {
      const input = document.getElementById("input");
      const text  = input.value.trim();
      if (!text) return;

      appendMsg(text, "user");
      input.value = "";
      autoResize(input);
      setLoading(true);

      try {
        const res  = await fetch("/chat", {
          method: "POST", headers: {"Content-Type": "application/json"},
          body: JSON.stringify({ content: text })
        });
        const data = await res.json();
        appendMsg(data.reply, "bot");
        refreshMemory();
      } catch (e) {
        appendMsg("Error: could not reach the server.", "bot");
      } finally {
        setLoading(false);
      }
    }

    function appendMsg(text, role) {
      const div  = document.createElement("div");
      div.className = `msg ${role}`;
      div.textContent = text;
      const msgs = document.getElementById("messages");
      msgs.appendChild(div);
      msgs.scrollTop = msgs.scrollHeight;
    }

    async function refreshMemory() {
      const res   = await fetch("/memory");
      const data  = await res.json();
      const list  = document.getElementById("memoryList");
      if (!data.memories || data.memories.length === 0) return;

      list.innerHTML = "";
      data.memories.forEach(m => {
        const item       = document.createElement("div");
        item.className   = "memory-item";
        item.textContent = m;
        list.appendChild(item);
      });
    }

    function setLoading(on) {
      document.getElementById("sendBtn").disabled = on;
      document.getElementById("sendBtn").textContent = on ? "…" : "Send";
    }

    function handleKey(e) {
      if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); }
      setTimeout(() => autoResize(e.target), 0);
    }

    function autoResize(el) {
      el.style.height = "auto";
      el.style.height = Math.min(el.scrollHeight, 120) + "px";
    }

    // Refresh memory panel every 10s
    setInterval(refreshMemory, 10000);
    refreshMemory();
  </script>
</body>
</html>"""

if __name__ == "__main__":
    print("🧠  Hindsight Chat running at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
