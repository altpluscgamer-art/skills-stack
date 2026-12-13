# Reply & inline keyboards

What this covers: building and editing reply and inline keyboards against the real Telegram Bot API — `ReplyKeyboardMarkup` / `ReplyKeyboardRemove`, `InlineKeyboardMarkup` / `InlineKeyboardButton`, the **documented** field constraints (`callback_data` 1–64 bytes, `input_field_placeholder` 1–64 chars, `pay` first-in-first-row on invoice messages only, `web_app` private chats only), structured callback payloads, the edit flow, and keyboard building helpers. No invented limits.

## Table of Contents
1. Reply keyboard basics
2. Reply keyboard options
3. Removing a reply keyboard
4. Inline keyboard basics
5. Inline button types
6. Documented constraints (hard limits)
7. Structured callback_data
8. Editing keyboards & messages
9. Keyboard row builder helper
10. Pitfalls
11. Official references

## Reply keyboard basics

```python
# PTB: ReplyKeyboardMarkup is rows of KeyboardButton.
from telegram import ReplyKeyboardMarkup, KeyboardButton

# Each inner list is one row.
reply = ReplyKeyboardMarkup([
    [KeyboardButton("A"), KeyboardButton("B")],   # row 1
    [KeyboardButton("C")],                        # row 2
], resize_keyboard=True, one_time_keyboard=True)
await update.message.reply_text("Pick:", reply_markup=reply)
```

```ts
// Telegraf: Markup.keyboard([...]) is the same row-of-rows structure.
import { Markup } from 'telegraf';
await ctx.reply('Pick:', Markup.keyboard([
  ['A', 'B'],
  ['C'],
]).resize().oneTime());
```

## Reply keyboard options

- `resize_keyboard` (`True`) — let Telegram shrink the keyboard to fit.
- `one_time_keyboard` (`True`) — hide the keyboard after the first use.
- `is_persistent` (`True`) — keep the keyboard visible across chats even when a different keyboard is set.
- `selective` (`True`) — show only to the user/mention targets the message replies to.
- `input_field_placeholder` — placeholder for the input field, **1–64 characters** (documented bound). Ignored unless the keyboard is a reply keyboard; only applies while the keyboard is shown.

```python
# input_field_placeholder is a DOCUMENTED 1-64 char field.
reply = ReplyKeyboardMarkup(
    [[KeyboardButton("Search")]],
    resize_keyboard=True,
    input_field_placeholder="Type a query…",   # 1-64 chars
)
```

## Removing a reply keyboard

```python
# ReplyKeyboardRemove removes the reply keyboard.
from telegram import ReplyKeyboardRemove
await update.message.reply_text("Bye", reply_markup=ReplyKeyboardRemove())
```

```ts
// Telegraf: Markup.removeKeyboard().
await ctx.reply('Bye', Markup.removeKeyboard());
```

**Gotcha:** `ReplyKeyboardRemove` has **no effect in groups** unless `selective=True` or the bot is an admin (Telegram does not remove keyboards for everyone in a group without an explicit target).

## Inline keyboard basics

```python
# InlineKeyboardMarkup: rows of InlineKeyboardButton, each with text + ONE link type.
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

inline = InlineKeyboardMarkup([
    [InlineKeyboardButton("Confirm", callback_data="confirm"),
     InlineKeyboardButton("Cancel", callback_data="cancel")],
    [InlineKeyboardButton("Docs", url="https://core.telegram.org/bots/api")],
])
await update.message.reply_text("Choose:", reply_markup=inline)
```

```ts
import { Markup } from 'telegraf';
await ctx.reply('Choose:', Markup.inlineKeyboard([
  Markup.button.callback('Confirm', 'confirm'),
  Markup.button.callback('Cancel', 'cancel'),
  Markup.button.url('Docs', 'https://core.telegram.org/bots/api'),
]));
```

## Inline button types

An `InlineKeyboardButton` has `text` plus **exactly one** of:

- `callback_data` — sent to the bot as a `CallbackQuery`.
- `url` — opens a URL in the user's browser.
- `switch_inline_query` — switches the user to inline mode with the given query.
- `switch_inline_query_current_chat` — same, but into the current chat.
- `web_app` — opens a Web App (`{"url": ...}`); **private chats only** (documented).
- `login_url` — log-in button (`{"url": ..., "forward_text": ...}`).
- `pay` — `True`; a payment button. **Must be the first button of the first row** and **only usable on invoice messages** (documented).

## Documented constraints (hard limits)

