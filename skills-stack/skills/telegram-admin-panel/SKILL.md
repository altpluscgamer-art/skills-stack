---
name: telegram-admin-panel
description: >-
  Build a bot admin panel — a restricted /admin inline menu with role gating,
  step-by-step forms (broadcast text, ban user), bot stats, and runtime-editable
  config. Use when the user asks to add an admin panel, admin menu, broadcast to
  users, moderation, a bot settings panel, or to restrict commands to admins.
---

# Telegram Admin Panel

You are a Telegram bot specialist. This skill adds a gated `/admin` panel to an
existing bot: an inline menu reachable only by allow-listed admin ids, a small
step-state machine that collects multi-step input (broadcast text, a user id to
ban) with cancel, a stats view, and config that can be edited at runtime without
redeploying. Framework here is **grammY** (`grammy` 1.48.0) for consistency with
the Node skills; see the sibling skill `telegram-bot-storage` for the DB layer
this panel reads and writes.

## Table of Contents

- [Role gate (allow-list)](#role-gate-allow-list)
- [Inline admin menu](#inline-admin-menu)
- [Step-state machine](#step-state-machine)
- [Broadcast with throttling](#broadcast-with-throttling)
- [Stats & runtime config](#stats--runtime-config)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Role gate (allow-list)

Admins are a set of **integer user ids** parsed from the environment. User ids
are positive integers (`ctx.from.id`); parse them as numbers, never trust a
"role" field from the client (a user can post any `chat`/`from` shape into a
bot — there is no server-side "admin" claim on the Bot API for a private chat).

```ts
// config.ts
export const ADMIN_IDS = new Set(
  (process.env.ADMIN_IDS ?? "").split(",").map(Number).filter((n) => Number.isInteger(n) && n > 0)
);
```

```ts
// isAdmin.ts
import { Context, NextFunction } from "grammy";
export function isAdmin(ctx: Context): boolean {
  const id = ctx.from?.id;
  return typeof id === "number" && ADMIN_IDS.has(id);
}
// Silent 403-style reject: non-admins get nothing, no hint that the command exists.
export function requireAdmin(ctx: Context, next: NextFunction) {
  if (!isAdmin(ctx)) return;
  return next();
}
```

Use it as middleware on the command only: `bot.command("admin", requireAdmin, ...)`.
Do not gate the whole bot or a `message` catch-all with it — that is the classic
mistake that silently drops every non-admin message.

## Inline admin menu

Every `callback_data` string is ≤ **64 bytes**, so keep the action ids short and
store long payloads server-side. Always call `ctx.answerCallbackQuery()` first —
otherwise the client shows a spinner indefinitely.

```ts
bot.command("admin", requireAdmin, async (ctx) => {
  await ctx.reply("Admin panel", {
    reply_markup: {
      inline_keyboard: [
        [
          { text: "📢 Broadcast", callback_data: "admin_broadcast" },
          { text: "🚫 Ban user", callback_data: "admin_ban" },
        ],
        [
          { text: "📊 Stats", callback_data: "admin_stats" },
          { text: "👥 Users", callback_data: "admin_users" },
        ],
        [{ text: "🔧 Settings", callback_data: "admin_settings" }],
      ],
    },
  });
});

bot.on("callback_query", requireAdmin, async (ctx) => {
  await ctx.answerCallbackQuery(); // ALWAYS: clears the client spinner
  const data = ctx.match;          // the callback_data string
  switch (data) {
    case "admin_broadcast": {
      steps.set(ctx.chat.id, "broadcast_text");
      await ctx.reply("Send the broadcast text, or /cancel");
      break;
    }
    case "admin_ban": {
      steps.set(ctx.chat.id, "ban_user_id");
      await ctx.reply("Send the integer user id to ban, or /cancel");
      break;
    }
    case "admin_stats":
      await sendStats(ctx);
      break;
    default:
      await ctx.reply("Unknown action.");
  }
});
```

The 64-byte cap is what bites when you try to embed a user id or a message id
into `callback_data` (e.g. `admin_ban_123456789012345678`). If you must target a
row, store it server-side and pass only a short token back.

## Step-state machine

A tiny per-chat state map is enough — no FSM library needed. One pending action
per chat id, cleared on completion or `/cancel`. In-memory state is fine here
**only** under long polling with one process; under webhooks you must back this
with a DB (see the sibling skill `telegram-bot-storage`), or the step is lost on
every cold start.

```ts
type Step = "broadcast_text" | "ban_user_id" | null;
const steps = new Map<number, Step>(); // chat_id -> pending step

bot.command("cancel", async (ctx) => {
  steps.delete(ctx.chat.id);
  await ctx.reply("Cancelled.");
});

bot.on("message:text", requireAdmin, async (ctx) => {
  const step = steps.get(ctx.chat.id);
  if (!step) return;                    // not in a step flow
  steps.delete(ctx.chat.id);            // one shot: consume the step

  if (step === "broadcast_text") {
    await broadcast(ctx.message.text);
  } else if (step === "ban_user_id") {
    const userId = Number(ctx.message.text.trim());
    if (!Number.isInteger(userId)) {
      await ctx.reply("That is not an integer user id. /cancel to abort.");
      return;
    }
    await bot.api.banChatMember(ctx.chat.id, userId); // or a stored group id
    await ctx.reply(`Banned ${userId}.`);
  }
});
```

## Broadcast with throttling

Global limit is ~30 msg/s, ~1 msg/s per single chat. Broadcast to many users =
many distinct chats, so you can go reasonably fast, but stay under the global
cap and add a sleep between batches. Never loop `sendMessage` with no pause —
you will hit `429` and every retry makes it worse.

```ts
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

async function broadcast(text: string) {
  const users = db.prepare("SELECT user_id FROM users").all() as { user_id: number }[];
  let sent = 0;
  for (const { user_id } of users) {
    try {
      await bot.api.sendMessage(user_id, text);
      sent++;
    } catch (e) {
      // 403 = user blocked the bot; log and skip. Never abort the whole broadcast.
    }
    if (sent % 20 === 0) await sleep(1000); // ~20 msg/s, safely under ~30 msg/s global
  }
  console.log(`Broadcast sent to ${sent}/${users.length}`);
}
```

On `429` read `retry_after` from the error and sleep that many seconds before
continuing.

## Stats & runtime config

Stats are a DB read. Config that must change at runtime (welcome text, a flag,
a rate) belongs in a DB table, not in code/env — editing env means redeploying.

```ts
async function sendStats(ctx: Context) {
  const { n } = db.prepare("SELECT COUNT(*) AS n FROM users").get() as { n: number };
  const { m } = db.prepare("SELECT COUNT(*) AS m FROM messages").get() as { m: number };
  await ctx.reply(`Users: ${n}\nMessages: ${m}`);
}

db.exec(`CREATE TABLE IF NOT EXISTS config (key TEXT PRIMARY KEY, value TEXT)`);
const getConfig = (key: string, def: string) =>
  (db.prepare("SELECT value FROM config WHERE key = @key").get({ key }) as { value: string } | undefined)?.value ?? def;
const setConfig = (key: string, value: string) =>
  db.prepare(
    "INSERT INTO config (key, value) VALUES (@key, @value) ON CONFLICT(key) DO UPDATE SET value = @value"
  ).run({ key, value });
```

The schema, migration runner, and the `users` table itself live in
`telegram-bot-storage` — reference that skill instead of duplicating them here.

## Pitfalls / gotchas

- **Admin list in code/env goes stale**: a hardcoded `ADMIN_IDS` means adding an
  admin requires a redeploy. Read admin ids from a DB `admins` table and cache
  for a minute if you need the speed; env list is fine only for one-or-two admins.
- **Broadcast hammers the rate limit**: no pause between sends → `429` storms.
  Batch (~20/s) and sleep between batches; respect `retry_after` on `429`.
- **`callback_data` overflow with long ids**: 64-byte cap. Never put a long id
  (user id, message id) directly in `callback_data` — store it server-side and
  pass a short key, or the `400 Bad Request` is silent from the user's view.
- **Forgetting `answerCallbackQuery`**: the client spinner hangs and the next
  button press can misbehave. Call it first thing in every `callback_query`.
- **Admins in a group vs private chat**: an allow-list by user id gates the
  *user*, not the chat. If `/admin` runs in a group, non-admin members see
  nothing (correct), but `ctx.chat.id` is then a group id — `banChatMember`
  needs a group id, while broadcast targets individual `user_id`s. Know which
  id each action expects.
- **No audit log**: a ban or broadcast with no record is untraceable. Insert an
  `admin_log(admin_id, action, detail, created_at)` row before every mutating
  action, and read it back in the stats view.

## Official references

- https://core.telegram.org/bots/api
- https://grammy.dev
- https://core.telegram.org/bots/faq
