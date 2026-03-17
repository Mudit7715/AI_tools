# HeyReach MCP Demo

**HeyReach** is the first LinkedIn automation tool with an official MCP (Model Context Protocol) server — meaning you can connect Claude, ChatGPT, or any LLM directly to your LinkedIn outreach stack via plain English.

Tell your AI agent: *"Add these 50 leads to my active campaign and pause any campaign with under 20% acceptance rate"* — and it runs end-to-end without touching a dashboard.

## What this demo does

Calls the HeyReach REST API to:
1. List your active LinkedIn campaigns
2. Add a lead to the first active campaign

This is the underlying REST API that the MCP server wraps — so you can see exactly what the agent is doing under the hood.

## Setup

```bash
pip install -r requirements.txt
export HEYREACH_API_KEY=your_key_here   # from HeyReach → Settings → API Keys
python demo.py
```

## MCP Server (the real magic)

Install and run the MCP server to connect any LLM to HeyReach:

```bash
npx heyreach-mcp-server --api-key=$HEYREACH_API_KEY
```

Then add it to Claude Desktop's `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "heyreach": {
      "command": "npx",
      "args": ["heyreach-mcp-server", "--api-key=YOUR_KEY"]
    }
  }
}
```

Now Claude can manage your entire LinkedIn outreach pipeline in natural language.

## Resources

- HeyReach MCP page: https://www.heyreach.io/mcp
- REST API docs: https://documenter.getpostman.com/view/23808049/2sA2xb5F75
- MCP server GitHub: https://github.com/bcharleson/heyreach-mcp
