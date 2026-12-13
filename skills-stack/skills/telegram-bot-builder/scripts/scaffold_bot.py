#!/usr/bin/env python3
"""Scaffold a production-shaped Telegram bot project.

Usage:
    python scaffold_bot.py --name mybot --framework aiogram --mode polling --out ./mybot
    python scaffold_bot.py --name mybot --framework telegraf --mode webhook --webhook-url https://example.com/bot --out ./mybot

Frameworks: aiogram (3.x, Python), ptb (python-telegram-bot 21.x, Python), telegraf (4.x, Node/TS).
Modes: polling | webhook. Default framework aiogram, default mode polling.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# aiogram 3.x templates
# ---------------------------------------------------------------------------
AIOGRAM_BOT_POLLING = '''"""Bot entrypoint — aiogram 3.x, long polling."""
import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from handlers import router


async def main() -> None:
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    await bot.set_my_commands(
        [("start", "Start / help"), ("help", "Show help")]
    )
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("bot stopped")
'''

AIOGRAM_BOT_WEBHOOK = '''"""Bot entrypoint — aiogram 3.x, webhook (HTTPS required).

Run the app behind a TLS-terminating reverse proxy and point WEBHOOK_URL at
https://your-domain/WEBHOOK_PATH. Webhook and long polling must never both run.
"""
import asyncio
import logging

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_aiohttp_app

from config import BOT_TOKEN, WEBHOOK_SECRET, WEBHOOK_URL
from handlers import router

HOST = "0.0.0.0"
PORT = 8080
WEBHOOK_PATH = "/bot"


async def main() -> None:
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    await bot.set_webhook(
        url=f"{WEBHOOK_URL}{WEBHOOK_PATH}",
        secret_token=WEBHOOK_SECRET,
        drop_pending_updates=False,
    )
    app = web.Application()
    SimpleRequestHandler(
        dispatcher=dp, bot=bot, secret_token=WEBHOOK_SECRET
    ).register(app, path=WEBHOOK_PATH)
    setup_aiohttp_app(app, dp, bot)  # registers shutdown handlers
    logging.info("webhook bot listening on %s:%s%s", HOST, PORT, WEBHOOK_PATH)
    app.run_forever(host=HOST, port=PORT)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("bot stopped")
'''

AIOGRAM_HANDLERS = '''"""Handlers — one router, register specific before general."""
from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

router = Router(name="main")


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer("Hello! I am a Telegram bot.")


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer("Send me any text.")


@router.message(F.text)
async def echo(message: Message) -> None:
    await message.answer(message.text)
'''

AIOGRAM_STATES = '''"""FSM states for multi-step flows."""
from aiogram.fsm.state import State, StatesGroup


class OrderFlow(StatesGroup):
    name = State()
    address = State()
'''

AIOGRAM_CONFIG = '''"""Environment-driven settings. Token comes from env, never from code."""
import os

BOT_TOKEN = os.environ["BOT_TOKEN"]          # required
ADMIN_CHAT_ID = int(os.environ.get("ADMIN_CHAT_ID", "0")) or None
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "https://example.com/bot")
WEBHOOK_PATH = os.environ.get("WEBHOOK_PATH", "/bot")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")
'''

# ---------------------------------------------------------------------------
# python-telegram-bot 21.x templates
# ---------------------------------------------------------------------------
PTB_BOT_POLLING = '''"""Bot entrypoint — python-telegram-bot 21.x, polling."""
import logging

from telegram import BotCommand, Update
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from config import BOT_TOKEN


async def post_init(app) -> None:
    await app.bot.set_my_commands(
        [BotCommand("start", "Start / help"), BotCommand("help", "Show help")]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text("Hello! I am a Telegram bot.")


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(update.effective_message.text)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    app.run_polling()
'''

PTB_BOT_WEBHOOK = '''"""Bot entrypoint — python-telegram-bot 21.x, webhook (HTTPS required)."""
import logging

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from config import BOT_TOKEN, WEBHOOK_URL, WEBHOOK_PATH, WEBHOOK_PORT, WEBHOOK_SECRET


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text("Hello! I am a Telegram bot.")


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(update.effective_message.text)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    app.run_webhook(
        listen="0.0.0.0",
        port=WEBHOOK_PORT,
        url_path=WEBHOOK_PATH,
        webhook_url=WEBHOOK_URL,
        secret_token=WEBHOOK_SECRET,
    )
'''

PTB_CONFIG = '''"""Environment-driven settings. Token comes from env, never from code."""
import os

BOT_TOKEN = os.environ["BOT_TOKEN"]          # required
ADMIN_CHAT_ID = int(os.environ.get("ADMIN_CHAT_ID", "0")) or None
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "https://example.com/bot")
WEBHOOK_PATH = os.environ.get("WEBHOOK_PATH", "/bot")
WEBHOOK_PORT = int(os.environ.get("WEBHOOK_PORT", "8443"))
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")
'''

# ---------------------------------------------------------------------------
# Telegraf 4.x templates
# ---------------------------------------------------------------------------
TELEGRAF_BOT_POLLING = '''// Bot entrypoint — Telegraf 4.x, polling. Plain ESM JavaScript.
import { Telegraf } from "telegraf";
import { message } from "telegraf/filters";

const token = process.env.BOT_TOKEN ?? "";
if (!token) {
  console.error("BOT_TOKEN is not set");
  process.exit(1);
}
const bot = new Telegraf(token);

bot.start((ctx) => ctx.reply("Hello! I am a Telegram bot."));
bot.help((ctx) => ctx.reply("Send me any text."));
bot.on(message("text"), (ctx) => ctx.reply(ctx.message.text));

bot.launch();
console.log("bot started");
process.once("SIGINT", () => bot.stop("SIGINT"));
process.once("SIGTERM", () => bot.stop("SIGTERM"));
'''

TELEGRAF_BOT_WEBHOOK = '''// Bot entrypoint — Telegraf 4.x, webhook (HTTPS required). Plain ESM JavaScript.
import { Telegraf } from "telegraf";
import { message } from "telegraf/filters";

const token = process.env.BOT_TOKEN ?? "";
if (!token) {
  console.error("BOT_TOKEN is not set");
  process.exit(1);
}
const bot = new Telegraf(token);

bot.start((ctx) => ctx.reply("Hello! I am a Telegram bot."));
bot.on(message("text"), (ctx) => ctx.reply(ctx.message.text));

bot.launch({
  webhook: {
    domain: process.env.WEBHOOK_URL ?? "",
    path: process.env.WEBHOOK_PATH ?? "/bot",
    port: Number(process.env.WEBHOOK_PORT ?? 8443),
  },
});
console.log("webhook bot started");
process.once("SIGINT", () => bot.stop("SIGINT"));
process.once("SIGTERM", () => bot.stop("SIGTERM"));
'''

TELEGRAF_PACKAGE = '''{
  "name": "mybot",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "start": "node bot.js"
  },
  "dependencies": {
    "telegraf": "^4.16.0"
  }
}
'''

# ---------------------------------------------------------------------------
# Shared files
# ---------------------------------------------------------------------------
ENV_EXAMPLE = """BOT_TOKEN=123456:ABC-DEF_ghijklmnopqrstuvwxyz
ADMIN_CHAT_ID=
WEBHOOK_URL=https://example.com/bot
WEBHOOK_PATH=/bot
WEBHOOK_PORT=8443
WEBHOOK_SECRET=change-me
"""

GITIGNORE = """.env
__pycache__/
node_modules/
*.pyc
"""

DOCKERFILE = """FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "bot.py"]
"""

DOCKER_COMPOSE = """services:
  bot:
    build: .
    env_file: .env
    restart: unless-stopped
    # For webhook mode behind a reverse proxy, expose the port:
    # ports:
    #   - "8443:8443"
