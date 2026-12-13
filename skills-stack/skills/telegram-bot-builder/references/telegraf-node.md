# Telegraf (Node.js) 4.x patterns

What this covers: building a bot with Telegraf 4.x — minimal setup, handlers, inline/reply keyboards via `Markup`, scenes, sessions, webhooks, `bot.telegram` calls, command args, error handling, graceful shutdown, and rate limiting. Requires Node >= 18.

## Table of Contents
1. Imports & minimal bot
2. Command & message handlers
3. Inline keyboards with `Markup`
4. Action handlers
5. Reply keyboards
6. Scenes & session
7. Webhook mode
8. `bot.telegram.*` methods
9. Command arguments & chat/user ids
10. Error handling
11. Graceful shutdown
12. Rate limiting
13. Polling vs webhook
14. Pitfalls
15. Official references

## Imports & minimal bot

```ts
// Telegraf 4: named exports from 'telegraf'; message filter from 'telegraf/filters'.
import { Telegraf, Markup, Context, Scenes } from 'telegraf';
import { message } from 'telegraf/filters';

const bot = new Telegraf(process.env.BOT_TOKEN!);

bot.start((ctx) => ctx.reply('Welcome!'));
bot.help((ctx) => ctx.reply('Help text'));
bot.command('ping', (ctx) => ctx.reply('pong'));
bot.on(message('text'), (ctx) => ctx.reply(`Echo: ${ctx.message.text}`));

// Long polling (dev default).
bot.launch();
```

## Command & message handlers

```ts
// bot.command handles /cmd plus optional args in ctx.message.text.
bot.command('start', (ctx) => ctx.reply('Started'));

// bot.on(message('text')) — text messages only; message('photo') etc. also exist.
bot.on(message('text'), (ctx) => {
  const text = ctx.message.text;          // typed as string
  void ctx.reply(`You said: ${text}`);
});

// Generic catch-all must come AFTER specific handlers (registered order).
bot.on(message(), (ctx) => ctx.reply('Got a message'));
```

## Inline keyboards with `Markup`

```ts
import { Markup, Context } from 'telegraf';

bot.command('menu', (ctx) =>
  ctx.reply('Pick an option:', Markup.inlineKeyboard([
    Markup.button.callback('Confirm', 'confirm'),
    Markup.button.url('Docs', 'https://core.telegram.org/bots/api'),
    Markup.button.callback('Cancel', 'cancel'),
  ])),
);
```

## Action handlers

```ts
// bot.action(regex, handler) — the regex matches the callback_data string.
bot.action(/^confirm$/, async (ctx) => {
  await ctx.answerCallbackQuery('Confirmed!');  // REQUIRED — ack the button press
  await ctx.editMessageText('You confirmed.');
});
bot.action(/^cancel$/, (ctx) => ctx.answerCallbackQuery('Cancelled'));
```

## Reply keyboards

```ts
import { Markup } from 'telegraf';

bot.command('keys', (ctx) =>
  ctx.reply('Choose a row:', Markup.keyboard([
    ['A', 'B'],          // row 1
    ['C', 'D'],          // row 2
  ]).resize().oneTime()),
);

// Remove the reply keyboard.
bot.command('nokeys', (ctx) => ctx.reply('Bye', Markup.removeKeyboard()));
```

## Scenes & session

```ts
import { Scenes, Markup, Context } from 'telegraf';
import session from '@telegraf/session';

// Wizard scene: enter, steps, leave.
const wizard = new Scenes.WizardScene('wizard',
  async (ctx) => { await ctx.reply('Step 1: name?'); return ctx.wizard.next(); },
  async (ctx) => { await ctx.reply('Step 2: age?'); return ctx.wizard.next(); },
  async (ctx) => { await ctx.reply('Done.'); return ctx.scene.leave(); },
);

const stage = new Scenes.Stage([wizard]);
const bot = new Telegraf(token);
bot.use(session());       // MUST register session BEFORE stage/scenes
bot.use(stage.middleware());
bot.command('wizard', (ctx) => ctx.scene.enter('wizard'));

// WizardContext is the scene-aware context type.
// const wizard = new Scenes.WizardScene<Scenes.WizardContext>('wizard', ...);
```

