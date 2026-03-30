# Lab 8 — Report

Paste your checkpoint evidence below. Add screenshots as image files in the repo and reference them with `![description](path)`.

## Task 1A — Bare agent

<!-- Paste the agent's response to "What is the agentic loop?" and "What labs are available in our LMS?" -->

## Task 1B — Agent with LMS tools

<!-- Paste the agent's response to "What labs are available?" and "Describe the architecture of the LMS system" -->

## Task 1C — Skill prompt

<!-- Paste the agent's response to "Show me the scores" (without specifying a lab) -->

## Task 2A — Deployed agent

<!-- Paste a short nanobot startup log excerpt showing the gateway started inside Docker -->

```
nanobot-1  | Using config: /app/nanobot/config.resolved.json
nanobot-1  | 🐈 Starting nanobot gateway version 0.1.4.post6 on port 18790...
nanobot-1  | 2026-03-27 16:00:59.531 | INFO     | nanobot.channels.manager:_init_channels:58 - WebChat channel enabled
nanobot-1  | ✓ Channels enabled: webchat
nanobot-1  | 2026-03-27 16:01:00.624 | INFO     | nanobot_webchat.channel:start:72 - WebChat starting on 0.0.0.0:8765
nanobot-1  | 2026-03-27 16:01:03.436 | INFO     | nanobot.agent.tools.mcp:connect_mcp_servers:246 - MCP server 'lms': connected, 9 tools registered
nanobot-1  | 2026-03-27 16:01:03.436 | INFO     | nanobot.agent.loop:run:280 - Agent loop started
```

**Files created/modified:**
- `nanobot/entrypoint.py` — Resolves environment variables into config at runtime, launches nanobot gateway
- `nanobot/Dockerfile` — Multi-stage build with uv, installs nanobot, mcp, and webchat plugin
- `nanobot/config.json` — Base config (resolved at runtime by entrypoint.py)
- `docker-compose.yml` — Enabled nanobot service with container-local URLs
- `caddy/Caddyfile` — Added `/ws/chat` route proxied to nanobot webchat port

**Checkpoint verification:**
- `docker compose ps` shows nanobot service running
- WebSocket test returns real lab data from LMS backend:

```json
{"type":"text","content":"Here are the available labs:\n\n1. **Lab 01** – Products, Architecture & Roles\n2. **Lab 02** — Run, Fix, and Deploy a Backend Service\n3. **Lab 03** — Backend API: Explore, Debug, Implement, Deploy\n4. **Lab 04** — Testing, Front-end, and AI Agents\n5. **Lab 05** — Data Pipeline and Analytics Dashboard\n6. **Lab 06** — Build Your Own Agent\n7. **Lab 07** — Build a Client with an AI Coding Agent\n8. **lab-08**"}
```

## Task 2B — Web client

<!-- Screenshot of a conversation with the agent in the Flutter web app -->

**Files created/modified:**
- Added `nanobot-websocket-channel` as git submodule
- `nanobot/pyproject.toml` — Added `nanobot-webchat` dependency
- `docker-compose.yml` — Enabled `client-web-flutter` service and caddy Flutter volume mount
- `caddy/Caddyfile` — Added `/flutter*` route serving Flutter build output

**Checkpoint verification:**
- WebSocket endpoint responds at `ws://localhost:42002/ws/chat?access_key=abcd`
- Flutter web client accessible at `http://localhost:42002/flutter/`
- Access key: `abcd` (from `NANOBOT_ACCESS_KEY` in `.env.docker.secret`)

**Test command:**
```bash
uv run --with websockets python3 -c "
import asyncio, websockets, json
async def test():
    async with websockets.connect('ws://localhost:42002/ws/chat?access_key=abcd') as ws:
        await ws.send(json.dumps({'content': 'What labs are available?'}))
        print(await asyncio.wait_for(ws.recv(), timeout=60))
asyncio.run(test())
"
```

**Web client screenshot:**
Access `http://<vm-ip>:42002/flutter/` in browser, enter access key `abcd`, and ask:
- "What can you do in this system?"
- "What labs are available?"

## Task 3A — Structured logging

<!-- Paste happy-path and error-path log excerpts, VictoriaLogs query screenshot -->

## Task 3B — Traces

<!-- Screenshots: healthy trace span hierarchy, error trace -->

## Task 3C — Observability MCP tools

<!-- Paste agent responses to "any errors in the last hour?" under normal and failure conditions -->

## Task 4A — Multi-step investigation

<!-- Paste the agent's response to "What went wrong?" showing chained log + trace investigation -->

## Task 4B — Proactive health check

<!-- Screenshot or transcript of the proactive health report that appears in the Flutter chat -->

## Task 4C — Bug fix and recovery

<!-- 1. Root cause identified
     2. Code fix (diff or description)
     3. Post-fix response to "What went wrong?" showing the real underlying failure
     4. Healthy follow-up report or transcript after recovery -->
