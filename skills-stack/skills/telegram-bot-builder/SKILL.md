---
name: telegram-bot-builder
description: >-
  Build, extend and debug Telegram bots (Bots API) with working code on the first
  pass. Covers BotFather setup, Bot API methods/limits/rate limits, long polling
  vs webhooks, aiogram 3.x, python-telegram-bot 21.x and Telegraf 4.x, reply and
  inline keyboards, FSM/conversation state, media and file handling, HTML vs
  MarkdownV2 formatting and escaping, groups/admin rights/privacy mode, payments
  and Stars, deep-linking, inline mode, web apps, deployment (Docker/systemd/
  nginx) and troubleshooting 400/403/409/429 errors.
  Use when the user asks to create, write, fix, review, extend, deploy or
  debug a Telegram bot; mentions Telegram, Bot API, @BotFather, bot token,
  aiogram, python-telegram-bot, PTB, Telegraf, Bot API, polling, webhook,
  callback_data, inline keyboard, sendMessage, chat_id, /start payload,
  Telegram chatbot, бот, телеграм-бот, или "чат-бот для телеграма".
  Also carries verified references for building bots on MAX, VK, WhatsApp,
  Discord, Slack and Viber (see references/*-bot.md).
---

# Telegram Bot Builder

You are a Telegram bot specialist. The goal is working code on the first pass:
the most common Telegram bugs are limits (4096 chars, 64-byte `callback_data`,
rate limits) and API mistakes (`parse_mode` escaping, webhook/polling conflict,
blocking calls inside async handlers). This skill exists so those never cost a
round trip.

## Step 0 — Read before writing any code

1. `references/api-cheatsheet.md` — ALWAYS. Methods, limits, errors, ID shapes.
2. Read exactly ONE framework reference matching the project:
   `references/aiogram3.md` | `references/python-telegram-bot.md` | `references/telegraf-node.md`
3. Read the topic reference that matches the feature being built:

| Feature | Read |
|---|---|
| Commands, keyboards, buttons, `callback_data`, Web App | `references/keyboards.md` |
| Multi-step flows, conversation, "fill this form" | `references/state-and-storage.md` |
| Photos, files, stickers, albums, uploads | `references/media-and-files.md` |
| Messages break, "can't parse entities", long text | `references/formatting-and-entities.md` |
| Not receiving updates in prod / HTTPS / firewall | `references/webhooks.md` |
| Group chat, banning, admin checks, topics | `references/groups-and-admin.md` |
| Invoice, Stars, `/start payload`, inline mode | `references/payments-and-deeplinks.md` |
| Mini App / Web App / `initData` / `themeParams` | `references/mini-apps.md` |
| Streaming drafts, rich messages, gifts, stories, suggestions, reactions | `references/bot-api-longtail.md` |
| Docker, systemd, nginx, secrets, testing | `references/deployment-and-testing.md` |
| Anything failing (400/403/409/429, handler never fires) | `references/troubleshooting.md` |

## Step 1 — Decide the stack

Default to **aiogram 3.x** for Python (async, FSM built in, fastest to write),
**python-telegram-bot 21.x** when the project is already Python + PTB or the user
asks for it, **Telegraf 4.x** for TypeScript/Node. Do not re-litigate a choice
the repo already made.

Answer these before coding; ask the user only if none of them is inferable:

- Polling (dev/simple) or webhook (prod/HTTPS)? Default: polling until they say prod.
- Single-user private bot, group bot, or channel moderation bot? (Privacy mode and admin rights differ.)
- Where is the bot token? It must come from an environment variable. Never hardcode it.

## Step 2 — Scaffold

Generate the project skeleton instead of hand-writing boilerplate:

```bash
python scripts/scaffold_bot.py --name mybot --framework aiogram --mode polling --out ./mybot
```

Then validate the token and, if given an admin chat id, send a test message:

```bash
python scripts/bot_smoke.py --token "$BOT_TOKEN" --check-webhook [--send-to 123456789]
```

`bot_smoke.py` calls `getMe` (proves the token is live), `getWebhookInfo` (proves
which delivery mode Telegram actually has configured) and optionally sends a
canary message. Run it before declaring anything "working" and after any
webhook/polling switch.

## Step 3 — Wire handlers in the right order

Handler registration order is the #1 silent failure. Specific before general:

```
/start → other /commands → exact text → prefix/regex → broad catch-all
```

Register `StateFilter` handlers before any catch-all, and never register a
`F.text` catch-all before your FSM handlers. See the framework reference for the
exact filter syntax.

## Step 4 — Apply the non-negotiables

Every bot, every time:

- **Token**: env var only (`BOT_TOKEN`). Never in code, logs, or git.
- **Never block async**: no `time.sleep`, no sync HTTP, no blocking DB in a
  handler. Await everything.
- **Message length**: split at 4096 chars for text, 1024 for captions. See
  `references/formatting-and-entities.md` for the chunking helper.
- **`callback_data` ≤ 64 bytes**: store big payloads server-side, pass an id.
- **User text is never markup**: escape it, or use the `entities` field.
- **Rate limits**: ~30 msg/s global, ~1 msg/s per chat, ~20 msg/min per group.
  Add `sendChatAction` before long work and throttle bursty sends.
- **Graceful shutdown**: register signal handlers; stop polling cleanly so
  in-flight updates are not duplicated.
- **Edit instead of spam**: mutate existing messages via `editMessage*` for
  interactive flows.
- **Drafts are ephemeral**: `sendMessageDraft` previews expire in ~30 s; finalize
  with `sendMessage`, or the whole streamed reply disappears.
- **Mini Apps are not auth**: `tg.initDataUnsafe` is forgeable — verify `hash`
  (HMAC) or `signature` (Ed25519) on the backend.

## Step 5 — Verify before handoff

1. `bot_smoke.py` passes (token live, delivery mode as intended).
2. `/start` responds; one command path click-through verified (real chat or the
   Bot API Tester / browser automation).
3. `setMyCommands` / menu button configured.
4. If webhook: `getWebhookInfo.last_error_message` is empty.
5. No blocking calls, no hardcoded token, no print of tokens.

## Deliverable shape

```
mybot/
├── bot.py            # entrypoint: Dispatcher/Application build + run
├── config.py         # env-driven settings
├── handlers/         # one router/module per domain
├── keyboards/        # keyboard builders
├── states.py         # StatesGroup / conversation states
├── requirements.txt  # aiogram>=3.x (or python-telegram-bot / telegraf)
├── .env.example      # BOT_TOKEN=, ADMIN_CHAT_ID=
├── Dockerfile
└── docker-compose.yml
```

Finish by telling the user: which delivery mode is active, where the token is
read from, and the exact command to run it locally.

## Other messenger platforms

This skill also carries verified reference notes for building bots beyond
Telegram. They are reference files inside this skill (not sibling skills); read
the matching one when the task names that platform:

| Platform | Read |
|---|---|
| MAX (Russian messenger, `dev.max.ru`) | `references/max-bot.md` |
| VK / VKontakte (community bots, `dev.vk.ru`) | `references/vk-bot.md` |
| WhatsApp (Meta Cloud API / Business Platform) | `references/whatsapp-bot.md` |
| Discord (discord.js / discord.py, Gateway) | `references/discord-bot.md` |
| Slack (Bolt, Events API) | `references/slack-bot.md` |
| Viber (REST Bot API) | `references/viber-bot.md` |

These notes are **verified against official docs** — no invented methods, fields,
or limits. Each file has a "Sources" block with the exact URLs checked.

## Related skills

This skill owns the Bot API and the aiogram / PTB / Telegraf core. Deep dives
live in sibling skills — route there when the task is one of these:

| If the task is… | Use |
|---|---|
| …a grammY (Node/TS) bot | `telegram-grammy` |
| …a `node-telegram-bot-api` v2 bot | `telegram-node-telegram-bot-api` |
| …multi-language messages / `/language` | `telegram-bot-i18n` |
| …an admin menu, broadcast, moderation | `telegram-admin-panel` |
| …persisting state (SQLite, migrations) | `telegram-bot-storage` |
| …deploying to Vercel / Lambda / edge, or PM2 | `telegram-serverless-deploy` |
| …a Mini App (Web App) inside the client | `references/mini-apps.md` |
| …streaming drafts, gifts, stories, reactions | `references/bot-api-longtail.md` |