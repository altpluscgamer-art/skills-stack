# grammY Inline Menu — pagination & select menus

What this covers: the `grammy-inline-menu` plugin (v9.3.0 on npm) for building
tree-shaped inline menus with **pagination**, **select/toggle** rows and
submenus — the part of "menu keyboards" that plain inline keyboards make
verbose. Written for an agent that already knows grammY basics (see the parent
skill `telegram-grammy`). Everything below is from the package source
(`source/menu-template.ts`, `source/menu-middleware.ts`) and the repo README.

## Table of Contents

- [Install](#install)
- [MenuTemplate & MenuMiddleware](#menutemplate--menumiddleware)
- [Buttons: interact / url / choose / toggle](#buttons-interact--url--choose--toggle)
- [Pagination & select](#pagination--select)
- [Submenus & tree-shaped callback data](#submenus--tree-shaped-callback-data)
- [Editing the message body](#editing-the-message-body)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Install

```bash
npm install grammy grammy-inline-menu
```

Requires `grammy` (the plugin builds on it, it does not bundle it).

## MenuTemplate & MenuMiddleware

```typescript
import { MenuMiddleware, MenuTemplate } from "grammy-inline-menu";

type Ctx = Context & SessionFlavor<SessionData>;   // your context type

const menu = new MenuTemplate<Ctx>((ctx) => `Hey ${ctx.from.first_name}!`);
menu.interact("unique", { text: "I am excited!", do: async (ctx) => {
  await ctx.reply("As am I!");
  return false;                                  // false = stay on the menu
}});

const menuMiddleware = new MenuMiddleware("/", menu);   // "/" = root path

const bot = new Bot<Ctx>(process.env.BOT_TOKEN!);
bot.command("start", (ctx) => menuMiddleware.replyToContext(ctx));
bot.use(menuMiddleware);                          // must be registered
await bot.start();
```

- `new MenuTemplate<Ctx>(body)` — `body` is a function `(ctx) => string` (or
  `{ text, parse_mode }`, see "Editing the message body").
- `new MenuMiddleware(rootPath, menu)` — `rootPath` is the callback-data prefix,
  conventionally `"/"`.
- `menuMiddleware.replyToContext(ctx)` sends the menu into the current chat.
  **Do not** pass it directly as a middleware (`bot.command("start",
  menuMiddleware.replyToContext)`) — the plugin throws: wrap it in an arrow.
- `bot.use(menuMiddleware)` is required for the plugin to see button presses.
- `menuMiddleware.tree()` prints the regexes it matches (debugging).

## Buttons: interact / url / choose / toggle

```typescript
menu.interact("unique", {                        // fires on every press
  text: "I am excited!",
  do: async (ctx) => { await ctx.reply("As am I!"); return false; },
});
menu.url({ text: "Website", url: "https://example.com", joinLastRow: true });
menu.choose("unique", {                          // pick one of choices
  choices: ["walk", "swim"],
  do: async (ctx, key) => { await ctx.reply(`You chose ${key}`); },
});
menu.toggle("unique", {                          // boolean on/off
  text: (ctx) => (ctx.session.flag ? "ON" : "OFF"),
  isSet: (ctx) => ctx.session.flag,
  set: async (ctx, value) => { ctx.session.flag = value; },
});
```

- **v9 is options-object style**: `menu.interact("unique", {...})`, NOT the old
  positional `menu.interact(fn, "unique", {...})`. Mixing the two silently
  breaks (the old signature's first arg is treated as the id).
- `choose` requires `choices` + `do`. `interact` requires `text` + `do`.
- `do` returns `boolean`/`undefined` — returning `false` keeps the menu open;
  returning `true`/`undefined` closes it.
- `text` may be a function `(ctx) => string` for dynamic labels.

## Pagination & select

```typescript
menu.pagination("p", {                           // page nav row: ◀ ▶
  getCurrentPage: (ctx) => ctx.session.page,
  getTotalPages: (ctx) => Math.ceil(items.length / PER_PAGE),
  setPage: async (ctx, page) => { ctx.session.page = page; },
});
menu.select("s", {                               // multi-option toggle row
  choices: ["a", "b", "c"],
  isSet: (ctx, key) => ctx.session.sel.includes(key),
  set: async (ctx, key, value) => { /* mutate selection */ },
  setPage: async (ctx, page) => { ctx.session.page = page; },  // optional
});
```

- `pagination(uniqueIdentifierPrefix, options)` requires `getCurrentPage`,
  `getTotalPages`, `setPage` — otherwise it throws a `TypeError`.
- `select(uniqueIdentifierPrefix, options)` requires `choices`, `set`,
  `isSet`; `setPage` is optional. If you just want a single pick, use
  `choose` instead of `select`.
- This is the idiomatic replacement for hand-rolled pagination keyboards:
  no manual `◀ / ▶` callback bookkeeping, the plugin wires the page state.

## Submenus & tree-shaped callback data

```typescript
menu.submenu("sub", new MenuTemplate<Ctx>((ctx) => "Submenu"), {
  text: "Open submenu",
});
menu.chooseIntoSubmenu("pick", {
  choices: ["x", "y"],
  do: async (ctx, key) => { /* ... */ },
}, new MenuTemplate<Ctx>((ctx) => "Pick a choice"));
```

- The library encodes the menu tree into the **callback data path**, like a
  file system: root is `/`, a button is `/my-button`, a submenu is
  `/my-submenu/`. A path ending in `/` opens a menu; otherwise it is an
  interaction.
- `submenu(unique, submenu, options)` and
  `chooseIntoSubmenu(unique, options, submenu)` let you nest levels.

## Editing the message body

```typescript
const menu = new MenuTemplate<Ctx>((ctx) => ({
  text: "<i>Hey</i> <b>there</b>!",
  parse_mode: "HTML",
}));
```

- The body function may return `{ text, parse_mode }` to use rich formatting
  without a separate reply. Use `telegram-format` (same author) for safe
  MarkdownV2 escaping.

## Pitfalls / gotchas

- **Old positional signatures (pre-v9)** — `menu.interact(fn, id, opts)`,
  `menu.url("Text", url, opts)`, `menu.choose(id, [..], opts)` are **gone**.
  Update to the v9 options-object form or the menu silently misbehaves.
- **`replyToContext` as bare middleware** — the plugin throws
  `TypeError('Do not supply this as a middleware directly...')`. Always wrap:
  `ctx => menuMiddleware.replyToContext(ctx)`.
- **Missing `bot.use(menuMiddleware)`** — buttons appear but presses do
  nothing.
- **`pagination`/`select` without the required callbacks** — the plugin throws
  `TypeError` at setup; pass all of `getCurrentPage`/`getTotalPages`/`setPage`
  (pagination) or `choices`/`set`/`isSet` (select).
- **Returning the wrong value from `do`** — returning `true` closes the menu;
  return `false` to keep it open.
- **Version drift** — the plugin's major versions (6→7→8→9) changed the
  framework (Telegraf→grammY) and the signature style. Pin the version you
  wrote against.

## Official references

- https://github.com/EdJoPaTo/grammy-inline-menu
- https://www.npmjs.com/package/grammy-inline-menu
- https://grammy.dev
