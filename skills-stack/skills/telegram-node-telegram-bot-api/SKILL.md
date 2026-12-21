---
name: telegram-node-telegram-bot-api
description: >-
  Build a Telegram bot with node-telegram-bot-api v2 (2.5.0) — the
  runtime-agnostic TypeScript client. Covers Bot/command/hears/on, the 1:1
  Api object, builders, streaming uploads, and webhook adapters. Use when the
  user asks for node-telegram-bot-api, or a Node telegram bot with a wire-faithful
  client, or "node-telegram-bot-api v2" is named.
---

# Telegram bot with node-telegram-bot-api

You are a Telegram bot specialist. This skill builds a bot with
**node-telegram-bot-api** — the "runtime-agnostic TypeScript client".
The npm `latest` is **2.5.0**, a from-scratch **v2 rewrite with no v1
compatibility**. Runs on Bun, modern Node.js, Deno, Cloudflare Workers and
Vercel Functions. Everything below is from the package's own README and source.

## Table of Contents

- [Quickstart](#quickstart)
- [Registering listeners](#registering-listeners)
- [The `Api` object (1:1 with the wire API)](#the-api-object-11-with-the-wire-api)
- [Context & replies](#context--replies)
- [Middleware & error handling](#middleware--error-handling)
- [Keyboards & formatting](#keyboards--formatting)
- [Uploads](#uploads)
- [Webhooks](#webhooks)
- [v1 → v2 migration](#v1--v2-migration)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Quickstart

```bash
npm install node-telegram-bot-api    # latest: 2.5.0
```

```typescript
import { Bot } from "node-telegram-bot-api";
import { run } from "node-telegram-bot-api/node";   // Ctrl-C -> bot.stop()

const bot = new Bot(process.env.BOT_TOKEN!);        // token from env only

bot.command("start", (ctx) => ctx.reply({ text: "Hi! Send me anything." }));
bot.hears(/echo (.+)/, (ctx) => ctx.reply({ text: ctx.match![1]! }));
bot.on("message", (ctx) => ctx.reply({ text: "got it" }));

await run(bot);    // managed runner; core-only alternative: bot.startPolling()
```

- v2 is **Promise/async-first** — no more callbacks.
- `run(bot)` from `node-telegram-bot-api/node` wires Ctrl-C to `bot.stop()` and
  is the recommended way to start a long-running bot.

## Registering listeners

```typescript
bot.command("start", (ctx) => ctx.reply({ text: "Hi!" }));
bot.hears(/echo (.+)/, (ctx) => ctx.reply({ text: ctx.match![1]! }));
bot.on("message", (ctx) => ctx.reply({ text: "a message" }));
bot.on("callback_query", async (ctx) => {
  await ctx.answerCallbackQuery({ text: `Tapped ${ctx.callbackQuery!.data}` });
});
```

- `command`, `hears`, and `on` are all middleware — **registration order wins**
  (the first matching filter handles the update).
- `ctx.match` holds the regex capture (or command payload). `ctx.callbackQuery`
  holds the tapped button's data.

## The `Api` object (1:1 with the wire API)

```typescript
import { Api } from "node-telegram-bot-api";
const api = new Api(process.env.BOT_TOKEN!);
const me = await api.getMe();
await api.sendMessage({ chat_id: 12345, text: "hello" });
```

- `Api` mirrors the Bot API **1:1**: one method per Bot API method, each taking
  a **single params object** — note `sendMessage({ chat_id, text })`, not
  positional args.
- The same client is available as `bot.api` and `ctx.api`.

## Context & replies

```typescript
bot.on("message", (ctx) =>
  ctx.reply({
    text: "Pick one:",
    reply_markup: new InlineKeyboardBuilder().text("👍", "up").text("👎", "down").build(),
  }),
);
```

- `ctx.reply({ text, reply_markup, ... })` sends to the same chat.
- Structured fields are plain typed objects; pass a literal or use a builder —
  either serializes correctly.

## Middleware & error handling

```typescript
bot.use(async (ctx, next) => {        // koa-style chain around every update
  const start = Date.now();
  try { await next(); }
  finally { console.log(`update took ${Date.now() - start}ms`); }
});
bot.catch((err, ctx) => console.error("handler failed", err));   // last-resort
```

- `bot.use(mw)` runs middleware around every update; `await next()` to continue.
- `bot.catch(handler)` is the last-resort error handler. Always set it.

## Keyboards & formatting

```typescript
import { Bot, InlineKeyboardBuilder, ReplyKeyboardBuilder, EntityBuilder } from "node-telegram-bot-api";

await bot.api.sendMessage({
  chat_id,
  text: "Choose:",
  reply_markup: new InlineKeyboardBuilder()
    .text("A", "a").url("Docs", "https://core.telegram.org/bots/api").row().text("B", "b").build(),
});
await bot.api.sendMessage({
  chat_id,
  text: "Yes or no?",
  reply_markup: new ReplyKeyboardBuilder().text("Yes").text("No").build({ resize_keyboard: true }),
});
const { text, entities } = new EntityBuilder().plain("Hello ").bold("world")
  .link("docs", "https://github.com/yagop/node-telegram-bot-api").build();
await bot.api.sendMessage({ chat_id, text, entities });
```

- Keep `callback_data` ≤ 64 bytes; `answerCallbackQuery` after a tap.

## Uploads

```typescript
import { Bot, InputFile, MediaGroupBuilder } from "node-telegram-bot-api";
import { fromPath } from "node-telegram-bot-api/node";

await bot.api.sendPhoto({ chat_id, photo: await fromPath("./cat.jpg") }); // disk (Node)
await bot.api.sendDocument({ chat_id, document: new InputFile(bytes, { filename: "report.pdf" }) });
await bot.api.sendMediaGroup({
  chat_id,
  media: [ { type: "photo", media: new InputFile(a, { filename: "a.jpg" }), caption: "A" },
           { type: "photo", media: "https://telegram.org/example/photo.jpg" } ],
});
```

- A bare string is a `file_id` or URL; wrap raw bytes in `InputFile` to upload.
- Uploads stream (flat memory). `InputFile(() => freshStream, { filename })`
  gives a replayable stream for retries; a one-shot `ReadableStream` is not
  retried.
- Builders exist for the other `attach://` methods (`MediaGroupBuilder`,
  `StickerSetBuilder`, `StaticProfilePhotoBuilder`, `PhotoStoryBuilder`, ...).

## Webhooks

```typescript
import { Bot, webhookCallback } from "node-telegram-bot-api";

// pure (Request) => Promise<Response> — one function for every serverless runtime:
// Cloudflare Workers, Bun.serve, Deno Deploy, Vercel Edge
export default { fetch: webhookCallback(bot, { secretToken: SECRET }) };

// Next.js App Router (app/api/bot/route.ts)
export const POST = nextAppWebhook(bot, { secretToken: process.env.SECRET });

// Express on an app you already own
registerExpressWebhook(bot, app, { path: "/telegram", secretToken: SECRET });
```

- The web-standard callback awaits your handler before `200` by default. For
  slow handlers pass `waitUntil` to return `200` early and finish in the
  background (avoids Telegram re-sending the update).
- `secretToken` must match the `secret_token` you passed to `setWebhook`; the
  request then carries header `X-Telegram-Bot-Api-Secret-Token` — verify it to
  reject spoofed updates.

## v1 → v2 migration

- npm `latest` is **2.5.0**; the classic callback-style library was **0.66.0 /
  0.67.0** and is **not compatible** with v2. Most tutorials and StackOverflow
  answers show the old API (`new TelegramBot(token)`, `bot.onText(/regex/)`,
  `bot.sendMessage(chatId, text, { reply_markup }, callback)`).
- If a codebase imports v1 style, either pin `node-telegram-bot-api@0.67.0` or
  port to the v2 `Bot`/`Api`/builder API — do not mix.

## Pitfalls / gotchas

- **Mixing v1 and v2** — the packages are incompatible; check `npm ls`.
- **Positional args on `bot.api.sendMessage(chatId, text, opts)`** — v2 takes a
  single params object `{ chat_id, text }`; positional will silently mis-bind.
- **Token in code** — from env only.
- **No `bot.catch`** — a thrown handler error stops the run.
- **`callback_data` > 64 bytes** — button fails silently.
- **Slow webhook handler** — Telegram re-sends the update; ack early.
- **`secretToken` mismatch** — webhook handler rejects valid updates; keep the
  `setWebhook` secret_token and the handler option in sync.

## Official references

- https://www.npmjs.com/package/node-telegram-bot-api
- https://github.com/yagop/node-telegram-bot-api
- https://core.telegram.org/bots/api