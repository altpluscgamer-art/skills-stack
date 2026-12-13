# python-telegram-bot 21.x patterns (async)

What this covers: building a production-shaped async bot with python-telegram-bot 21.x — app setup, handler precedence, filters, callback data, job queue, commands, persistence, conversations, and error handling. Assumes Python 3.9+ and PTB 21.x (asyncio-native).

## Table of Contents
1. Imports & minimal app
2. Handler registration order
3. Command & message handlers
4. Filters composition
5. Callback queries & callback_data
6. Context, args, and `context.bot`
7. Job queue
8. `set_my_commands` in `post_init`
9. Error handling
10. Persistence
11. ConversationHandler
12. Pitfalls
13. Official references

## Imports & minimal app

```python
# PTB 21: async-first. Never use the old `updater` pattern.
from telegram import Update, BotCommand
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler,
    ContextTypes, ConversationHandler, filters,
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hello!")

# Build, add handlers, then run. run_polling is the dev default.
app = ApplicationBuilder().token("BOT_TOKEN").build()
app.add_handler(CommandHandler("start", start))
app.run_polling()

# Production alternative: run_webhook with a public path.
# app.run_webhook(listen="0.0.0.0", port=8443, url_path="webhook",
#                 webhook_url="https://example.com/webhook")
```

## Handler registration order

```python
# PTB dispatches handlers in registration order WITHIN a handler type.
# Register the SPECIFIC handler before the GENERIC catch-all.
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_cmd))
# Generic TEXT catch-all goes LAST so it doesn't shadow the commands above.
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
# CallbackQueryHandler with a regex pattern must precede any bare one.
app.add_handler(CallbackQueryHandler(on_cb, pattern=r"^approve:"))
app.add_handler(CallbackQueryHandler(on_any_cb))
```

## Command & message handlers

```python
# CommandHandler: update.message.text == "/start args". Args split on spaces.
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # context.args is a list of tokens after the command, already split.
    name = context.args[0] if context.args else "stranger"
    await update.message.reply_text(f"Hi {name}")

# MessageHandler for free text, excluding anything that starts with '/'.
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(update.message.text)
```

## Filters composition

```python
# Filters compose with & (AND), | (OR), ~ (NOT).
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
app.add_handler(MessageHandler(filters.Regex(r"^\d{4}$"), on_code))   # regex on text
app.add_handler(MessageHandler(filters.Caption, on_caption))          # captioned media
app.add_handler(MessageHandler(filters.Photo | filters.Video, on_media))

# User / chat filters.
app.add_handler(MessageHandler(filters.User(123456789), on_admin_only))
app.add_handler(MessageHandler(filters.ChatType.PRIVATE, on_private))
app.add_handler(MessageHandler(filters.ChatType.GROUPS, on_group))
```

## Callback queries & callback_data

```python
# CallbackQueryHandler(pattern=...) treats pattern as a REGEX on callback_data.
async def on_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()               # REQUIRED — ack the callback
    await query.edit_message_text("You chose it.")

# Structured callback_data via the CallbackData factory (pickle-serialized,
# stays under 64 bytes). Define once, share across callbacks.
from telegram.ext import CallbackData
cb_data = CallbackData("order", "action", "item_id")   # prefix + keys

# Encode: cb_data.encode(action="pay", item_id=42)  → "order:pay:42"
# Decode: cb_data.decode(callback_data)             → {"action": "pay", "item_id": 42}
```

## Context, args, and `context.bot`

```python
# ContextTypes.DEFAULT_TYPE gives you (Update, Context) tuples typed.
# context.bot is the Bot instance; context.args is command args.
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    me = await context.bot.get_me()
    chat_id = update.effective_chat.id
    await context.bot.send_message(chat_id, f"Bot: {me.username}")
```

## Job queue

