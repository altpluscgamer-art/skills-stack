# Telegram Bot API — Cheatsheet

What this covers: how to reach the Bot API, every core method you will actually call when building a production bot, the shape of the objects you get back, the exact numeric/rate limits that will bite you, and how HTTP errors map to real causes. Written for an agent that already knows Python/Node and Telegram basics.

## Table of Contents

- [How to reach the API](#how-to-reach-the-api)
- [Request body / quick reference](#request-body--quick-reference)
- [Message object essentials](#message-object-essentials)
- [Numeric limits & rate limits](#numeric-limits--rate-limits)
- [HTTP status / API errors](#http-status--api-errors)
- [ID shapes](#id-shapes)
- [BotFather & token](#botfather--token)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## How to reach the API

Every method is a POST (or GET) to `https://api.telegram.org/bot<TOKEN>/<method>` with a JSON body (or `multipart/form-data` when uploading a file).

```python
# Validate a token before doing anything else; getMe() -> User object or 401
import httpx
r = httpx.get(f"https://api.telegram.org/bot{TOKEN}/getMe")
me = r.json()["result"]          # {"id": 123456, "is_bot": True, "username": "MyBot"}
```

- Token format: `<bot_id>:<secret>`, e.g. `1234567890:AAF...`. The `bot` prefix is not part of the token — it is only in the URL.
- If `getMe` returns `401 Unauthorized`, the token is wrong or revoked. Never proceed with a bad token.
- The endpoint is stateless; every method call is independent. There is no session, no auth header — the token IS the credential.

## Request body / quick reference

| Method | Key params | Notes |
|---|---|---|
| `sendMessage` | `chat_id, text, parse_mode, reply_markup, link_preview_options` | Text ≤ 4096 chars. Reply keyboard or inline keyboard via `reply_markup`. |
| `sendPhoto` | `chat_id, photo, caption, parse_mode` | `photo` = file_id, URL, or multipart upload (≤ 10 MB). Caption ≤ 1024. |
| `sendDocument` | `chat_id, document, caption` | Any file ≤ 50 MB via upload; ≤ 20 MB via URL. |
| `sendVideo` | `chat_id, video, caption, thumbnail` | ≤ 50 MB upload. `thumbnail` (≤ 5 MB) optional. |
| `sendAudio` | `chat_id, audio, caption, duration, title` | `audio` = mp3/m4a file or file_id. |
| `sendAnimation` | `chat_id, animation, caption` | GIF/MP4 ≤ 50 MB upload. |
| `sendSticker` | `chat_id, sticker` | ≤ 512 KB. Animated/static/video stickers accepted. |
| `sendVoice` | `chat_id, voice, caption` | OGG/OPUS voice note. |
| `sendVideoNote` | `chat_id, video_note, length` | Square, ≤ 1 min, ≤ 20 MB. |
| `sendMediaGroup` | `chat_id, media` | Array of 2–10 `InputMedia*` items. All same type. |
| `sendChatAction` | `chat_id, action` | `typing`, `upload_photo`, `upload_video`, `record_video`, `upload_document`, `record_audio`, `upload_audio`, `find_location`. |
| `sendContact` | `chat_id, phone_number, first_name` | Plus optional `last_name`, `vcard`. |
| `sendLocation` | `chat_id, latitude, longitude` | Add `live_period` for live location (60–86400 s). |
| `sendVenue` | `chat_id, latitude, longitude, title, address` | Wraps a location with a venue card. |
| `sendPoll` | `chat_id, question, options, type` | `type`: `regular` or `quiz`; options ≤ 100, each ≤ 100 chars. |
| `sendDice` | `chat_id, emoji` | Emoji: `🎲`, `🎯`, `🎳`, `🎰`, `🏀`, `⚽`. |
| `sendInvoice` | `chat_id, title, description, payload, currency, prices` | Requires `payments` provider token. |
| `sendReaction` | `chat_id, message_id, reaction` | Array of `ReactionTypeEmoji` / `ReactionTypeCustomEmoji`. |
| `forwardMessage` | `chat_id, from_chat_id, message_id` | Forwards without editing. |
| `copyMessage` | `chat_id, from_chat_id, message_id` | Copies content; returns new `message_id`. |
| `getUpdates` | `offset, limit, timeout, allowed_updates` | Long-poll. Confirm updates via `offset`. |
| `setWebhook` | `url, allowed_updates, secret_token, max_connections` | HTTPS-only. See webhooks.md. |
| `deleteWebhook` | `drop_pending_updates` | Must call before switching to polling. |
| `getWebhookInfo` | — | `pending_update_count`, `last_error_message`, `last_error_date`. |
| `editMessageText` | `chat_id/message_id` or `inline_message_id, text` | Only for text messages. |
| `editMessageCaption` | `chat_id, message_id, caption` | Caption only. |
| `editMessageMedia` | `chat_id, message_id, media` | Swaps media type. |
| `editMessageReplyMarkup` | `chat_id, message_id, reply_markup` | Clears inline keyboard when `reply_markup=null`. |
| `deleteMessage` | `chat_id, message_id` | Only within ~48 h of sending. |
| `answerCallbackQuery` | `callback_query_id, text, show_alert, url` | Must answer within ~10 s or the callback spinner hangs. |
| `setMyCommands` | `commands, scope, language_code` | ≤ 100 commands. |
| `getMyCommands` | `scope, language_code` | Returns the command list. |
| `setChatMenuButton` | `chat_id, menu_button` | `default`, `commands`, `web_app`. |
| `setMyDescription` | `description, language_code` | Bot "About" text (≤ 512 chars). |
| `setMyShortDescription` | `short_description, language_code` | ≤ 120 chars. |
| `setMyName` | `name, language_code` | Bot display name (≤ 64 chars). |
| `getChat` | `chat_id` | Full `Chat` object. |
| `getChatMember` | `chat_id, user_id` | `ChatMember` with `status`: creator/administrator/member/restricted/left/kicked. |
| `getChatAdministrators` | `chat_id` | All admins. |
| `getChatMemberCount` | `chat_id` | Member count. |
| `getFile` | `file_id` | Returns `file_path`; download from `https://api.telegram.org/file/bot<TOKEN>/<file_path>`. |
| `banChatMember` | `chat_id, user_id, until_date` | `until_date=0` for permanent. |
| `restrictChatMember` | `chat_id, user_id, permissions` | Sets granular `ChatPermissions`. |
| `unbanChatMember` | `chat_id, user_id, only_if_banned` | `only_if_banned=true` to no-op if not banned. |
| `leaveChat` | `chat_id` | Bot leaves. |

Note: `chat_id` for methods that target a message can be passed with just `message_id` for callback/sender-chat contexts, but always prefer explicit `chat_id`.

## Message object essentials

| Field | Type | Meaning |
|---|---|---|
| `message_id` | Integer | Unique per chat. |
| `from` | User | Sender (absent in channel posts). |
| `chat` | Chat | `{id, type, title?, username?, first_name?}`. `type` ∈ private/group/supergroup/channel. |
| `date` | Integer | Unix time. |
| `text` | String | For text messages. |
| `caption` | String | For media messages (≤ 1024). |
| `entities` | MessageEntity[] | `{type, offset, length, url?, user?, language?}`. |
| `photo` | PhotoSize[] | Largest last; use `photo[-1].file_id`. |
| `document` | Document | `{file_id, file_name, mime_type, file_size}`. |
| `voice` | Voice | Voice note. |
| `sticker` | Sticker | Sticker. |
| `reply_to_message` | Message | The quoted message. |
| `thread_id` | Integer | Topic/thread ID in forums. |
| `callback_query` | CallbackQuery | `{id, from, data, message, inline_message_id, chat_instance}`. |
| `inline_query` | InlineQuery | `{id, from, query, offset}` — for inline mode. |
| `chat_join_request` | ChatJoinRequest | Fires when a user requests to join (approve via `approveChatJoinRequest`). |

Common pitfalls in object handling: always check `message.text` vs `message.caption` vs `message.document` — a single `Message` will have exactly one content field populated; use `message.from` may be `None` for channel posts; `callback_query.data` is ≤ 64 bytes.

## Numeric limits & rate limits

| Limit | Value |
|---|---|
| Text length (`sendMessage`, `editMessageText`) | **4096 chars** |
| Caption length (`sendPhoto`, `sendDocument`, media group captions) | **1024 chars** |
| `callback_query.data` | **64 bytes** |
| Inline / reply keyboard buttons | No hard count documented in the current Bot API. Historic guidance: inline ≤ 100 buttons / ≤ 4 rows, reply ≤ 100 buttons / ≤ 5 rows. **Verify live before shipping** (see note below). |
| Media group items | **2–10** |
| Photo upload size | **10 MB** |
| Video / document / audio / voice upload size | **50 MB** |
| File send via URL | **20 MB** (URL-sent files above 20 MB fail; use upload) |
| Bot command count (`setMyCommands`) | **100** |
| Deep-link `start` payload | **64 bytes** |
| Message rate, global | **~30 msg/s** across all chats |
| Message rate, same group/supergroup/channel | **~20 msg/min** |
| Message rate, same private chat | **~1 msg/s** |
| `max_connections` (webhook) | **1–100** (default 40) |
| Webhook timeout | 0 (≈ 2 min max) |
| File download limit | **20 MB** by default |

The per-chat limits are the ones that cause `429` in real bots — never blast a group with many messages in a tight loop; batch or throttle instead.

> **Verify limits against the live docs.** Telegram changes limits over time (keyboard button counts, message length, file sizes). Before shipping anything that depends on a limit, confirm it:
>
> ```bash
> curl -s https://core.telegram.org/bots/api | grep -oE "at most [0-9]+ [a-z]+" | sort -u
> ```
>
> The live docs now also describe **rich messages** (a `RichText` payload allowing up to **32768** UTF-8 chars and **50** media attachments) — use them only if the target client supports them; the classic **4096**-char `text` limit still applies to ordinary `sendMessage` text.

## HTTP status / API errors

| Status | Meaning | Common `description` / cause |
|---|---|---|
| `400 Bad Request` | Malformed request | `can't parse entities`, `chat not found`, `message is not modified`, `Bad Request: text is too long`, `bad webhook`, `query is too long and cannot be used as the text` |
| `401 Unauthorized` | Bad token | Invalid/revoked token (check `getMe`). |
| `403 Forbidden` | Bot lacks rights | `bot was blocked by the user`, `bot is not a member of the chat`, `bot can't send message to this chat`, `Forbidden: chat is a channel` (use `sendMessage` to a channel chat_id). |
| `404 Not Found` | Wrong method/URL | Typo in method name. |
| `409 Conflict` | Another getUpdates/webhook active | `terminated by other getUpdates request` — polling and webhook both active. |
| `429 Too Many Requests` | Rate limited | Retry after `retry_after` seconds (in `parameters`). |
| `502 Bad Gateway` | Upstream error | Retry with backoff; usually transient. |

On `429`, read `error["parameters"]["retry_after"]` and sleep that many seconds before retrying. Never retry `400` — the request is malformed and will fail again.

## ID shapes

| Type | Shape | Example |
|---|---|---|
| User / private chat | Positive integer, ~ up to 1e9 | `123456789` |
| Group | Negative integer | `-987654321` |
| Supergroup / channel | `-100` + 10 digits | `-1001234567890` |

Rule of thumb: `chat_id < 0` means a group/channel. `user.id` and `chat.id` share the same namespace for private chats. Log `chat.type` not just `chat_id` when debugging.

## BotFather & token

- Get/create a bot via **@BotFather**: `/newbot`, pick a name and a username that **must end in `bot`** (e.g. `my_bot`).
- `/setcommands` — set the command menu (≤ 100 commands). `/setdescription` and `/setmycommands` for profile text.
- `/setdomain` — set a domain to get the **verified badge** (requires the domain to be reachable and to host the badge check file).
- `/token` — regenerate or view a token. The token is the only credential; treat it like a password.
- **Never hardcode the token.** Read it from an environment variable:

```bash
# .env (never commit) — export TELEGRAM_BOT_TOKEN=1234567890:AAF...
```

```python
# Read the token from env; fail loudly if missing, never log the value
import os
TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]   # KeyError = safe hard fail
```

## Pitfalls / gotchas

- **Token in the URL is the only auth.** Anyone who sees a log line with the token can control the bot. Redact logs; never log `r.url` or request bodies on Telegram calls.
- **`chat_id` is not optional.** Omitting it or passing a string username that has never messaged the bot yields `400 chat not found`.
- **`message is not modified`** (400): you edited a message to identical text. Catch it and ignore, or compare before editing.
- **`sendChatAction` does nothing visible if sent too often or without an actual upload** — call it before a long operation, then call the real send.
- **`deleteMessage` only works within ~48 h** and only in chats the bot can manage.
- **`answerCallbackQuery` must be called** or the client shows a spinner indefinitely; do it fast, with `show_alert=True` only for errors.
- **`forwardMessage` vs `copyMessage`:** forward keeps the original sender visible; copy anonymizes. Prefer `copyMessage` when re-posting user content.
- **Media group items must be homogeneous** (all photos or all documents); mixing types → `400`.
- **`sendPoll` `options` ≤ 100 items, each ≤ 100 chars**; exceeding either → `400`.

## Official references

- https://core.telegram.org/bots/api
- https://core.telegram.org/bots/api#available-methods
- https://core.telegram.org/bots/faq
- https://aiogram.dev
- https://docs.python-telegram-bot.org