## Webhook mode

```ts
import { Telegraf } from 'telegraf';
import { webhookCallback } from 'telegraf';

const bot = new Telegraf(token);

// Mount webhookCallback on an HTTP framework of your choice.
import express from 'express';
const app = express();
const webhook = webhookCallback(bot, 'express');
app.post('/webhook', webhook);

// OR launch with built-in webhook server:
bot.launch({ webhook: { domain: 'https://example.com', path: '/webhook', port: 8443 } });
```

## `bot.telegram.*` methods

```ts
// Direct API access — send outside a handler or use the bot object.
await bot.telegram.sendMessage(chatId, 'Direct send');
await bot.telegram.sendChatAction(chatId, 'typing');
await bot.telegram.setMyCommands([
  { command: 'start', description: 'Start the bot' },
]);
```

## Command arguments & chat/user ids

```ts
bot.command('greet', (ctx) => {
  // ctx.message.text = "/greet Alice Bob" → args = ["Alice", "Bob"]
  const args = ctx.message.text.split(' ').slice(1);
  const chatId = ctx.chat.id;     // chat where the message came from
  const userId = ctx.from?.id;    // sender id (may be undefined in some contexts)
  void ctx.reply(`chat=${chatId} user=${userId} args=${args.join(',')}`);
});
```

## Error handling

```ts
// bot.catch handles errors from any handler that isn't awaited/throw elsewhere.
bot.catch((err) => {
  console.error('Bot error:', err);
});
```

## Graceful shutdown

```ts
// Enable graceful stop on SIGINT/SIGTERM.
process.once('SIGINT', () => bot.stop('SIGINT'));
process.once('SIGTERM', () => bot.stop('SIGTERM'));
```

## Rate limiting

```ts
// telegraf-rate-limit is a middleware; install with: npm i telegraf-rate-limit
import rateLimit from 'telegraf-rate-limit';
bot.use(rateLimit({ window: 1000, limit: 1, onLimitExceeded: (ctx) => ctx.reply('Slow down') }));

// Or a manual throttle with a simple Map.
const last = new Map<number, number>();
bot.on(message('text'), async (ctx, next) => {
  const now = Date.now();
  if (now - (last.get(ctx.from.id) ?? 0) < 1000) return;
  last.set(ctx.from.id, now);
  return next();
});
```

## Polling vs webhook

```ts
// Polling: bot.launch() — dev, simple, one process.
bot.launch();

// Webhook: production. Needs a public HTTPS URL + a framework to mount
// webhookCallback, OR pass { webhook: { domain, path, port } } to launch.
bot.launch({ webhook: { domain: 'https://example.com', path: '/webhook', port: 8443 } });
```

## Pitfalls / gotchas

- **Telegraf 4 vs 3 import changes.** v4 uses named exports (`import { Telegraf } from 'telegraf'`) and `import { message } from 'telegraf/filters'`; the old `Telegraf` default export / `extra` API are gone. Check your lockfile version.
- **Must call `ctx.answerCallbackQuery()`** in every action handler. Without it Telegram shows a loading spinner on the button and may drop the update.
- **Not awaiting async handlers.** Telegraf awaits the handler promise, but if you fire-and-forget `ctx.reply` (no `await`), the callback can resolve before the reply sends and errors get lost. `void` the promise or `await` it.
- **`webhookCallback` needs a matching HTTP framework mounted.** `webhookCallback(bot, 'express')` returns an Express handler; use `'fastify'`/`'koa'` for those frameworks. A mismatch yields a runtime failure on POST.
- **Session store must be registered before scenes.** `bot.use(session())` before `bot.use(stage.middleware())`, or scene state won't persist.
- **Node >= 18 required** for Telegraf 4 (uses modern fetch/global APIs).

## Official references

- Telegram Bot API: https://core.telegram.org/bots/api
- Telegraf docs: https://telegraf.js.org/
- telegraf npm: https://www.npmjs.com/package/telegraf