"""

REQUIREMENTS_AIOGRAM = "aiogram>=3.7\n"
REQUIREMENTS_PTB = "python-telegram-bot[job-queue]>=21.0\n"

README = """# {name}

Telegram bot. Token comes from the `BOT_TOKEN` environment variable.

## Run

```bash
cp .env.example .env   # fill BOT_TOKEN
pip install -r requirements.txt
python bot.py
```

Mode: {mode}. For webhook mode set `WEBHOOK_URL` (HTTPS) and `WEBHOOK_SECRET`.
"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold a Telegram bot project")
    ap.add_argument("--name", default="mybot", help="project name")
    ap.add_argument("--framework", choices=["aiogram", "ptb", "telegraf"], default="aiogram")
    ap.add_argument("--mode", choices=["polling", "webhook"], default="polling")
    ap.add_argument("--webhook-url", default="https://example.com/bot", help="public HTTPS URL for webhook mode")
    ap.add_argument("--out", default=None, help="output directory (default ./<name>)")
    args = ap.parse_args()

    out = Path(args.out) if args.out else Path(args.name)
    if out.exists() and any(out.iterdir()):
        print(f"error: {out} is not empty", file=sys.stderr)
        return 1

    if args.framework in ("aiogram", "ptb"):
        reqs = REQUIREMENTS_AIOGRAM if args.framework == "aiogram" else REQUIREMENTS_PTB
        if args.framework == "aiogram":
            write(out / "bot.py", AIOGRAM_BOT_POLLING if args.mode == "polling" else AIOGRAM_BOT_WEBHOOK)
            write(out / "handlers" / "__init__.py", "")
            write(out / "handlers" / "main.py", AIOGRAM_HANDLERS)
            write(out / "handlers" / "router.py", "from .main import router\n")
            write(out / "states.py", AIOGRAM_STATES)
            write(out / "config.py", AIOGRAM_CONFIG)
        else:
            write(out / "bot.py", PTB_BOT_POLLING if args.mode == "polling" else PTB_BOT_WEBHOOK)
            write(out / "config.py", PTB_CONFIG)
        write(out / "requirements.txt", reqs)
        write(out / "Dockerfile", DOCKERFILE)
        write(out / "docker-compose.yml", DOCKER_COMPOSE)
    else:  # telegraf
        write(out / "bot.js", TELEGRAF_BOT_POLLING if args.mode == "polling" else TELEGRAF_BOT_WEBHOOK)
        write(out / "package.json", TELEGRAF_PACKAGE)

    write(out / ".env.example", ENV_EXAMPLE)
    write(out / ".gitignore", GITIGNORE)
    write(out / "README.md", README.format(name=args.name, mode=args.mode))

    print(f"scaffolded {args.framework} bot ({args.mode}) -> {out.resolve()}")
    print("1. cp .env.example .env and set BOT_TOKEN")
    if args.framework in ("aiogram", "ptb"):
        print("2. pip install -r requirements.txt && python bot.py")
    else:
        print("2. npm install && npm start")
    return 0


if __name__ == "__main__":
    sys.exit(main())