```python
# Requires the [job-queue] extra: pip install "python-telegram-bot[job-queue]".
# context.job_queue is only available with that extra installed.
async def alarm(context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(context.job.chat_id, text="Beep!")

async def schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Run once after 60s. Keep the Job handle to cancel later.
    job = context.job_queue.run_once(alarm, 60, chat_id=update.effective_chat.id)
    # Repeating every 300s with an initial 5s delay:
    # context.job_queue.run_repeating(alarm, 300, first=5, chat_id=...)
    # context.job_queue.run_daily(alarm, time=datetime.time(9, 0), chat_id=...)
```

## `set_my_commands` in `post_init`

```python
async def post_init(application):
    await application.bot.set_my_commands([
        BotCommand("start", "Start the bot"),
        BotCommand("help", "Show help"),
        BotCommand("stats", "Show stats"),
    ])

# Wire it up; post_init runs once before the app starts polling.
app = ApplicationBuilder().token("BOT_TOKEN").post_init(post_init).build()
```

## Error handling

```python
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    # context.error holds the exception; log it, don't re-raise.
    print(f"Update {update} caused error {context.error}")

app.add_error_handler(error_handler)
```

## Persistence

```python
from telegram.ext import PicklePersistence, ApplicationBuilder

# File-based persistence (simple, single-process).
persistence = PicklePersistence(filepath="bot.pkl")
app = ApplicationBuilder().token("TOKEN").persistence(persistence).build()

# PostgreSQL-backed persistence (multi-process safe):
#   pip install "python-telegram-bot[postgres]"
# from telegram.ext import AsyncPostgresStorage
# storage = AsyncPostgresStorage.from_connection_string("postgres://...")
# app = ApplicationBuilder().token("TOKEN").persistence(
#     PostgreSQLPersistence(storage=storage)).build()
```

## ConversationHandler

```python
from telegram.ext import ConversationHandler, CommandHandler, MessageHandler, filters

CHOOSING, TYPING = range(2)

async def start_convo(update, context):
    await update.message.reply_text("What do you want?")
    return CHOOSING

async def choice(update, context):
    await update.message.reply_text("Type a value:")
    return TYPING

async def save(update, context):
    await update.message.reply_text("Saved.")
    return ConversationHandler.END

# per_chat (default), per_user, per_message: each keyed separately.
conv = ConversationHandler(
    entry_points=[CommandHandler("ask", start_convo)],
    states={
        CHOOSING: [MessageHandler(filters.TEXT & ~filters.COMMAND, choice)],
        TYPING:   [MessageHandler(filters.TEXT & ~filters.COMMAND, save)],
    },
    fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
    allow_reentry=True,   # let the user start the conversation again
)
app.add_handler(conv)
```

## Pitfalls / gotchas

- **Handler order matters.** Within a handler type, PTB dispatches in registration order. Register `CommandHandler` and specific `CallbackQueryHandler(pattern=...)` BEFORE generic `MessageHandler`/`CallbackQueryHandler`, or the catch-all swallows them.
- **Forgetting `await`.** PTB 21 is asyncio-native; every `reply_text`/`send_message`/`answer` returns a coroutine. Missing `await` silently does nothing (no error, handler completes).
- **Blocking code in async handlers** (requests, sleep, DB) blocks the entire event loop. Use `asyncio.to_thread`, `loop.run_in_executor`, or an async driver.
- **`run_webhook` wrong path.** `url_path` must match the path you expose and your hosting must route exactly there; mismatches produce 404 with no visible error.
- **409 Conflict on start** means a previous polling process is still alive (duplicate long-poll). Kill the old process before re-running.
- **`context.job_queue` is None** if the `[job-queue]` extra isn't installed — import-time or runtime AttributeError.

## Official references

- Telegram Bot API: https://core.telegram.org/bots/api
- python-telegram-bot docs: https://docs.python-telegram-bot.org/
- PTB wiki (handlers, persistence, jobs): https://github.com/python-telegram-bot/python-telegram-bot/wiki
