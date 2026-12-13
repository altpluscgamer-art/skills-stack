# aiogram 3.x patterns (asyncio)

What this covers: the canonical aiogram 3 project layout, a minimal working bot skeleton, how `DefaultBotProperties` differs from per-call params, handler registration order and router priority, the filter system (built-in and custom), handler signatures for messages vs callbacks, error handling, middleware, and the two run modes (long polling vs webhook). Written for an agent that already knows Python and Telegram basics.

## Table of Contents

- [Project layout](#project-layout)
- [Minimal skeleton](#minimal-skeleton)
- [DefaultBotProperties vs per-call params](#defaultbotproperties-vs-per-call-params)
- [Registration order & router priority](#registration-order--router-priority)
- [Filters](#filters)
- [Handler signatures](#handler-signatures)
- [Error handling](#error-handling)
- [Middleware](#middleware)
- [Run modes](#run-modes)
- [Logging](#logging)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Project layout

```
bot/
  config.py          # env-driven settings (BOT_TOKEN, REDIS_URL, ADMINS)
  bot.py             # creates Bot instance, wires DefaultBotProperties
  dispatcher.py      # creates Dispatcher, includes routers, registers errors
  handlers/
    __init__.py      # aggregates routers into a list
    start.py         # /start, /help
    orders.py        # order domain router
    admin.py         # admin-only router
  middlewares/
    throttling.py    # rate-limit middleware
  keyboards/
    reply.py         # ReplyKeyboardMarkup builders
    inline.py        # InlineKeyboardMarkup builders
  states.py          # StatesGroup definitions
  filters/
    is_admin.py      # custom IsBotAdmin filter
  main.py            # entry point: asyncio.run(...) -> dp.start_polling(bot)
```

One router per domain keeps handlers scoped and testable. A single flat `handlers.py` works for tiny bots but does not scale.

## Minimal skeleton

```python
# entry point: build bot + dispatcher, wire router, start polling
import asyncio, logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from bot.config import BOT_TOKEN
from bot.handlers import routers

async def main() -> None:
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    for router in routers:                     # include routers in priority order
        dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
```

```python
# handlers/start.py: the canonical /start handler
from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

router = Router(name="start")

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()                        # exit any stale flow on /start
    await message.answer(f"Hello, <b>{message.from_user.first_name}</b>!")
```

## DefaultBotProperties vs per-call params

- `DefaultBotProperties(parse_mode=ParseMode.HTML)` on the `Bot` sets a default applied to **every** `sendMessage`/`editMessageText`/`answerCallbackQuery` call that does not override it. Put common defaults (parse mode, `disable_web_page_preview`) here once.
- Per-call params override defaults and are **not** merged into the default: `await message.answer("plain", parse_mode=None)` disables parse mode for that one call.
- `DefaultBotProperties` is the only supported way to set `parse_mode` on the `Bot` in aiogram 3 (the old `parse_mode=` kwarg on `Bot(...)` is gone). Use `DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True)` for a sane baseline.
- `asyncio.DEFAULT` / `parse_mode=None` sends entities as raw text. HTML entities are stripped if they do not match the enabled parse mode — wrap user text in `html.escape()` before interpolation to avoid stripping/breakage.

## Registration order & router priority

- First matching handler wins. aiogram checks handlers in registration order, so register **specific** filters before **broad** ones.
- `CommandStart()` before `Command("start")` — `CommandStart` is a strict subset of the general command match and must be registered first.
- Exact `F.text == "/x"` before `F.text.startswith("/x")`; `F.text.startswith` is a broad prefix and swallows everything if registered first.
- Router inclusion order matters: `dp.include_router(r1)` then `dp.include_router(r2)` means `r1` handlers are checked first. Put the most specific router (e.g. `admin.py`) before generic ones.
- Put fallback/catch-all handlers (`@router.message()`) last in their router, and that router last in the include list.

## Filters

```python
# built-in filters: command, state, magic filter F for chat type
from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.filters.chat_member_updated import ChatMemberUpdatedFilter
```

```python
# handler gating with filter composition (& | ~)
from aiogram import F
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import Message

@router.message(Command("admin"), F.from_user.id.in_({123456789}))
async def admin_only(message: Message) -> None: ...

@router.message(F.chat.type == ChatType.SUPERGROUP)
async def supergroup_only(message: Message) -> None: ...

@router.message(F.text.startswith("/admin") & ~F.from_user.is_bot)
async def admin_prefix_not_bot(message: Message) -> None: ...
```

- `Command("start")` matches `/start` and `/start@mybot`; `CommandObject` gives parsed args: `CommandObject` in the handler signature, `command_object.args` is the raw string after the command.
- `F.data == "confirm"` filters `CallbackQuery` by payload; `F.text.startswith` filters `Message` by text.
- `F.chat.type == ChatType.PRIVATE` filters by chat type (magic filter); combine for multi-type with `F.chat.type.in_([ChatType.GROUP, ChatType.SUPERGROUP])`. There is no dedicated `ChatTypeFilter` class in aiogram 3 — the magic filter is the canonical form.
- `StateFilter(OrderFlow.name)` restricts to a specific state; `StateFilter(None)` matches no-state.
- Custom filter: subclass `BaseFilter` and implement `async def __call__(self, event: Update) -> bool` (or `Message`/`CallbackQuery` for narrower typing). Return `True` to pass, `False` to block. Used as `@router.message(IsBotAdmin())`.

```python
# filters/is_admin.py: custom admin check filter
from aiogram.filters import BaseFilter
from aiogram.types import Message

class IsBotAdmin(BaseFilter):
    def __init__(self, admins: set[int]) -> None:
        self.admins = admins
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in self.admins if message.from_user else False
```

## Handler signatures

```python
# message handler: take Message + any injected dep, return None
async def cmd(message: Message, state: FSMContext) -> None: ...
```

- Message handlers: `async def handler(message: Message, ...) -> None`. The first positional is the event; everything else (FSMContext, CommandObject, bot, etc.) is injected by type/keyword.
- Callback handlers: `async def handler(callback_query: CallbackQuery, ...) -> None`. **Always** `await callback_query.answer()` (optionally with `text=`/`show_alert=True`) before/after doing work, or Telegram shows a spinner and the client may error. Call `answer()` once per callback; guard with try/except if the callback may already be answered.
- Inline queries: `async def handler(inline_query: InlineQuery, ...) -> None` must `await inline_query.answer(results=..., cache_time=...)`.
- `bot: Bot`, `dp: Dispatcher` are injectable params by type. Never construct a second `Bot` inside a handler.

## Error handling

```python
# dispatcher.py: global errors handler registered on dp.errors
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter

async def errors_handler(event: Update, exception: Exception) -> bool:
    if isinstance(exception, TelegramForbiddenError):
        return True                          # bot blocked/kicked: swallow, don't retry
    if isinstance(exception, TelegramRetryAfter):
        # 429 rate limit; exception.retry_after is seconds to wait
        await asyncio.sleep(exception.retry_after)
        return True
    logging.exception("Unhandled error", exc_info=exception)
    return True                              # True = handled, don't re-raise

dp.errors.register(errors_handler)
```

- `dp.errors.register(handler)` catches unhandled exceptions from handlers. Return `True` to swallow (aiogram 3: returning `True` marks it handled; `False`/`None` re-raises).
- Per-handler `try/except` is for known recoverable failures (e.g. `TelegramBadRequest` on a message already edited, `TelegramForbiddenError` when a user blocks the bot).
- `TelegramRetryAfter` (HTTP 429) carries `.retry_after`; sleep then retry, or back off with middleware.
- Use `logging.exception` to capture the traceback; never `except Exception: pass` silently.

## Middleware

```python
# middlewares/throttling.py: BaseMiddleware, outer (before) + inner (after)
from typing import Awaitable, Callable, Any
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

class ThrottlingMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        # outer: run before handler (rate limit / access control)
        result = await handler(event, data)
        # inner: run after handler (cleanup / logging)
        return result

dp.update.outer_middleware(ThrottlingMiddleware())
dp.message.middleware(ThrottlingMiddleware())   # or message.inner_middleware(...)
```

- `BaseMiddleware.__call__(self, handler, event, data)` — `data` is the same mutable dict passed to handlers; inject extra values with `data["key"] = value`.
- Outer middleware wraps the whole dispatch (runs before filters), inner middleware runs after filters but before the handler. Register on `dp.update.outer_middleware`, `dp.message.middleware`, or per-router.
- Middleware order = registration order; outer middlewares run in order, inner in reverse.

## Run modes

```python
# long polling (dev / low traffic): dp.start_polling
await dp.start_polling(bot, allowed_updates=["message", "callback_query", "chat_member", "my_chat_member"])
```

```python
# webhook (production): set + register update handler
from aiogram.types import Update
async def handle_webhook(request: Request) -> Response:
    update = Update.model_validate(await request.json())
    await dp.feed_update(bot, update)
    return Response(status_code=200)
```

- `dp.start_polling(bot)` is the long-polling entry. `dp.run_polling(bot)` is the sync wrapper used when there is no `asyncio.run`.
- `allowed_updates` limits which update types Telegram sends; omit to receive all (including `chat_member`, `my_chat_member`, `chat_join_request`).
- Webhook: register `dp`'s update feed via `dp.feed_update(bot, update)` inside your web framework route; return `200` fast (Telegram retries on non-2xx). Set the webhook with `await bot.set_webhook(url, secret_token=...)`.

## Logging

```python
# main.py: basic logging before the event loop starts
import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logging.getLogger("aiogram").setLevel(logging.WARNING)   # quiet aiogram internals
```

- Configure `logging.basicConfig` once at entry, before `asyncio.run`. Use a module-level `logger = logging.getLogger(__name__)` per file.
- Log handler/user context in a middleware, not in every handler — `data["event_from_user"]` is available.

## Pitfalls / gotchas

- **Broad filter registered first swallows everything.** `@router.message(F.text)` before `@router.message(CommandStart())` means `/start` never reaches the command handler. Always order specific → broad.
- **Forgot `callback_query.answer()`.** Telegram clients hang on a spinner and may error; the update is not ACKed. Call `await callback_query.answer()` exactly once.
- **`DefaultBotProperties` not used, `parse_mode` passed to `Bot(...)`.** aiogram 3 removed the `parse_mode` kwarg on `Bot`; it raises or silently ignores. Use `DefaultBotProperties(parse_mode=...)`.
- **HTML parse mode strips raw user input.** Interpolating `message.text` into `answer(f"{user_text}")` with HTML on strips `<`, `&`. `html.escape()` user-controlled values first.
- **`dp.run_polling` vs `dp.start_polling` confusion.** `run_polling` is blocking/sync (no `await`); `start_polling` is a coroutine you `await`. Pick one and stay consistent.
- **Two handlers match the same update.** aiogram dispatches to the first match only; later ones are dead code. Use `@router.message(...)` once per unique filter combo.
- **Middleware registered on `dp.message` won't run for callback/other update types.** Register on `dp.update.outer_middleware` for cross-cutting logic.
- **Returning `False`/`None` from `dp.errors` re-raises and logs the error again.** Return `True` to fully swallow after handling.

## Official references

- aiogram.dev
- docs.aiogram.dev
- core.telegram.org/bots/api
