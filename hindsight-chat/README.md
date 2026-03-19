# Hindsight Chat

A chatbot that builds up knowledge about you over time using [Hindsight](https://github.com/vectorize-io/hindsight) — open-source agent memory that works like human memory.

## What it does

- Every message you send is analyzed for personal facts, preferences, and work context
- Stored in Hindsight's memory bank (facts, opinions, experiences, observations)
- Injected back into every future response — the bot gets smarter the more you chat
- Side panel shows what it currently knows about you

## Prerequisites

- Docker (for the Hindsight memory server)
- Python 3.10+
- OpenRouter API key → [openrouter.ai](https://openrouter.ai)

## Setup

**1. Start Hindsight memory server**
```bash
docker run -d -p 8888:8888 \
  -e OPENAI_API_KEY=your_openai_key \
  vectorize/hindsight
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Set your API key**
```bash
export OPENROUTER_API_KEY=your_openrouter_key_here
```

**4. Run**
```bash
python app.py
```

Open **http://localhost:8000** in your browser.

## How it works

1. You send a message
2. Hindsight `recall()` fetches relevant memories about you
3. Those memories are injected into the system prompt
4. The LLM responds with your context in mind
5. A second LLM call extracts new facts from your message and stores them via `recall()`
6. The memory panel refreshes automatically

## Configuration

| Env var | Default | Description |
|---------|---------|-------------|
| `OPENROUTER_API_KEY` | required | Your OpenRouter key |
| `HINDSIGHT_URL` | `http://localhost:8888` | Hindsight server URL |
| `MODEL` | `openai/gpt-4o-mini` | Any OpenRouter model |
