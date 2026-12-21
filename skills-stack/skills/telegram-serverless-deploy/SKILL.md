---
name: telegram-serverless-deploy
description: >-
  Deploy a Telegram bot to serverless / edge platforms (Vercel, Cloudflare
  Workers, AWS Lambda, Deno, Firebase) via webhooks, or run it as a long-lived
  process with PM2 on a VPS. Covers the secret-token header, webhook
  adapters, early-200, and polling vs webhook trade-offs. Use when the user asks
  to deploy a telegram bot to Vercel/Lambda/Workers, set up a webhook on the
  edge, or manage a bot with PM2.
---

# Telegram bot serverless & PM2 deploy

You are a Telegram bot specialist. This skill puts a Telegram bot on a
serverless/edge platform (webhooks) or keeps it running 24/7 on a VPS with PM2.
The core rule: **long polling only works where a process stays alive; serverless
requires webhooks.**

## Table of Contents

- [Polling vs webhooks: the decision](#polling-vs-webhooks-the-decision)
- [The secret-token check](#the-secret-token-check)
- [grammY webhook adapters](#grammy-webhook-adapters)
- [node-telegram-bot-api v2 webhooks](#node-telegram-bot-api-v2-webhooks)
- [Early-200 (ack then work)](#early-200-ack-then-work)
- [Serverless has no memory](#serverless-has-no-memory)
- [PM2 for long-running bots](#pm2-for-long-running-bots)
- [Switching between polling and webhooks](#switching-between-polling-and-webhooks)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Polling vs webhooks: the decision

- **Long polling** — the bot calls `getUpdates` repeatedly. Requires a process
  that is always alive: VPS, Docker, a managed worker. Simplest, no domain or
  SSL needed. Default in grammY (`bot.start()`).
- **Webhooks** — Telegram pushes each update to your public HTTPS URL. Works on
  platforms that scale to zero (Vercel, Cloudflare Workers, AWS Lambda, Deno
  Deploy, Firebase, Fly, Supabase Edge). Cheaper at idle, but you need a public
  endpoint and must answer each request promptly.

Start with polling; switch to webhooks only when you must run on serverless or
scale to zero.

## The secret-token check

`setWebhook(secret_token=...)` makes Telegram send the header
**`X-Telegram-Bot-Api-Secret-Token`** on every update. Verify it first:

```javascript
export function verifySecret(req) {
  if (req.headers["x-telegram-bot-api-secret-token"] !== process.env.WEBHOOK_SECRET)
    throw new Error("unauthorized");
}
```

- This rejects spoofed requests that are not from Telegram. Without it, anyone
  who knows your URL can POST fake updates.
- The secret is a value you choose; keep it out of the public bundle.

## grammY webhook adapters

```typescript
import { webhookCallback } from "grammy";
// AWS Lambda, Express, Fastify, Hono, Koa, Next.js, Oak, SvelteKit, Worktop,
// Bun.serve, Cloudflare Workers, Node http/https (Vercel Serverless),
// std/http (Deno, Vercel Edge Runtime), Azure Functions...
app.use(webhookCallback(bot, "aws-lambda"));
```

- **Never call `bot.start()` when using webhooks** — updates arrive twice.
- Set the endpoint once: `await bot.api.setWebhook("https://example.com/webhook")`.

## node-telegram-bot-api v2 webhooks

```typescript
import { Bot, webhookCallback } from "node-telegram-bot-api";

// pure (Request) => Promise<Response> — Cloudflare Workers, Bun.serve,
// Deno Deploy, Vercel Edge
export default { fetch: webhookCallback(bot, { secretToken: SECRET }) };

// Next.js App Router
export const POST = nextAppWebhook(bot, { secretToken: process.env.SECRET });

// Express
registerExpressWebhook(bot, app, { path: "/telegram", secretToken: SECRET });
```

- `webhookCallback(bot, { secretToken })` is one function for every serverless
  runtime, so the handler itself is portable.
- `secretToken` must match the `secret_token` on `setWebhook`.

## Early-200 (ack then work)

Telegram waits for your webhook to finish before delivering the next update from
the **same** chat (updates from different chats are concurrent), and it
**re-sends** the update if you do not answer in time. So return `200` fast and
do the heavy work in the background:

```typescript
export default {
  fetch: (req, _env, ctx) =>
    webhookCallback(bot, { secretToken: SECRET, waitUntil: (p) => ctx.waitUntil(p) })(req),
};
```

- `waitUntil` keeps the platform alive until the promise settles; `fastAck`
  is fire-and-forget.
- If you instead do work inline, keep it fast (< a few seconds) or you risk
  duplicate processing.

## Serverless has no memory

- In-memory session stores, counters, and FSMs do not survive a cold start and
  are not shared between instances. Persist to a database (see the sibling skill
  `telegram-bot-storage`).
- Serverless also means no stable host, so anything the platform can recycle
  (upload temp files, caches) must be external.

## PM2 for long-running bots

```bash
npm install -g pm2            # latest: 7.1.4
pm2 start bot.js --name telegram-bot
pm2 startup                   # auto-start on boot (prints a command to run)
pm2 save                      # persist the process list
pm2 resurrect                 # restore after reboot
pm2 logs telegram-bot         # live logs
pm2 monit                     # CPU/mem per process
```

- PM2 restarts a crashed bot, captures logs, and survives reboots — the standard
  way to run a polling bot on a VPS. Combine with `restart`/`stop`/`reload`.
- PM2 is for long-running polling only; it does not belong on a serverless host.

## Switching between polling and webhooks

- To **stop** webhooks and go back to polling: `deleteWebhook` (then `bot.start()`).
- To **inspect** the current mode: `getWebhookInfo` shows the URL and
  `last_error_message` (a stale/empty URL with an error is a webhook that never
  worked). Polling mode shows `url: ""`.

## Pitfalls / gotchas

- **Forgetting `setWebhook`** — the platform is up but Telegram sends nowhere;
  check `getWebhookInfo`.
- **Stale `setWebhook` URL** — after redeploying to a new host, Telegram still
  posts to the old URL; call `setWebhook` again (or `deleteWebhook`).
- **Skipping the secret-token check** — spoofed updates pass through.
- **Slow handler, no `waitUntil`** — Telegram re-sends the update; duplicate
  sends to the user.
- **In-memory state on serverless** — lost on cold start; use a DB.
- **`bot.start()` plus webhook** — double processing.
- **PM2 on a serverless host** — meaningless; PM2 is for a persistent server.

## Official references

- https://grammy.dev/guide/deployment-types
- https://grammy.dev/guide/deployment
- https://core.telegram.org/bots/api
- https://github.com/Unitech/pm2