# Webhooks vs long polling

What this covers: when to use long polling versus a webhook, every `setWebhook` parameter, how to receive and verify `secret_token`, the exact ports/IPs Telegram calls, how to read `getWebhookInfo` for diagnosis, how `getUpdates` offset confirmation works, and the framework wiring for aiogram / PTB / Telegraf. Written for an agent that already knows Python/Node and Telegram basics.

## Table of Contents

- [When to use which](#when-to-use-which)
- [setWebhook parameters](#setwebhook-parameters)
- [secret_token verification](#secret_token-verification)
- [Network: IPs, ports, TLS](#network-ips-ports-tls)
- [getWebhookInfo diagnostics](#getwebhookinfo-diagnostics)
- [Webhook response semantics](#webhook-response-semantics)
- [Long polling with getUpdates](#long-polling-with-getupdates)
- [Framework wiring](#framework-wiring)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## When to use which

- **Long polling** (`getUpdates`): dev machines, low-traffic bots, local testing, anything behind NAT or without a public TLS endpoint. No public URL needed. One process owns the update stream.
- **Webhook**: production, higher traffic, multiple replicas / horizontal scaling, lower latency, no wasted requests. Requires a public **HTTPS** endpoint with a valid certificate.
- You cannot use both at once — a running webhook and a running `getUpdates` loop conflict with `409 Conflict`.

## setWebhook parameters

| Param | Type | Notes |
|---|---|---|
| `url` | String | HTTPS URL Telegram POSTs updates to. Required. |
| `certificate` | InputFile | Optional self-signed public key (`.pem`); omit for a trusted CA (Let's Encrypt). |
| `ip_address` | String | Optional fixed IP; otherwise resolved from `url` host at set time. |
| `max_connections` | Integer | **1–100, default 40**; number of concurrent updates. |
| `allowed_updates` | String[] | e.g. `["message","callback_query"]`. Empty = all except `chat_member`. |
| `drop_pending_updates` | Bool | Drop queued updates before setting. **Set `true` on restart** to clear stale queue. |
| `secret_token` | String | **1–256 chars.** Telegram sends it in `X-Telegram-Bot-Api-Secret-Token`; you MUST verify it. |
| `timeout` | Integer | Webhook timeout (sec); `0` = max ≈ 2 minutes. |

```python
# Set the webhook (drop stale updates on deploy/restart), then confirm
import httpx, os
SECRET = os.environ["TELEGRAM_WEBHOOK_SECRET"]       # random, 1-256 chars
r = httpx.post("https://api.telegram.org/bot%s/setWebhook" % os.environ["TELEGRAM_BOT_TOKEN"], json={
    "url": "https://example.com/bot/webhook",
    "secret_token": SECRET,
    "allowed_updates": ["message", "callback_query", "chat_member"],
    "drop_pending_updates": True,
    "max_connections": 40,
})
assert r.json()["ok"], r.json()                       # expect {"ok": true}
```

## secret_token verification

When Telegram POSTs an update, it adds the header `X-Telegram-Bot-Api-Secret-Token` equal to the `secret_token` you set. **Verify it in every request before processing** — otherwise anyone who finds your endpoint can forge updates.

```python
# Verify the secret token on every webhook POST; 401 on mismatch
from fastapi import Request, HTTPException
async def handle(request: Request):
    if request.headers.get("X-Telegram-Bot-Api-Secret-Token") != SECRET:
        raise HTTPException(401, "bad secret")
    update = await request.json()
    ...  # process update
```

Return **`401`** (or 403) immediately on a mismatch. Use a high-entropy random secret (e.g. `secrets.token_urlsafe(32)`), store it in env, and set the same value in `setWebhook`.

## Network: IPs, ports, TLS

- **HTTPS only.** Telegram will refuse `http://` (except on ports 80/88/443/8443 where it can speak TLS, but use real HTTPS).
- **Allowed ports: 443, 80, 88, 8443.** Anything else is rejected at `setWebhook` time.
- **TLS cert must be valid** for the domain (Let's Encrypt works; self-signed requires the `certificate` param). A mismatched/expired cert causes `last_error_message` "SSL error" and updates never arrive.
- **Source IPs:** Telegram calls your webhook from the ranges **149.154.160.0/20** and **91.108.4.0/22**. If you tighten a firewall to these, **re-verify against the official docs** before locking down — ranges can change. (Also confirm whether you need the additional range Telegram may add.)
- Behind a reverse proxy: terminate TLS at nginx/Cloudflare/Traefik, forward to the app on `http://127.0.0.1:<port>`. The app sees `X-Forwarded-For`, `X-Forwarded-Proto`; trust the proxy, not the client.

```bash
# nginx — TLS termination in front of the bot, webhook path only
location = /bot/webhook {
    proxy_pass http://127.0.0.1:8080;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto https;
    proxy_set_header Host $host;
    proxy_read_timeout 90s;   # webhook can take up to ~2 min
}
```

## getWebhookInfo diagnostics

`getWebhookInfo` is the first thing to call when updates stop arriving.

```python
# Diagnose webhook health — read pending + last error
info = httpx.get(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/getWebhookInfo").json()["result"]
print(info["url"], info["pending_update_count"])         # url + how many stuck
print(info.get("last_error_date"), info.get("last_error_message"))  # e.g. 401/SSL error
print(info.get("last_error_connection"))                  # connection state string
```

| Field | Meaning |
|---|---|
| `url` | The webhook URL currently set. |
| `has_custom_certificate` | True if a self-signed cert was uploaded. |
| `pending_update_count` | **Updates queued but not yet delivered.** If stuck high → Telegram can't reach you (TLS/IP/port). |
| `ip_address` | IP Telegram resolved from the URL. |
| `last_error_date` | Unix time of the last failed delivery. |
| `last_error_message` | Last error, e.g. `"SSL error"`, `"Connection reset by peer"`, `"Bad Gateway"`. |
| `last_error_connection` | State when the last error occurred. |
| `max_connections` | As set. |
| `allowed_updates` | As set. |

`pending_update_count` climbing with a `last_error_message` means the endpoint is unreachable or erroring — fix TLS/port/route, then re-`setWebhook` with `drop_pending_updates=true` to flush.

## Webhook response semantics

- **Return HTTP 200 fast.** Telegram considers the update delivered on 200. Slow/non-200 responses cause retries and pile-up.
- **Response body may be a method result.** You can put a Telegram method's JSON in the body (e.g. a `sendMessage` call) and Telegram executes it. Prefer sending from your own code for clarity; use the body only for latency-critical replies.
- **Long webhook:** if you need > ~a second, return 200 immediately and do the work asynchronously. The hard max is **2 minutes**; after that the connection is killed and the update is retried.
- **409 Conflict** if a `getUpdates` loop is also running — Telegram terminates one of them.

```python
# Return 200 fast, process async, avoid retry pile-up
async def handle(update):
    await schedule(process, update)   # queue it, return immediately
    return JSONResponse({"ok": True})
```

## Long polling with getUpdates

`getUpdates` blocks up to `timeout` seconds (recommended 50) and returns `Update[]`. **Updates are confirmed only by passing `offset`** — you must pass `offset = last_update_id + 1` on the next call.

```python
# Long-poll loop — always advance offset by last_update_id + 1
offset = 0
while True:
    r = httpx.get(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/getUpdates",
                  params={"offset": offset, "timeout": 50,
                          "allowed_updates": ["message", "callback_query"]}).json()
    for upd in r["result"]:
        offset = max(offset, upd["update_id"] + 1)   # confirm BEFORE processing
        handle(upd)
```

- **`timeout`** (long-poll) is independent from the webhook timeout; 50 s is the sweet spot.
- **`deleteWebhook` first** (`drop_pending_updates=true`) before starting polling, or you get `409 Conflict: terminated by other getUpdates request`.
- **Acknowledgment = offset.** If you crash before advancing `offset`, the update is redelivered (at-least-once). Make handlers idempotent.
- **`allowed_updates`** filters noise. Use it; otherwise `chat_member` and `message_reaction` spam your loop.

## Framework wiring

```python
# aiogram 3 — aiohttp SimpleRequestHandler + setup_aiohttp_app
from aiogram import Bot, Dispatcher
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_aiohttp_app
from aiohttp import web
async def main():
    bot = Bot(os.environ["TELEGRAM_BOT_TOKEN"])
    dp = Dispatcher()
    await bot.set_webhook("https://example.com/bot/webhook", secret_token=SECRET)
    app = web.Application()
    handler = SimpleRequestHandler(dispatcher=dp, bot=bot, secret_token=SECRET)
    handler.register(app, path="/bot/webhook")
    setup_aiohttp_app(app, dp, bot)   # wires the update loop
    web.run_app(app, host="127.0.0.1", port=8080)
```

```python
# python-telegram-bot v20+ — run_webhook
from telegram.ext import ApplicationBuilder
app = ApplicationBuilder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
app.run_webhook(listen="127.0.0.1", port=8080, url_path="bot/webhook",
                secret_token=SECRET,
                webhook_url="https://example.com/bot/webhook")
```

```ts
// Telegraf — webhookCallback + launch({ webhook: { domain, path, port } })
import { Telegraf } from "telegraf";
const bot = new Telegraf(process.env.TELEGRAM_BOT_TOKEN!);
bot.start((ctx) => ctx.reply("hi"));
bot.launch({
  webhook: { domain: "example.com", path: "/bot/webhook", port: 8080, secretToken: SECRET },
});
```

## Pitfalls / gotchas

- **Forgot `deleteWebhook` before polling** → `409 Conflict: terminated by other getUpdates request`. Always `deleteWebhook` first.
- **Handler returns non-200** → Telegram retries, `pending_update_count` grows, you process duplicates. Return 200 fast, make handlers idempotent.
- **TLS on the wrong port / wrong cert** → `last_error_message` shows SSL or connection errors, `pending_update_count` climbs forever. Use 443/80/88/8443 and a valid cert.
- **`pending_update_count` stuck after restart** without `drop_pending_updates=true` → stale queue redelivered. Always set `drop_pending_updates` on deploy.
- **`secret_token` never checked** → anyone can POST fake updates to your endpoint. Verify the header on every request, return 401 on mismatch.
- **Long-lived connection reset** → Telegram may cut idle connections; keep the handler fast, don't hold DB connections open across the request.
- **Webhook behind Cloudflare** with "Under Attack" / bot-fight mode → Telegram's requests get challenged and fail. Allow-list Telegram IP ranges or disable the challenge for the webhook path.
- **Health checks:** add a `GET /healthz` that returns 200 so your load balancer / uptime probe doesn't count Telegram's POSTs as health traffic.

## Official references

- https://core.telegram.org/bots/api#setwebhook
- https://core.telegram.org/bots/api#getwebhookinfo
- https://core.telegram.org/bots/api#getupdates
- https://core.telegram.org/bots/webhooks
- https://aiogram.dev
