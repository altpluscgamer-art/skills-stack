# Payments, Stars, deep-linking & inline mode

What this covers: Telegram Stars and classic payments (`sendInvoice`, `answerShippingQuery`, `answerPreCheckoutQuery`, `refundStarPayment`), deep-linking via `/start` payload, inline mode (`answerInlineQuery` and result types), Web App buttons, and Login buttons.

## Table of Contents

- [Telegram Stars payments](#telegram-stars-payments)
- [Classic payments](#classic-payments)
- [Deep-linking (`/start` payload)](#deep-linking-start-payload)
- [Inline mode](#inline-mode)
- [Web App buttons](#web-app-buttons)
- [Login buttons](#login-buttons)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Telegram Stars payments

Stars are Telegram's in-app currency. `sendInvoice` with `currency="XTR"` and `provider_token` **empty** for Stars; `prices` are expressed in **stars**. On success you get a `successful_payment` message and the bot must acknowledge via `answerPreCheckoutQuery`. Refund with `refundStarPayment` (pass the `transaction_id` from `successful_payment.telegram_payment_charge_id` / the message's `successful_payment` payload).

```python
# aiogram — Stars invoice, prices in stars, no provider token
from aiogram.types import LabeledPrice
await bot.send_invoice(
    chat_id=chat_id,
    title="Boost",
    description="100 bonus credits",
    payload="boost_100",
    currency="XTR",
    prices=[LabeledPrice(label="Boost", amount=5)],  # 5 stars
    provider_token="",  # REQUIRED empty for XTR
)
```

```python
# aiogram — acknowledge the pre-checkout, then handle success
from aiogram import Router, F
from aiogram.types import PreCheckoutQuery, Message

@router.pre_checkout_query()
async def on_pre_checkout(q: PreCheckoutQuery, bot):
    await bot.answer_pre_checkout_query(q.id, ok=True)

@router.message(F.successful_payment)
async def on_success(msg: Message, bot):
    tx = msg.successful_payment.telegram_payment_charge_id
    await bot.refund_star_payment(user_id=msg.from_user.id, transaction_id=tx)
```

## Classic payments

Real payments use a **provider token** (from a payments provider, e.g. Stripe) and a real currency code. Flow: `sendInvoice` → user picks shipping (if `need_shipping_address=True` → `answerShippingQuery`) → `pre_checkout_query` → `answerPreCheckoutQuery(ok)` → `successful_payment`. A `pay` button is only allowed as the **first button of the first row** and only on **invoice messages**.

```python
# aiogram — classic invoice with shipping
await bot.send_invoice(
    chat_id=chat_id, title="Pro", description="Monthly",
    payload="pro_month", currency="USD",
    prices=[LabeledPrice(label="Pro", amount=990)],
    provider_token=PROVIDER_TOKEN, need_shipping_address=True,
)

@router.shipping_query()
async def on_shipping(q: ShippingQuery):
    await bot.answer_shipping_query(q.id, ok=True)
```

## Deep-linking (`/start` payload)

A deep link `https://t.me/<bot>?start=payload` delivers `payload` only when the user presses **Start** (`/start`). The payload is **max 64 bytes** (URL-encoded). aiogram exposes it via `start_payload` (or `DeepLinkFilter`); PTB via `context.args[0]`.

```python
# aiogram — extract /start payload
from aiogram.filters import CommandStart, CommandObject
@router.message(CommandStart(deep_link=True))
async def on_start(msg: Message, command: CommandObject):
    payload = command.args  # e.g. "ref_123"
```

```python
# PTB — /start payload in context.args
async def start(update, context):
    payload = context.args[0] if context.args else None
```

Build a link with `t.me/<botusername>?start=payload`. The payload is **only delivered on `/start`** — never on ordinary messages. Use `start_payload` (aiogram) or `DeepLinkFilter` to gate it.

## Inline mode

Enable it in **BotFather** (`/setinline`, set a placeholder like "Search..."). Then handle the `inline_query` update and answer with `answerInlineQuery(results, cache_time, is_personal, switch_pm_text, switch_pm_parameter)`.

```python
# aiogram — respond to an inline query
from aiogram.types import InlineQuery, InlineQueryResultArticle, InlineKeyboardMarkup
from aiogram.types import InputTextMessageContent

@router.inline_query()
async def on_inline(q: InlineQuery, bot):
    results = [
        InlineQueryResultArticle(
            id="1", title="Send greeting",
            input_message_content=InputTextMessageContent(message_text="Hello!"),
            reply_markup=InlineKeyboardMarkup(...),
        ),
        InlineQueryResultPhoto(id="2", photo_url="https://...", thumb_url="https://...",
                               input_message_content=InputTextMessageContent("pic")),
    ]
    await bot.answer_inline_query(q.id, results=results, cache_time=30,
                                  is_personal=True, switch_pm_text="Use bot",
                                  switch_pm_parameter="menu")
```

Result types: `InlineQueryResultArticle`, `Photo`, `Video`, `Gif`, `Document` (plus others). The `chosen_inline_result` update fires when a user picks a result. Each result **must** carry a non-empty `id` and required fields (e.g. `input_message_content` for Article).

```python
# PTB — same flow
from telegram import InlineQueryResultArticle, InputTextMessageContent
await update.inline_query.answer(results, cache_time=30, is_personal=True)
```

## Web App buttons

A `web_app` button opens a mini-app. It is allowed **in private chats only**. The mini-app posts data back via a `web_app_data` **service message**.

```python
# aiogram — WebAppInfo button
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
kb = InlineKeyboardMarkup(inline_keyboard=[[
    InlineKeyboardButton(text="Open App", web_app=WebAppInfo(url="https://app.example.com"))
]])
# Handle the service message carrying WebApp data
@router.message(F.web_app_data)
async def on_web_app(msg: Message):
    data = msg.web_app_data.data  # JSON string from the mini-app
```

## Login buttons

`login_url` (a `LoginUrl` object) renders a "Login with Telegram" button; the user taps it, Telegram redirects to your URL with `id`, `first_name`, `auth_date`, `hash` etc. as query params — verify `hash` server-side.

```python
# aiogram — login button
from aiogram.types import InlineKeyboardButton, LoginUrl
kb = InlineKeyboardMarkup(inline_keyboard=[[
    InlineKeyboardButton(text="Login", login_url=LoginUrl(url="https://app.example.com/auth"))
]])
```

## Pitfalls / gotchas

- **Deep-link payload > 64 bytes** is silently ignored — truncate/encode or use a short opaque id.
- **Inline mode not enabled in BotFather** → inline queries never arrive; check `/setinline`.
- **`answerInlineQuery` with a result missing required fields** → error (e.g. Article without `input_message_content`).
- **Payments need a provider token** (or `XTR` with empty provider_token); sending an invoice with neither fails.
- **Refunds**: only `refundStarPayment` for Stars; classic refunds go through the provider, not the Bot API.
- **Invoice must include a `prices` array** (≥1 item); an empty one is rejected.
- **`pay` button placement** — must be first button of the first row, invoice messages only.
- **`web_app` button in group/channel** → rejected (private chats only).

## Official references

- [Telegram Bot API — sendInvoice / answerPreCheckoutQuery / answerShippingQuery / refundStarPayment](https://core.telegram.org/bots/api)
- [Telegram Bot API — deep-linking & inline mode](https://core.telegram.org/bots/api#inline-mode)
- [Telegram Bot API — Web Apps](https://core.telegram.org/bots/webapps)
- [aiogram docs — payments & inline](https://docs.aiogram.dev/)
