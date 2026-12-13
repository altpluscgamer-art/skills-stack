# Deployment & testing

What this covers: choosing polling vs webhook in production, containerizing the bot (Docker / Docker Compose), systemd units, nginx reverse proxy for webhook, secrets handling, graceful shutdown, scaling constraints, and testing without real users (Bot API Tester, mocks, pytest-asyncio, smoke tests).

## Table of Contents

- [Polling vs webhook](#polling-vs-webhook)
- [Dockerfile](#dockerfile)
- [docker-compose](#docker-compose)
- [systemd unit](#systemd-unit)
- [nginx reverse proxy (webhook)](#nginx-reverse-proxy-webhook)
- [Secrets](#secrets)
- [Graceful shutdown](#graceful-shutdown)
- [Scaling constraints](#scaling-constraints)
- [Testing without real users](#testing-without-real-users)
- [Logging](#logging)
- [Smoke-test commands](#smoke-test-commands)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Polling vs webhook

- **Polling** — simplest, no public endpoint needed, fine for dev and small bots. One process per token.
- **Webhook** — required at scale (multiple workers) and for low latency; needs a public HTTPS endpoint with a **valid TLS cert**. Telegram delivers updates via POST; you must return `200` quickly (≤ a few seconds) or Telegram retries.

Webhook is set with `setWebhook` (`?url=...&allowed_updates=...&secret_token=...`) and verified with `getWebhookInfo`. Never run polling and webhook simultaneously on one token (`409 Conflict`).

```bash
# set / clear / inspect a webhook
curl -X POST "https://api.telegram.org/bot$TOKEN/setWebhook" \
  -d url="https://bot.example.com/bot" -d secret_token="MY_SECRET"
curl "https://api.telegram.org/bot$TOKEN/getWebhookInfo"
curl -X POST "https://api.telegram.org/bot$TOKEN/deleteWebhook"
```

## Dockerfile

Use a slim base, a **non-root** user, copy code, install deps, and run the bot. Node bots (Telegraf) use `node:22-alpine`.

```dockerfile
# Python bot (aiogram / PTB)
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd -m botuser
USER botuser
CMD ["python", "bot.py"]
```

```dockerfile
# Node bot (Telegraf)
FROM node:22-alpine
WORKDIR /app
COPY package*.json .
RUN npm ci --omit=dev
COPY . .
USER node
CMD ["node", "bot.js"]
```

## docker-compose

Compose the bot with its dependencies (e.g. Redis for state), use `env_file`, restart policy, and a healthcheck that calls `getMe`.

```yaml
services:
  bot:
    build: .
    env_file: .env            # never commit .env
    restart: unless-stopped
    depends_on: [redis]
    healthcheck:
      test: ["CMD", "python", "-c", "import os,urllib.request;urllib.request.urlopen(f'https://api.telegram.org/bot{os.environ[\"BOT_TOKEN\"]}/getMe')"]
      interval: 30s
      timeout: 10s
      retries: 3
  redis:
    image: redis:7-alpine
    restart: unless-stopped
```

## systemd unit

For bare-metal hosts, a unit file keeps the bot alive and restarts on crash.

```ini
[Unit]
Description=Telegram bot
After=network.target

[Service]
User=botuser
WorkingDirectory=/opt/bot
Environment=BOT_TOKEN=123:ABC
Environment=ADMIN_ID=987654321
ExecStart=/usr/bin/python3 /opt/bot/bot.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

## nginx reverse proxy (webhook)

A public HTTPS endpoint with a valid TLS cert (Let's Encrypt). Telegram only accepts HTTPS.

```nginx
server {
    listen 443 ssl;
    server_name bot.example.com;
    ssl_certificate     /etc/letsencrypt/live/bot.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/bot.example.com/privkey.pem;

    location /bot {
        proxy_pass http://127.0.0.1:8080;      # your webhook handler
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_read_timeout 60s;
    }
}
```

## Secrets

- **Env vars only** (BOT_TOKEN, provider tokens, DB URLs). Never hard-code.
- **`.env` never committed** — add to `.gitignore`, use `env_file` in compose.
- **Production:** use Docker secrets / a secret manager; never bake tokens into images or logs.
- Logs must never contain the token (redact it if it appears).

## Graceful shutdown

Stop polling cleanly so you don't get duplicate messages on restart (updates are re-delivered if not acknowledged).

```python
# aiogram — stop polling and wait for the dispatcher
await bot.session.close()
await dp.stop_polling()
await dp.storage.close()
```

```python
# PTB — run_polling() handles SIGINT/SIGTERM
app.run_polling(allowed_updates=Update.ALL_TYPES)
```

```js
// Telegraf — graceful stop
await bot.stop('SIGTERM');
```

For webhooks, return `200` fast; do long work in a queue/worker, not in the webhook handler.

## Scaling constraints

- **One webhook endpoint** per bot; `setWebhook` `max_connections` (default 40) controls parallel workers against that endpoint.
- **Do NOT run two polling instances against one token** → `409 Conflict`. Only one polling process.
- For horizontal scale, use webhook + a shared state backend (Redis).

## Testing without real users

- **Bot API Tester** (`botapi-tester` / local emulator) — a local mock Telegram API so you can drive your bot without hitting production.
- **Monkeypatch the session** — aiogram/PTB let you inject a fake session/aiohttp transport that returns canned responses.
- **pytest-asyncio fixtures** — call your handlers with a fabricated `Message`/`Update` and assert on the bot's calls.

```python
# pytest-asyncio — drive a handler with a fake Message
import pytest
from aiogram.types import Message, Chat, User

@pytest.mark.asyncio
async def test_start_handler(dp, bot):
    msg = Message(message_id=1, date=..., chat=Chat(id=123, type="private"),
                  from_user=User(id=1, is_bot=False, first_name="T"),
                  text="/start")
    await dp.feed_update(bot, Update(update_id=1, message=msg))
```

- **Smoke test** — `getMe`, then `sendMessage` to your admin id.
- **UI end-to-end** — use `browser-skill` / Playwright to open a real bot in a **private self-chat** (`@<bot>?start=...`) and click through it.

## Logging

Structured logging with `update_id` / `chat_id` / `user_id` context. **Never log the token.**

```python
import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("bot")
# per-update context
log.info("update %s from chat %s user %s", update.update_id, chat_id, user_id)
```

## Smoke-test commands

```bash
# health: does the bot answer?
curl "https://api.telegram.org/bot$TOKEN/getMe"
# webhook state / last error
curl "https://api.telegram.org/bot$TOKEN/getWebhookInfo"
# send a message to yourself (admin id)
curl -X POST "https://api.telegram.org/bot$TOKEN/sendMessage" \
  -d chat_id=$ADMIN_ID -d text="Deploy OK"
```

## Pitfalls / gotchas

- **Token in logs/git** — the most common leak; redact and rotate immediately.
- **Webhook behind a proxy without correct `X-Forwarded-Proto`** → Telegram sees http and rejects; set the header and `proxy_pass` correctly.
- **No graceful shutdown** → duplicate messages on restart (updates re-delivered).
- **Two polling instances → `409 Conflict`** — only one polling process per token.
- **`.env` committed** — remove from git history and rotate the token.
- **Webhook must return 200 fast**; long handlers cause retries and duplicate processing.

## Official references

- [Telegram Bot API — setWebhook / getWebhookInfo / deleteWebhook](https://core.telegram.org/bots/api)
- [Bots FAQ — webhook vs polling](https://core.telegram.org/bots/faq)
- [Docker docs — Compose](https://docs.docker.com/compose/)
- [systemd — service units](https://www.freedesktop.org/software/systemd/man/systemd.service.html)
