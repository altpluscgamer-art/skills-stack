---
name: telegram-bot-storage
description: >-
  Persistence for a Telegram bot: SQLite-first with better-sqlite3 (v13.2.0),
  a repository pattern, a minimal migration runner, indexes, and a clear rule
  for when to reach for a real database. Use when the user asks to store bot
  data, use SQLite for a telegram bot, add a database for the bot, create a bot
  settings table, keep user sessions in DB, or handle bot state persistence.
---

# Telegram Bot Storage

You are a Telegram bot specialist. This skill makes bot state durable: a
SQLite-first layer on `better-sqlite3` (13.2.0), a repository pattern, a
minimal migration runner, session rows for multi-step flows, and the decision
rule for when SQLite stops being enough. Pair with the sibling skills
`telegram-admin-panel` (reads/writes this layer) and `telegram-serverless-deploy`
(serverless has no durable memory — this is what makes state survive).

## Table of Contents

- [Why not in-memory](#why-not-in-memory)
- [better-sqlite3: synchronous is fine](#better-sqlite3-synchronous-is-fine)
- [Migration runner](#migration-runner)
- [Repository pattern](#repository-pattern)
- [Session / state table](#session--state-table)
- [Indexes](#indexes)
- [SQLite vs Postgres](#sqlite-vs-postgres)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Why not in-memory

`Map`s, globals, and FSM in-memory state look fine in dev and die in prod:

- **Polling restarts** — a crash, deploy, or PM2 restart drops every in-memory
  value. Any user mid-way through a multi-step form is stuck, because the next
  message finds no pending step and hits a catch-all handler.
- **Webhook cold starts** — serverless platforms spin up a fresh instance per
  burst with no shared memory. There is no `Map` to read on the second update.

The single durable argument: **state a user can be interrupted in must live in
the database.** Anything else is a memory leak you only notice at 3am.

## better-sqlite3: synchronous is fine

`better-sqlite3` is a synchronous API. That is correct inside the Node event
loop for a bot: each read is a sub-millisecond in-memory page lookup, and you
would instead be paying for callback overhead and context switching.

```ts
import Database from "better-sqlite3";

const db = new Database("bot.db");
db.pragma("journal_mode = WAL"); // concurrent reads while writing; required for two-process writes
db.pragma("foreign_keys = ON");  // foreign keys are OFF by default in SQLite

db.prepare("INSERT INTO users (user_id, lang) VALUES (@user_id, @lang)").run({
  user_id: 123,
  lang: "en",
});
db.prepare("SELECT * FROM users WHERE user_id = @user_id").get({ user_id: 123 });
db.prepare("SELECT * FROM users").all();
const info = db.prepare("UPDATE users SET lang = @lang WHERE user_id = @user_id").run({
  user_id: 123,
  lang: "ru",
});
if (info.changes === 0) console.log("no row matched");

// Multi-statement atomic writes: transaction(fn) then call the returned function
const insertBoth = db.transaction((a: number, b: number) => {
  db.prepare("INSERT INTO users (user_id, lang) VALUES (@a, 'en')").run({ a });
  db.prepare("INSERT INTO config (key, value) VALUES ('last_admin', @b)").run({ b });
});
insertBoth(123, 999); // commits together or rolls back together
```

The synchronous API "bites" when a query is genuinely expensive (a full-table
scan over millions of rows) — it blocks the event loop until it finishes, so an
update batch behind it delays other chats. Keep statements indexed and short.

## Migration runner

`schema_version` table plus numbered `NNN_name.sql` files, applied pending in
ascending order inside one transaction.

```ts
import fs from "node:fs";
import path from "node:path";

db.exec("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY)");

export function migrate(dir: string) {
  const apply = db.transaction(() => {
    const top = (db.prepare("SELECT MAX(version) AS v FROM schema_version").get() as { v: number | null }).v;
    const applied = top ?? -1;
    const files = fs
      .readdirSync(dir)
      .filter((f) => /^\d{3}_.*\.sql$/.test(f))
      .sort(); // NNN_name.sql → ascending
    for (const file of files) {
      const ver = Number(file.split("_")[0]);
      if (ver <= applied) continue;
      db.exec(fs.readFileSync(path.join(dir, file), "utf8"));
      db.prepare("INSERT INTO schema_version (version) VALUES (?)").run(ver);
    }
  });
  apply(); // commits once, or rolls back every file in the batch
}
migrate(new URL("./migrations", import.meta.url).pathname);
```

`001_init.sql`:

```sql
CREATE TABLE IF NOT EXISTS users (
  user_id   INTEGER PRIMARY KEY,
  lang      TEXT NOT NULL DEFAULT 'en',
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS config (
  key   TEXT PRIMARY KEY,
  value TEXT
);
```

## Repository pattern

Wrap each table in a module of prepared statements, not ad-hoc SQL in handlers.
Use the `UPSERT` (`INSERT ... ON CONFLICT`) pattern so handlers never branch on
"exists or not."

```ts
const upsertUser = db.prepare(`
  INSERT INTO users (user_id, lang, created_at)
  VALUES (@user_id, @lang, datetime('now'))
  ON CONFLICT(user_id) DO UPDATE SET lang = @lang
`);
const findUser = db.prepare("SELECT * FROM users WHERE user_id = @user_id");
const setUserLang = db.prepare("UPDATE users SET lang = @lang WHERE user_id = @user_id");

export const users = {
  upsert: (userId: number, lang: string) => upsertUser.run({ user_id: userId, lang }),
  find: (userId: number) => findUser.get({ user_id: userId }) as { user_id: number; lang: string } | undefined,
  setLang: (userId: number, lang: string) => setUserLang.run({ user_id: userId, lang }),
};
```

## Session / state table

Multi-step flows (broadcast text, ban target) need a row, not a `Map`. Expire
stale rows so an abandoned step does not linger forever.

```sql
CREATE TABLE IF NOT EXISTS bot_state (
  chat_id    INTEGER PRIMARY KEY,
  step       TEXT,
  payload    TEXT,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

```ts
const setStep = db.prepare(`
  INSERT INTO bot_state (chat_id, step, updated_at) VALUES (@chat_id, @step, datetime('now'))
  ON CONFLICT(chat_id) DO UPDATE SET step = @step, updated_at = datetime('now')
`);
const takeStep = db.prepare("SELECT * FROM bot_state WHERE chat_id = @chat_id");
const clearStep = db.prepare("DELETE FROM bot_state WHERE chat_id = @chat_id");

setStep.run({ chat_id: 123, step: "broadcast_text" });
const row = takeStep.get({ chat_id: 123 });   // one-shot flow: read, then clearStep
// Purge rows older than a day (run on boot or on a cron):
db.prepare("DELETE FROM bot_state WHERE updated_at < datetime('now', '-1 day')").run();
```

## Indexes

Index the columns you **filter** on (and the ones a secondary query sorts or
joins by), not the primary key.

```sql
CREATE INDEX IF NOT EXISTS idx_users_lang       ON users(lang);
CREATE INDEX IF NOT EXISTS idx_state_updated_at ON bot_state(updated_at);
```

`user_id INTEGER PRIMARY KEY` is already indexed by SQLite (it is the rowid).

## SQLite vs Postgres

SQLite is the right default for a bot: one file, no server, WAL gives you
concurrent readers. Reach for Postgres when you have **multiple bot instances**
writing the same dataset (a sharded webhook fleet, a worker pool) or sustained
heavy writes with readers.

⚠️ **Two processes writing the same SQLite file need WAL plus short transactions.**
Enable `journal_mode = WAL`, keep each transaction small and fast, and avoid
long read transactions — otherwise you get `SQLITE_BUSY` under contention. If you
run one process, plain default journal mode is also fine.

## Pitfalls / gotchas

- **Bot token stored in the DB**: never. The token goes in an env var and nowhere
  else. A DB file can end up in a dump, a backup, a git commit, or a log — and
  the token is the only credential for the bot.
- **In-memory state that "works"**: `Map`-based FSMs and step trackers survive a
  dev session and vanish on restart, leaving users stuck mid-flow. Put any state
  a user can be interrupted in into `bot_state`.
- **No migration, schema edited by hand**: `CREATE TABLE IF NOT EXISTS` in a
  handler silently does nothing once the table exists, so new columns never
  appear. Always go through the numbered-file runner.
- **Unindexed lookups**: filtering on an unindexed column is a full scan; the
  synchronous API then blocks the event loop and delays every other chat.
- **Long transactions on SQLite**: a multi-second `transaction(fn)` under two
  processes → `SQLITE_BUSY`. Keep transactions short.
- **`better-sqlite3` is a native module**: it compiles a C++ addon, so it needs
  a build step and a prebuilt binary matching your Node ABI. On serverless/edge
  platforms without a native runtime it will not load — in that case switch to a
  hosted Postgres or a JS-only DB.
- **Missing `foreign_keys` pragma**: foreign keys are off by default in SQLite, so
  an unenforced constraint silently passes. Call the pragma on every connection.

## Official references

- https://core.telegram.org/bots/api
- https://github.com/WiseLibs/better-sqlite3
- https://www.sqlite.org/pragma.html
- https://www.postgresql.org
