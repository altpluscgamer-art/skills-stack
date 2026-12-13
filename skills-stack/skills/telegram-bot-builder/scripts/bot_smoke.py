#!/usr/bin/env python3
"""Telegram bot smoke test against the real Bot API — no framework required.

Validates a bot token with getMe, reports the active delivery mode with
getWebhookInfo, and optionally sends a canary message to a chat.

Usage:
    python bot_smoke.py --token "$BOT_TOKEN"
    python bot_smoke.py --token "$BOT_TOKEN" --check-webhook --send-to 123456789

Exit codes: 0 = healthy, 1 = API error, 2 = bad usage / missing token.
Stdlib only (urllib) so it runs anywhere.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.telegram.org"


def call(api: str, token: str, method: str, **params) -> dict:
    """Call one Bot API method; return the parsed JSON response."""
    url = f"{api.rstrip('/')}/bot{token}/{method}"
    data = None
    if params:
        data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode("utf-8"))
        except Exception:
            body = {"ok": False, "error_code": e.code, "description": str(e)}
        return body
    except urllib.error.URLError as e:
        return {"ok": False, "error_code": 0, "description": f"network error: {e.reason}"}


def main() -> int:
    ap = argparse.ArgumentParser(description="Telegram bot smoke test")
    ap.add_argument("--token", default=None, help="bot token (or set BOT_TOKEN env var)")
    ap.add_argument("--api", default=API, help="Bot API base URL (default https://api.telegram.org)")
    ap.add_argument("--check-webhook", action="store_true", help="also call getWebhookInfo")
    ap.add_argument("--send-to", default=None, help="chat id to send a canary message to")
    ap.add_argument("--text", default="✅ bot smoke test: I can receive and send.", help="canary text")
    ap.add_argument("--quiet", action="store_true", help="only print failures")
    args = ap.parse_args()

    token = args.token or __import__("os").environ.get("BOT_TOKEN", "")
    if not token:
        print("error: no token. Pass --token or set BOT_TOKEN.", file=sys.stderr)
        return 2

    ok_count = 0
    fail_count = 0

    # 1. Token validity
    me = call(args.api, token, "getMe")
    if not me.get("ok"):
        print(f"FAIL getMe: {me.get('error_code')} {me.get('description')}")
        print("  -> is the token correct? Does the bot username end with 'bot'?")
        return 1
    ok_count += 1
    r = me["result"]
    if not args.quiet:
        print(f"OK  getMe   username=@{r['username']}  id={r['id']}  name={r['first_name']}")

    # 2. Delivery mode
    if args.check_webhook:
        info = call(args.api, token, "getWebhookInfo")
        if not info.get("ok"):
            print(f"FAIL getWebhookInfo: {info.get('error_code')} {info.get('description')}")
            return 1
        ok_count += 1
        h = info["result"]
        url = h.get("url") or "(none — bot is in long-polling mode)"
        if not args.quiet:
            print(f"OK  webhook url={url}")
        if h.get("last_error_message"):
            print(f"FAIL last_error_message={h['last_error_message']} "
                  f"(date={h.get('last_error_date')} conn={h.get('last_error_connection')})")
            fail_count += 1
        pending = h.get("pending_update_count", 0)
        if pending:
            print(f"WARN  pending_update_count={pending} — pass drop_pending_updates=true "
                  "or consume the backlog.")

    # 3. Commands registered
    cmds = call(args.api, token, "getMyCommands")
    if cmds.get("ok"):
        n = len(cmds["result"])
        ok_count += 1
        if not args.quiet:
            print(f"OK  commands  {n} registered")
        if n == 0:
            print("WARN  no bot commands — call setMyCommands with /start, /help.")

    # 4. Canary message
    if args.send_to:
        sent = call(args.api, token, "sendMessage", chat_id=args.send_to, text=args.text)
        if sent.get("ok"):
            ok_count += 1
            if not args.quiet:
                print(f"OK  sendMessage to {args.send_to} (message_id={sent['result']['message_id']})")
        else:
            fail_count += 1
            code = sent.get("error_code")
            hint = {
                400: "chat not found / bot not in that chat / bad payload",
                403: "bot was blocked by the user or kicked from the chat",
                409: "conflict: another process is polling — stop it or switch to webhook",
                429: "rate limited — honor retry_after from the response",
            }.get(code, "unknown error")
            print(f"FAIL sendMessage: {code} {sent.get('description')} -> {hint}")

    print(f"\n{ok_count} check(s) passed{', ' + str(fail_count) + ' failed' if fail_count else ''}")
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
