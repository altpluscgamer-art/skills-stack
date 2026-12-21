---
name: telegram-bot-i18n
description: >-
  Make a Telegram bot speak multiple languages. Covers the grammY
  @grammyjs/i18n plugin (Fluent .ftl files, per-user locale in session,
  ctx.t, setLocale/getLocale) and a framework-agnostic locale-dictionary
  pattern. Use when the user asks to add languages, i18n, locales,
  localize messages, or "make the bot multilingual".
---

# Telegram bot i18n / multi-language

You are a Telegram bot specialist. This skill makes a bot speak multiple
languages: per-user locale selection, message dictionaries, and localized
commands. The recommended path in grammY is the official **`@grammyjs/i18n`**
plugin (1.1.2) built on **Fluent** (Mozilla's localization syntax); a plain
dictionary pattern works in any framework.

## Table of Contents

- [Choosing an approach](#choosing-an-approach)
- [Project structure](#project-structure)
- [Fluent files (.ftl)](#fluent-files-ftl)
- [Setting up the i18n plugin](#setting-up-the-i18n-plugin)
- [Using translations](#using-translations)
- [The /language command (with sessions)](#the-language-command-with-sessions)
- [Framework-agnostic dictionary pattern](#framework-agnostic-dictionary-pattern)
- [Localized commands](#localized-commands)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Choosing an approach

- **grammY + `@grammyjs/i18n`** — when the bot is grammY. It loads `.ftl`
  files, picks the locale per user automatically, supports pluralization and
  rich Fluent syntax, and stores the chosen locale in the session.
- **Plain dictionary** — any framework (aiogram, PTB, Telegraf, ...). A locale
  map keyed by language code with a `t(userId, key)` helper. Simple, no deps,
  but you write your own pluralization.

If you need dates, numbers, or units localized, do it explicitly — the plugin
localizes text only.

## Project structure

```
bot/
├── bot.ts
└── locales/
    ├── en.ftl
    ├── de.ftl
    ├── it.ftl
    └── ru.ftl
```

- One `.ftl` file per locale, in a `locales/` folder.
- `defaultLocale` is used when the user's language has no translation.

## Fluent files (.ftl)

```
# locales/en.ftl
start = Hi, how can I /help you?
help =
    Send me some text, and I can make it bold for you.
    You can change my language using the /language command.
```

- Fluent syntax: `key = value`, continuation lines are indented.
- Pluralization, placeholders, and selectors are Fluent-native
  (see projectfluent.org).

## Setting up the i18n plugin

```typescript
import { Bot, Context, session, SessionFlavor } from "grammy";
import { I18n, I18nFlavor } from "@grammyjs/i18n";

interface SessionData { __language_code?: string; }
type MyContext = Context & SessionFlavor<SessionData> & I18nFlavor;

const bot = new Bot<MyContext>(process.env.BOT_TOKEN!);

const i18n = new I18n<MyContext>({
  defaultLocale: "en",
  directory: "locales",      // load all translation files from locales/
  useSession: true,          // store the user-chosen locale in the session
});

// session middleware MUST be registered BEFORE the i18n middleware
bot.use(session({ initial: () => ({}) }));
bot.use(i18n);
```

- `useSession: true` is what lets `/language` persist a choice.
- Without sessions, the locale comes from `ctx.from.language_code` — but that
  is only visible if the user has previously started a private conversation with
  the bot, and the choice is not stored.
- On Deno Deploy, `directory` does not load; use `await i18n.loadLocalesDir("locales")`.

## Using translations

```typescript
bot.command("start", async (ctx) => {
  await ctx.reply(ctx.t("start"));      // locale chosen automatically
});
```

- `ctx.t("key")` (also `ctx.translate`) returns the translated string for the
  user's locale. Variables: `ctx.t("greeting", { name: ctx.from.first_name })`.

## The /language command (with sessions)

```typescript
bot.command("language", async (ctx) => {
  if (ctx.match === "") return await ctx.reply(ctx.t("language.specify-a-locale"));
  if (!i18n.locales.includes(ctx.match)) return await ctx.reply(ctx.t("language.invalid-locale"));
  if ((await ctx.i18n.getLocale()) === ctx.match) return await ctx.reply(ctx.t("language.already-set"));
  await ctx.i18n.setLocale(ctx.match);
  await ctx.reply(ctx.t("language.language-set"));
});
```

- `i18n.locales` lists registered locales; `ctx.i18n.getLocale()`/`setLocale(loc)`
  read/write the current locale (in session when `useSession` is on).

## Framework-agnostic dictionary pattern

```javascript
// locales.js — works in aiogram/PTB/Telegraf too
const dict = {
  en: { start: "Hi!", choose_lang: "Choose your language:" },
  ru: { start: "Привет!", choose_lang: "Выберите язык:" },
};
const userLang = new Map();          // userId -> 'en' | 'ru' (persist in DB)
const t = (userId, key) => (dict[userLang.get(userId)] || dict.en)[key] || key;
```

- The language picker is an inline keyboard with `callback_data` like `lang_en`,
  `lang_ru` (each ≤ 64 bytes); on tap store the choice, `answerCallbackQuery`,
  and re-render.

## Localized commands

- Register localized command names and descriptions per language with
  `setMyCommands` passing a `language_code`. Users see commands in their locale
  in the bot menu. Register a default set without `language_code` as a fallback.
- Keep the `/language` command name the same across locales so users can always
  find it.

## Pitfalls / gotchas

- **Missing `session` before `i18n`** — `useSession: true` fails to persist;
  register `session(...)` middleware first.
- **`ctx.from.language_code` unavailable** — only set after a private
  conversation; rely on `defaultLocale` and the `/language` picker instead.
- **No `defaultLocale`** — a user in an untranslated locale gets `undefined`;
  always set it and a fallback.
- **Key missing in a locale** — `ctx.t` returns the key or falls back; test
  every locale, don't assume fallback coverage.
- **Hardcoding English strings** — that is the bug this skill prevents; extract
  every user-facing string into `.ftl` / the dictionary.
- **Localizing the wrong things** — dates, numbers, and units are not handled by
  the plugin; format them with a locale-aware library.

## Official references

- https://grammy.dev/plugins/i18n
- https://grammy.dev/plugins/fluent
- https://projectfluent.org/fluent/guide/
- https://core.telegram.org/bots/api