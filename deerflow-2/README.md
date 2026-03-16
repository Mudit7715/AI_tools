# DeerFlow 2.0 Demo

## What is DeerFlow 2.0?
DeerFlow 2.0 is ByteDance's open-source SuperAgent harness that can autonomously research, write code, and create content for multi-hour tasks. It coordinates multiple subagents with persistent memory, sandboxed execution, and adaptive replanning — making it one of the most capable open-source agentic frameworks released in early 2026.

## What this demo does
Simulates a DeerFlow 2.0 SuperAgent orchestrating three subagents (research, code, writer) with persistent memory to produce a comparison of open-source AI agent frameworks.

> **Note:** This is a simulation using mock data. DeerFlow 2.0 is a framework, not a hosted API. For the real thing, see the GitHub repo.

## Setup

```bash
# No dependencies — uses Python standard library only
python demo.py
```

## Output
You'll see the SuperAgent dispatching three subagents step by step, saving memory between each call, and producing a final markdown summary with a framework comparison table.

```
============================================================
🦌 DeerFlow 2.0 SuperAgent
============================================================
Task: Research the latest open-source AI agent frameworks...
...
✅ Task complete! Final output:
# Open-Source AI Agent Frameworks — Comparison Summary
...
```

## Real DeerFlow 2.0
- GitHub: https://github.com/bytedance/deer-flow
- Released: March 2026 by ByteDance
- License: Apache 2.0
