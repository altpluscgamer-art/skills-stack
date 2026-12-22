---
name: telegram-grammy
description: >-
  Build a Telegram bot in grammY (grammy 1.48.0) — the TypeScript/JavaScript
  framework. Covers bot.on/command/hears, context, bot.api, middleware,
  sessions, keyboards, webhookCallback adapters, flooding, and error handling.
  Use when the user asks for a grammy bot, a Node/TypeScript telegram bot
  without Telegraf, or "grammy" is named.
---

# Telegram bot in grammY

You are a Telegram bot specialist. This skill builds a bot with **grammY**
(`grammy` 1.48.0 on npm) — the TypeScript/JavaScript framework for Telegram.
grammY runs on Node.js and Deno, has a first-class TypeScript API, and is
"always up to date" with the Bot API. Everything below is from grammy.dev and
the package source.

## Table of Contents

- [Quickstart](#quickstart)
- [Registering listeners](#registering-listeners)
- [Context & replies](#context--replies)
- [Calling the API directly](#calling-the-api-directly)
- [Middleware & error handling](#middleware--error-handling)
- [Sessions (per-chat state)](#sessions-per-chat-state)
- [Keyboards & formatting](#keyboards--formatting)
- [Inline menus — pagination & select (reference)](references/grammy-inline-menu.md)
- [Long polling vs webhooks](#long-polling-vs-webhooks)
- [Flood control](#flood-control)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Quickstart

```bash
npm install grammy        # latest: 1.48.0
```

```javascript
const { Bot } = require("grammy");
const bot = new Bot(process.env.BOT_TOKEN);   // token from env, never hardcoded
bot.on("message:text", (ctx) => ctx.reply("Echo: " + ctx.message.text));
bot.start();                                  // long polling, sequential
```

- `new Bot(token)` — token only from the environment.
- `bot.start()` runs **long polling** by default; it processes updates
  sequentially, which makes debugging predictable. (grammY `runner` adds
  concurrency when you need throughput.)
- TypeScript: `import { Bot } from "grammy"`.

## Registering listeners

```typescript
bot.on("message", async (ctx) => { /* any message */ });
bot.on("message:text", async (ctx) => { ctx.message.text });  // filtered
bot.command("start", async (ctx) => { /* /start */ });
bot.hears(/echo (.+)/, async (ctx) => { ctx.match![1] });     // text regex
bot.callbackQuery("admin_ban", async (ctx) => { /* inline button data */ });
```

- `bot.on(filter, ...)` uses a **filter query** (`"message"`, `"message:text"`,
  `"callback_query:data"`, ...). `bot.command` and `bot.hears` are sugar.
- `bot.command("start", ...)` also handles commands carrying a payload; the
  payload arrives in `ctx.match` when the command has an argument.
- Registration **order matters**: the first listener whose filter matches wins.

## Context & replies

```typescript
bot.command("start", async (ctx) => {
  await ctx.reply("Hi! I can only read messages that explicitly reply to me", {
    reply_markup: { force_reply: true },        // force the user to reply
    reply_parameters: { message_id: ctx.msg.message_id },  // actually reply
  });
});
bot.command("think", async (ctx) => {
  const msg = await ctx.reply("Thinking...");
  await ctx.api.editMessageText(ctx.chatId, msg.message_id, "Done");
});
```

- `ctx.reply(text, options)` is an alias for `ctx.api.sendMessage` in the same
  chat — it does **not** auto-reply unless you pass `reply_parameters`.
- `ctx.chatId`, `ctx.msg`, `ctx.chat`, `ctx.from`, `ctx.match` are on context.

## Calling the API directly

```typescript
await bot.api.sendMessage(12345, "Hi!", { /* options */ });
const message = await bot.api.sendMessage(12345, "Hi!");
console.log(message.message_id);
const me = await bot.api.getMe();
```

- Every Bot API method is on `bot.api` (and `ctx.api`), one per method, with an
  optional `Other` options object that matches the Bot API exactly.
- Formatting: `parse_mode: "HTML"` or `"MarkdownV2"` (MarkdownV2 needs escaping
  of `_ * [ ] ( ) ~ \` # + - = | { } . !`).

## Middleware & error handling

```typescript
bot.use(async (ctx, next) => {   // koa-style middleware chain
  const start = Date.now();
  try { await next(); }
  finally { console.log(`update took ${Date.now() - start}ms`); }
});
bot.catch((err) => console.error("handler failed", err));  // last-resort
```

- `bot.use(mw)` registers middleware; every update flows through the chain.
- `bot.catch(handler)` is the **last-resort** error handler for anything thrown
  by a listener — without it a thrown error crashes the process. Always set it.

## Sessions (per-chat state)

```typescript
import { Bot, session, SessionFlavor } from "grammy";
interface SessionData { step?: string; count?: number; }
type MyContext = Context & SessionFlavor<SessionData>;
const bot = new Bot<MyContext>(process.env.BOT_TOKEN!);
bot.use(session({ initial: () => ({ count: 0 }) }));
bot.command("next", async (ctx) => {
  ctx.session.step = "waiting_name";
  await ctx.reply("What's your name?");
});
```

- `session` middleware is exported from **grammy core** — there is no
  `@grammyjs/session` package. `SessionFlavor` extends the context type.
- The default session storage is in-memory (lost on restart). For durable state
  pair with `@grammyjs/conversations`, or persist externally (see the sibling
  skill `telegram-bot-storage`).

## Keyboards & formatting

```typescript
await ctx.reply("Pick one", {
  reply_markup: { inline_keyboard: [[{ text: "👍", callback_data: "up" }]] },
});
```

- Inline keyboards: `reply_markup: { inline_keyboard: [[ ... ]] }`. Keep
  `callback_data` ≤ 64 bytes and always `answerCallbackQuery` on tap.
- Reply keyboards: `{ reply_keyboard: [[{ text: "Yes" }]], resize_keyboard: true }`.
- Rich text: pass `entities` (computed via `parse_mode` or the `parse-mode`
  plugin) instead of hand-escaping.

### Inline menus — pagination, select, submenus

For tree-shaped inline menus with **pagination rows** (`◀ ▶`), **select/toggle**
rows, and nested submenus, use the `grammy-inline-menu` plugin (v9.3.0) — it
replaces hand-rolled pagination keyboards. See
[`references/grammy-inline-menu.md`](references/grammy-inline-menu.md) for the
API (`MenuTemplate`/`MenuMiddleware`, `pagination`, `select`, `submenu`) and
its pitfalls.

## Long polling vs webhooks

- **Long polling** (`bot.start()`) is the default and the simplest: no public
  URL, no SSL, works on any server that stays up. Choose it unless you must
  scale to zero or run on a serverless platform.
- **Webhooks** require a public HTTPS endpoint and a framework adapter:

```typescript
import express from "express";
import { webhookCallback } from "grammy";
const app = express();
app.use(express.json());
app.use(webhookCallback(bot, "express"));
// do NOT call bot.start() when using webhooks
await bot.api.setWebhook("https://example.com/webhook");
```

- Adapters (second arg to `webhookCallback`): `aws-lambda`, `aws-lambda-async`,
  `azure`, `bun`, `cloudflare`, `cloudflare-mod`, `express`, `fastify`, `hono`,
  `http`/`https` (Node and Vercel Serverless), `koa`, `next-js`, `nhttp`, `oak`,
  `serve-http`, `std/http` (Deno, Vercel Edge Runtime), `sveltekit`, `worktop`.
- A webhook response can carry **at most one** API call (`canUseWebhookReply`),
  which saves a request but hides errors — accept it only for `sendChatAction`.
- If you do not answer a webhook request fast enough, Telegram **re-sends** the
  update (duplicate processing risk). Return `200` promptly, work in the
  background.

## Flood control

grammY ships a flood-control plugin (`@grammyjs/transformer-throttler`, 1.2.1)
and a retry plugin (`@grammyjs/auto-retry`, 2.0.2):

```typescript
import { autoRetry } from "@grammyjs/auto-retry";
bot.api.config.use(autoRetry());
```

- Telegram's real limits are ~30 msg/s globally, ~1 msg/s per chat, ~20 msg/min
  per group. `auto-retry` honors `retry_after` on 429; `transformer-throttler`
  caps your send rate before Telegram rejects it.

## Pitfalls / gotchas

- **Token in the code** — always from `process.env.BOT_TOKEN`.
- **No `bot.catch`** — one thrown error kills the process.
- **MarkdownV2 without escaping** — `parse_mode` parse errors; use `HTML` or
  `entities` instead.
- **`bot.start()` with webhooks** — updates arrive twice; pick one.
- **Slow webhook handling** — Telegram re-sends the update; ack fast.
- **`callback_data` > 64 bytes** — the button silently fails; store data
  server-side and pass an id.
- **Forgetting `answerCallbackQuery`** — the user's client keeps a spinner.

## Official references

- https://grammy.dev
- https://grammy.dev/guide/basics
- https://grammy.dev/guide/deployment-types
- https://core.telegram.org/bots/api