The Bot API documents **no numeric button-count or row-count cap** for either keyboard — only the `Array of Array of ...` structure. The real, documented hard limits are:

| Field | Documented bound | Notes |
|---|---|---|
| `callback_data` | **1–64 bytes** | Exceeding 64 bytes → `400 Bad Request`. Bytes, not characters. |
| `input_field_placeholder` | **1–64 characters** | Reply keyboards only. |
| `pay` button | **first button of the first row** | And **only on invoice messages**. |
| `web_app` button | **private chats only** | `web_app` does not work in groups/channels. |

Keep `callback_data` short. There is **no documented max for the number of rows or buttons per row** — do not invent one; the practical limit is the message size (4096 characters) and usability.

## Structured callback_data

Because `callback_data` is capped at **64 bytes**, encode compactly:

- **Compact convention:** `action:id` e.g. `approve:42`, `reject:42`. Split on the first `:` in the handler.
- **Compact JSON:** `{"a":"pay","i":42}` — keep keys 1 char to stay under 64 bytes.
- **PTB `CallbackData` factory** — pickles structured data into the 64-byte field (see `python-telegram-bot.md`).
- **Heavy data:** store the payload server-side keyed by a short id, and pass only the id in `callback_data`.

```python
# PTB: CallbackData factory keeps structured payloads under 64 bytes.
from telegram.ext import CallbackData
cb = CallbackData("order", "action", "item_id")
data = cb.encode(action="pay", item_id=42)     # "order:pay:42"
# In the handler: cb.decode(callback_data) → {"action": "pay", "item_id": 42}
```

## Editing keyboards & messages

```python
# Edit the message and/or its inline keyboard from a callback.
async def on_cb(update, context):
    query = update.callback_query
    await query.answer()                       # ALWAYS ack first
    try:
        await query.edit_message_text("Updated", reply_markup=new_inline)
        # Or edit only the keyboard:
        # await query.edit_message_reply_markup(reply_markup=new_inline)
    except Exception:
        # Message may already be edited/deleted elsewhere — swallow it.
        pass
```

```ts
// Telegraf: answerCallbackQuery always, then try the edit.
bot.action('done', async (ctx) => {
  await ctx.answerCallbackQuery('Done');
  try {
    await ctx.editMessageText('Finished');
  } catch (e) {
    // stale callback — message already edited/deleted. Ignore.
  }
});
```

`answerCallbackQuery` accepts `show_alert` (bool), `url` (opens the URL instead of a toast), and `cache_time` (seconds the answer may be cached).

## Keyboard row builder helper

```python
# Chunk a flat list into rows of `n`. Reuse for both keyboard types.
def chunk(items, n=3):
    return [items[i:i + n] for i in range(0, len(items), n)]

# Build an inline keyboard of callback buttons in rows of 3.
buttons = [InlineKeyboardButton(label, callback_data=f"{label.lower()}:{i}")
           for i, label in enumerate(["A", "B", "C", "D", "E"])]
inline = InlineKeyboardMarkup(chunk(buttons, n=3))
```

## Pitfalls / gotchas

- **`callback_data` > 64 bytes → `400 Bad Request`.** Count bytes, not characters; a multi-byte UTF-8 label inflates fast. Encode compactly, keep an id.
- **Stale callback.** If the message was edited or deleted elsewhere, `editMessageText`/`edit_message_text` fails with "message is not modified" or "message to edit not found" — wrap in `try` and treat as benign.
- **Callback on a deleted message.** The callback still fires; `answerCallbackQuery` works but any edit throws. Always ack, then attempt the edit in a `try`.
- **Reply keyboard in groups needs admin or `selective=True`** to be removed/visible for everyone; otherwise removal silently does nothing for other members.
- **Reusing one keyboard object across edits** — always build a fresh `reply_markup` for each edit; Telegram compares against the current state and a reused/identical object yields "message is not modified".
- **Forgetting `ctx.answerCallbackQuery()` / `query.answer()`** — leaves the button in a loading state and can cause the update to time out.

## Official references

- Telegram Bot API — ReplyKeyboardMarkup: https://core.telegram.org/bots/api#replykeyboardmarkup
- Telegram Bot API — InlineKeyboardMarkup: https://core.telegram.org/bots/api#inlinekeyboardmarkup
- Telegram Bot API — InlineKeyboardButton: https://core.telegram.org/bots/api#inlinekeyboardbutton
- Telegram Bot API — CallbackQuery: https://core.telegram.org/bots/api#callbackquery
