# FSM state & persistence

What this covers: why multi-step flows need an FSM or conversation object, aiogram 3 FSM (`StatesGroup`, `FSMContext` methods, `StateFilter`, cancel/exit, timeouts), `RedisStorage` vs `MemoryStorage`, when to persist state in a real DB instead, and the PTB 21.x `ConversationHandler` equivalent. Written for an agent that already knows Python and Telegram basics.

## Table of Contents

- [Why you need FSM](#why-you-need-fsm)
- [StatesGroup](#statesgroup)
- [FSMContext API](#fsmcontext-api)
- [StateFilter & registration order](#statefilter--registration-order)
- [Cancel / exit pattern](#cancel--exit-pattern)
- [Timeouts](#timeouts)
- [RedisStorage vs MemoryStorage](#redisstorage-vs-memorystorage)
- [When to use a real DB instead](#when-to-use-a-real-db-instead)
- [PTB ConversationHandler](#ptb-conversationhandler)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Why you need FSM

A single command handler can only do one thing. Multi-step flows (collect name → address → confirm) need a **state machine** so the bot knows which step it is on for each user. Without it you either lose the collected fields between turns or you must encode the step in `callback_data`, which is fragile. FSM stores one key = `(chat_id, user_id, state)` pair mapping to `{state, data}`; the same `message` handler reads it via `FSMContext`.

## StatesGroup

```python
# states.py: declare states as a StatesGroup subclass
from aiogram.fsm.state import State, StatesGroup

class OrderFlow(StatesGroup):
    name = State()      # waiting for user's name
    address = State()   # waiting for shipping address
    confirm = State()   # waiting for final confirm

# states.py: multiple independent flows in one file
class FeedbackFlow(StatesGroup):
    rate = State()
    comment = State()
```

- Each `State()` is a distinct node. `StatesGroup` subclasses are the unit of flow.
- A user has exactly one active state at a time (per storage key). Entering `OrderFlow.address` does not clear `FeedbackFlow` if the storage key differs.
- `state = None` (no `State()`) means "not in a flow." `state.get_state()` returns the current `(state, data)` or `None`.

## FSMContext API

```python
# handlers/orders.py: full multi-step flow using FSMContext
from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from bot.states import OrderFlow

router = Router(name="orders")

@router.message(Command("order"))
async def order_start(message: Message, state: FSMContext) -> None:
    await state.set_state(OrderFlow.name)           # enter first state
    await state.update_data(order_id="abc")        # seed persistent data
    await message.answer("What is your name?")

@router.message(StateFilter(OrderFlow.name))
async def collect_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text)     # merge into stored data
    await state.set_state(OrderFlow.address)       # advance to next state
    await message.answer("Enter your address.")

@router.message(StateFilter(OrderFlow.address))
async def collect_address(message: Message, state: FSMContext) -> None:
    data = await state.get_data()                  # {order_id, name, address}
    await state.set_state(OrderFlow.confirm)
    await message.answer(f"Confirm order for {data['name']}?")
```

- `await state.set_state(Flow.something)` — enter/advance a state.
- `await state.update_data(**kwargs)` — merge key/values into the stored dict.
- `await state.get_data()` — return the stored dict (empty `{}` if none).
- `await state.clear()` — wipe state **and** data.
- `await state.get_state()` — return `{"state": str, "data": dict}` or `None`.
- `await state.set_data(...)` — replace the whole data dict (rare; prefer `update_data`).
- `FSMContext` is injectable by type in any handler — no manual instantiation.

## StateFilter & registration order

```python
# dispatcher.py: order matters — state-filtered handlers BEFORE catch-all
from aiogram import F, Router
from aiogram.filters import Command, StateFilter, ExactStateFilter

@router.message(StateFilter(Flow.step_one))     # 1. explicit state first
@router.message(Command("cancel"))              # 2. cancel anywhere
@router.message(StateFilter(None))              # 3. only when NOT in a flow
@router.message(Command("start"))               # 4. broad command
@router.message()                               # 5. catch-all LAST
```

- `StateFilter(...)` matches when the user is in one of the given states. `StateFilter(None)` matches "no state."
- `ExactStateFilter(state)` matches exactly one state. `StateFilter(OrderFlow.name)` matches only that.
- **Register all `StateFilter` handlers before broad ones.** If a catch-all `@router.message()` is registered first, state-filtered handlers are unreachable.
- `Command("cancel")` registered broadly can interrupt any flow; put it above state-specific handlers if you want it to always work.

## Cancel / exit pattern

```python
# handlers/cancel.py: universal cancel that works from any flow
from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

router = Router(name="cancel")

@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()                           # wipe state + data
    await message.answer("Cancelled. Use /start to begin again.")
```

- Always `await state.clear()` when a flow ends successfully too, so the user isn't stuck in `OrderFlow.confirm` forever.
- Add a "Cancel" inline button in every keyboard that calls `state.clear()` in its callback handler.
- Reset state on `/start`: `await state.clear()` at the top of `cmd_start`.

## Timeouts

- **aiogram 3 has no native per-state timeout.** `state.set_data(timeout=...)` does nothing — there is no built-in scheduler.
- Emulate with a middleware or a job queue: record `started_at` in `state.update_data`, check `time.time() - started_at > 300` in a scheduled sweep task (e.g. `APScheduler` or `asyncio.create_task` loop), and `state.clear()` stale keys.
- Alternatively use a separate `RedisStorage` TTL: `RedisStorage.from_url(..., ttl=...)` is not supported — implement expiry in storage subclass or middleware.

## RedisStorage vs MemoryStorage

```python
# dispatcher.py: RedisStorage for production (survives restart)
from aiogram.fsm.storage.redis import RedisStorage
import redis.asyncio as aioredis
storage = RedisStorage.from_url("redis://localhost:6379/0")
```

| Storage | Use when | Survives restart | Multi-instance safe |
|---|---|---|---|
| `MemoryStorage` | dev, single process, no persistence needed | **No** | **No** |
| `RedisStorage` | production, multiple replicas, webhook mode | Yes | Yes |

- `RedisStorage` uses the Redis key prefix to namespace state keys (default prefix `aiogram3:`); configure with `RedisStorage.from_url(url, ttl=..., key_serializer="json")` or `RedisStorage(redis=...)`.
- `MemoryStorage` loses **all** state on restart — users mid-flow are stranded in their state with no recovery.
- Both store `data` as JSON; `data` must be JSON-serializable (no `datetime`, `Decimal`, `set`).

## When to use a real DB instead

- FSM data is **session-scoped and short-lived**. If the flow produces a durable record (an order, a user profile), write it to Postgres/SQL at the last step and `state.clear()`.
- Querying past flows, reporting, or joining with other data requires a real DB. Do not treat FSM data as your source of truth for business records.
- Use FSM to orchestrate; use a database for persistence and querying.

## PTB ConversationHandler

```python
# ptb_conversation.py: PTB 21.x ConversationHandler equivalent
from telegram.ext import Application, CommandHandler, MessageHandler, ConversationHandler, filters

ORDER, ADDRESS, CONFIRM = range(3)   # state constants

def per_user_key(update, context) -> tuple:
    return (update.effective_chat.id, update.effective_user.id)

convo = ConversationHandler(
    entry_points=[CommandHandler("order", order_start)],
    states={
        ORDER: [MessageHandler(filters.TEXT, collect_name)],
        ADDRESS: [MessageHandler(filters.TEXT, collect_address)],
        CONFIRM: [MessageHandler(filters.Regex("^yes$"), do_confirm)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
    per_user=True,                 # also per_chat=True, per_message=True
    allow_reentry=True,            # re-enterable without clearing
    conversation_timeout=300,      # optional per-key seconds
)
app.add_handler(convo)
```

- `per_user=True` (default), `per_chat=True`, `per_message=True` — each key dimension is ANDed. Default is `per_chat`+`per_user`.
- Return `ConversationHandler.END` from a handler to exit the conversation.
- `fallbacks=[CommandHandler("cancel", cancel)]` is the PTB cancel.
- `allow_reentry=True` lets a handler restart a state without losing stored data.

## Pitfalls / gotchas

- **State set but never cleared.** User hits `/start` but the old state persists; they're stuck sending text that no handler matches. Always `state.clear()` on flow exit and at `/start`.
- **`MemoryStorage` loses state on restart.** Every deploy/restart wipes all in-flight flows. Use `RedisStorage` in production.
- **`StateFilter` after a catch-all → never reached.** A `@router.message()` registered before a `StateFilter` handler makes the state handler dead code. Order: StateFilter → specific commands → catch-all.
- **One flow per user at a time.** Two users cannot be in the same flow state simultaneously if they share a key. Per-user state = per-user sessions; concurrent flows for one user require multiple `StatesGroup` or a single user's flows serialized.
- **Huge `callback_data` for state.** `callback_data` is max 64 bytes. Never encode the whole order in it — store it in `state.update_data` and put only an opaque ID (`"ok"`, `"cancel"`) in the payload.
- **Confusing `per_chat` with `per_user`.** With `per_chat=True`, all users in a group share one flow state. Use `per_user=True` (default) for per-person flows; only use `per_chat` for a single shared bot flow (e.g. group moderation).
- **`data` contains non-JSON types.** Storing a `datetime` or `Decimal` in `state.update_data` fails to serialize. Convert to ISO string / float before storing.
- **PTB `ConversationHandler` + aiogram FSM mixed.** Do not run both in one bot; they have separate state models and conflict.

## Official references

- docs.aiogram.dev
- docs.python-telegram-bot.org
- core.telegram.org/bots/api
