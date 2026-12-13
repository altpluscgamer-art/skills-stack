# Troubleshooting & common errors

What this covers: the most frequent Telegram Bot API errors and how to fix them, why a handler might never fire, a rate-limit strategy, logging tips, and a pre-production checklist.

## Table of Contents

- [Common errors](#common-errors)
- [Why my handler never fires](#why-my-handler-never-fires)
- [Rate-limit strategy](#rate-limit-strategy)
- [Logging tips](#logging-tips)
- [Pre-prod checklist](#pre-prod-checklist)
- [Official references](#official-references)

## Common errors

| Error | Likely cause | Fix |
|-------|--------------|-----|
| `400 chat not found` | Bot not in the chat / wrong chat_id / privacy mode blocking | Ensure the bot is a member, use the correct id (channels need `@channelusername` or the id), disable privacy mode in BotFather |
| `400 message is not modified` | Editing identical content (same text/markup) | Check the content before editing; catch and ignore this error |
| `400 can't parse entities` | Malformed HTML / MarkdownV2 in `parse_mode` | Validate markup (escape `_ * [ ] ( ) ~ \` > # + - = | { } . !` in MarkdownV2); use `text` without parse_mode when unsure |
| `400 message text is too long` | Text over **4096 chars** | Split into chunks of ≤ 4096 and send sequentially |
| `400 query is too long` | `callback_data` over **64 bytes** | Keep callback_data ≤ 64 bytes (use a DB id / short code) |
| `400 reply message not found` | The `reply_to_message_id` no longer exists | Re-fetch or drop the reply reference |
| `400 message to delete not found` | Already deleted, or older than **48 hours** | Ignore; only messages < 48h old are deletable |
| `403 bot was blocked by the user` | User blocked the bot | Remove the user from state, stop sending to them |
| `403 bot can't send messages to this chat` | Bot kicked / restricted in a group | Re-add or grant rights; check `getChatMember` |
| `403 bot is not a member` | Bot not in the chat (channels/groups) | Invite the bot before sending |
| `409 Conflict` | Polling + webhook, or two polling instances | Use one mode; `deleteWebhook` before switching to polling |
| `429 Too Many Requests` | Rate limit exceeded | Honor `retry_after`; throttle (see below) |
| `400 can't find file` | `file_id` invalid / expired / from another bot | Re-send the file to get a fresh id; file_ids are per-bot and expire after ~1 day of idleness |\n| `500 Internal Server Error` | Telegram-side failure | Retry with backoff; don't hammer it |\n| `502` | Telegram transient / network | Retry with exponential backoff |\n\n> HTTP status is the fastest triage signal: **400** = your payload is invalid, **403** = permission/blocked, **409** = mode conflict, **429** = throttled, **5xx** = Telegram's side (retry).

```python
# handle 429 with retry_after (aiogram)
from aiogram.exceptions import TelegramRetryAfter
try:
    await bot.send_message(chat_id, text)
except TelegramRetryAfter as e:
    await asyncio.sleep(e.retry_after)
    await bot.send_message(chat_id, text)
```

## Why my handler never fires

Check, in order:

1. **Privacy mode** — with privacy mode ON (default), bots don't get non-command messages in groups unless the message is a reply to the bot. Disable it in BotFather, or use `/setprivacy` off.
2. **Filter / registration order** — a catch-all handler registered **before** a specific one swallows the update. Register specific handlers first.
3. **`allowed_updates`** — the update type must be subscribed (e.g. `callback_query`, `inline_query`, `pre_checkout_query`). Polling via `dp.start_polling(allowed_updates=...)`; webhook via `setWebhook?allowed_updates=...`.
4. **FSM state mismatch** — the handler's state filter (`FSMFilter`) doesn't match the current state, so it's skipped.
5. **Webhook vs polling mismatch** — `getWebhookInfo` shows a webhook is set, but you're polling (or vice-versa) → `409`. `deleteWebhook` first.
6. **Wrong router included** — aiogram: you registered a `Router` but never included it in the dispatcher (`dp.include_router(r)`).
7. **Chat type** — a handler restricted to `F.ChatType.PRIVATE` won't fire in groups; check `msg.chat.type`.

## Rate-limit strategy

Limits (verified): ~**30 msg/s** globally, ~**20 msg/min** per group/supergroup/channel, ~**1 msg/s** per private chat. `429` carries `retry_after` (seconds).

Use a **token bucket** or an **asyncio queue with per-chat delays**. A common pattern: `sendChatAction` (typing) then the real send, with a minimum gap per chat.

```python
# per-chat min-interval throttle (aiogram)
import asyncio, time
_last = {}
async def throttled_send(bot, chat_id, **kw):
    now = time.monotonic()
    gap = now - _last.get(chat_id, 0)
    if gap < 1.0:                      # ~1 msg/s per chat
        await asyncio.sleep(1.0 - gap)
    _last[chat_id] = time.monotonic()
    await bot.send_message(chat_id, **kw)
```

For bursts (e.g. a broadcast), queue sends and honor `retry_after` on `429`; never fire-and-forget without a delay.

## Logging tips

- Log `update_id`, `chat_id`, `user_id` for correlation; include a request id in webhook logs.
- **Never log the token** — redact any exception text that could contain it.
- Log exceptions with full `traceback` (`logging.exception("...")`), and `429` with the `retry_after` value.
- Structured JSON logs in production; debug logs only in dev.

## Pre-prod checklist

1. `getMe` — bot token valid and bot exists.
2. `sendMessage` to your own admin id — bot can send.
3. `setMyCommands` — menu commands registered (≤ **100** commands).
4. `getWebhookInfo` — `last_error` empty, `url` correct (or polling active, not both).
5. Bot **admin rights** in the group (delete/edit/pin messages as needed).
6. **Privacy mode** decision made (on/off) in BotFather.
7. Graceful shutdown wired (see deployment reference).

## When in doubt

- Reproduce minimally: call the raw Bot API via `curl` with the exact same args to see if the failure is your code or the API.
- Compare `getWebhookInfo` (polling) against your handler routing (`allowed_updates`) — most "never fires" bugs land here.
- Re-read the `429` `retry_after` before throttling manually; guessing delays causes duplicate floods.

## Official references

- [Telegram Bot API](https://core.telegram.org/bots/api) — methods and error descriptions
- [Bots FAQ (privacy mode, rate limits)](https://core.telegram.org/bots/faq)
- [Bot API errors & 429 handling](https://core.telegram.org/bots/api#making-requests)
