# Telegram Mini Apps (Web Apps)

What this covers: building a Mini App end to end — the bot-side wiring (`web_app` button, `WebAppInfo`, `answerWebAppQuery`, the `web_app_data` service message), the client-side `Telegram.WebApp` JS API, `initData` verification with HMAC-SHA-256 and the newer Ed25519 `signature`, theming, and the pitfalls that break Mini Apps in production. Every value below is from the official `bots/webapps` reference.

## Table of Contents

- [What a Mini App is](#what-a-mini-app-is)
- [Bot side: opening the app](#bot-side-opening-the-app)
- [Client side: the JS API bootstrap](#client-side-the-js-api-bootstrap)
- [initData verification (HMAC)](#initdata-verification-hmac)
- [initData verification (Ed25519 signature)](#initdata-verification-ed25519-signature)
- [Theme & sizing](#theme--sizing)
- [MainButton, BackButton, Haptics](#mainbutton-backbutton-haptics)
- [In-app actions](#in-app-actions)
- [SecureStorage](#securestorage)
- [React integration](#react-integration)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## What a Mini App is

A Mini App is a plain HTTPS web page rendered inside the Telegram client. There is no native app binary, no app-store review, and no install step — the bot sends a link and the page opens in the client's built-in browser. The page talks to your own backend over normal HTTPS; Telegram only mediates identity (`initData`) and a few client capabilities.

- The page **must be served over HTTPS** from a publicly reachable host.
- The page must load and respond quickly — Telegram's own reference app finishes its bootstrap in the same tick as page load.
- The whole API is one global: `window.Telegram.WebApp` (aliased `tg` below).

## Bot side: opening the app

```python
# open the Mini App from an inline button (private chats only)
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

markup = InlineKeyboardMarkup(
    inline_keyboard=[[
        InlineKeyboardButton(text="Open app", web_app={"url": "https://app.example.com"})
    ]]
)
```

- The `web_app` field on `InlineKeyboardButton` **works only in private chats** — in groups the button does nothing. For group launches use `switch_inline_query` / `switch_inline_query_current_chat` with a `WebAppInfo` instead.
- `answerWebAppQuery` is the bot-side counterpart for inline launches.
- When a user submits `tg.sendData()`, Telegram delivers a `web_app_data` **service message** containing the base64 payload; use it for inline-mode submissions.
- `setChatMenuButton` puts the app in the chat's star button; `setMyDescription` / `setMyShortDescription` advertise it in the profile.

## Client side: the JS API bootstrap

```html
<!-- every Mini App page must load the official script before your own code -->
<script src="https://telegram.org/js/telegram-web-app.js"></script>
```

```javascript
// minimal bootstrap: report readiness, expand, read the user
const tg = window.Telegram.WebApp;
tg.ready();                 // must run before the UI does meaningful work
tg.expand();                // fill the viewport, remove the default header bar
const user = tg.initDataUnsafe.user;
const authDate = tg.initDataUnsafe.auth_date;
```

- `tg.ready()` / `tg.expand()` are the only two calls you should treat as mandatory; everything else is per-feature.
- `tg.initDataUnsafe` is a **convenience parse** of `tg.initData` that is safe to read in the browser but is **not proof of origin**. Never authenticate a user from it alone.
- `tg.version` and `tg.platform` (`android`, `ios`, `macos`, `win`, `linux`, `web`, `weba`, `webz`) let you feature-detect; gate new APIs behind `tg.isVersionAtLeast(major, minor, patch)`.
- `tg.onEvent(type, listener)` / `tg.offEvent(type, listener)` subscribe to `theme_changed`, `viewport_changed`, `view_mode_changed`, `user_settings_changed`, `closing_confirmation_state_changed`.

## initData verification (HMAC)

`tg.initData` is a URL-encoded query string with a `hash` field. Verify it on the **server**, with the bot token as the secret:

```python
# verify Mini App initData on the backend (HMAC-SHA256)
import hmac, hashlib
from urllib.parse import parse_qsl

def verify_init_data(init_data: str, bot_token: str) -> bool:
    pairs = parse_qsl(init_data, keep_blank_values=True)
    data = dict(pairs)
    hash_value = data.pop("hash", "")
    check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret = hmac.new(bot_token.encode(), b"WebAppData", hashlib.sha256).digest()
    return hmac.compare_digest(hash_value, hmac.new(secret, check.encode(), hashlib.sha256).hexdigest())
```

- `secret_key = HMAC_SHA256(bot_token, "WebAppData")`, then `hash == hex(HMAC_SHA256(data_check_string, secret_key))`.
- `data_check_string` is every field **except** `hash`, sorted **alphabetically** by key, in `key=value` form, joined by a **newline** (`\n`, 0x0A).
- Also check `auth_date` (a Unix timestamp) to reject stale payloads.

## initData verification (Ed25519 signature)

Newer clients send a `signature` field instead of requiring your token, so a third party can validate `initData` without seeing the bot token:

- Data-check-string is built as `<bot_id>:WebAppData`, then a newline, then all fields **except** `hash` and `signature`, sorted, `key=value`, newline-joined.
- `signature` is the **base64url-encoded Ed25519** signature of that string, verified against a public key published by Telegram.

Use it when your Mini App must be consumed by partners, or when you want to stop holding the bot token in the validating service.

## Theme & sizing

```javascript
// keep the UI in sync with Telegram's theme
tg.setHeaderColor({ color: "#1c1c1e" });       // header/title bar color
tg.setBackgroundColor({ color: "#000000" });  // body background
const { bg_color, button_color, text_color, hint_color, link_color, section_bg_color,
        section_header_text_color, secondary_section_bg_color, accent_text_color,
        header_bg_color } = tg.themeParams;   // current palette
tg.colorScheme;        // "light" | "dark"
tg.viewportHeight;                    // current visible height
tg.viewportStableHeight;              // height stable across device rotation
```

- Listen to `theme_changed` and re-render; users switch light/dark at runtime.
- `tg.disableVerticalSwipes()` locks the app open; `tg.enableClosingConfirmation()` adds an "Are you sure?" dialog. Read `tg.isClosingConfirmationEnabled` before showing your own prompt.

## MainButton, BackButton, Haptics

```javascript
// MainButton is the client-provided button bar at the bottom of the app
tg.MainButton.setText("Pay 100 ⭐");
tg.MainButton.show();
tg.onEvent("main_button_pressed", () => { /* handle */ });
tg.BackButton.show();                    // appears once the user has navigated deeper
tg.onEvent("back_button_click", () => { tg.close(); });
tg.HapticFeedback.impactOccurred("medium");  // light | medium | heavy | rigid | soft
```

- Prefer `MainButton` over an in-page button for the primary action — it is rendered by the client and reaches every platform idiomatically.
- `tg.setAnimation({ type, duration, curve, params, callback })` animates theme/color changes.

## In-app actions

- `tg.showPopup({ text, button_texts: ["Cancel", "OK"], close_on_click: true })` and `tg.showAlert(...)` for client-drawn dialogs.
- `tg.requestContact()` / `tg.requestLocation()` open the client's native share sheet.
- `tg.openInvoice(chat_id, payload, params)` opens the Stars invoice; `tg.openLink(url)` opens an external URL.
- `tg.sendData(payload)` is inline-mode only — it returns the payload to the bot via `web_app_data`.
- `tg.openTelegramLink()` / `tg.close()` navigate and dismiss.

## SecureStorage

`tg.SecureStorage` (Bot API 9.0+) stores values in the device Keychain/Keystore, so they are encrypted at rest and invisible to other apps:

```javascript
// store a token where other apps cannot read it
tg.SecureStorage.setItem("token", jwt).then((err) => { if (err) console.error(err); });
tg.SecureStorage.getItem("token").then(([err, val]) => { if (!err) console.log(val); });
```

- **Up to 10 items per user per bot** — use it for tokens and auth state, not for app data.
- Methods return `DeviceStorage`, so they chain.

## React integration

```jsx
// hooks/useTelegram.js — one place to talk to the client API
export function useTelegram() {
  const tg = window.Telegram?.WebApp;
  React.useEffect(() => { tg?.ready(); tg?.expand(); }, []);
  return {
    tg,
    user: tg?.initDataUnsafe?.user,
    close: () => tg?.close(),
    main: tg?.MainButton,
  };
}
```

## Pitfalls / gotchas

- **`web_app` button in a group does nothing.** It is private-chat-only; use `switch_inline_query` with `WebAppInfo` in groups.
- **`initDataUnsafe` used as authentication.** It is trivially forgeable. Verify `hash` (or `signature`) server-side before trusting a user.
- **`tg.ready()` missing or late.** The header/title bar stays wrong and some clients wait; call it in the bootstrap tick.
- **Page not HTTPS, or slow first byte.** Telegram requires HTTPS and shows nothing if the page stalls.
- **Ignoring `theme_changed`.** Your hardcoded dark palette will clash when the user switches to light.
- **`MainButton` shown without a listener, or hidden again too early.** Wire `main_button_pressed` before `show()`.
- **Treating `viewportHeight` as stable.** It changes with rotation and keyboard; use `viewportStableHeight` for layout math.
- **Exceeding the 10-item SecureStorage cap** and silently losing writes.
- **Forgetting `expand()`** leaves the default header bar and half-height viewport.

## Official references

- core.telegram.org/bots/webapps
- core.telegram.org/widgets/webapps
- core.telegram.org/bots/api (WebAppInfo, InlineKeyboardButton.web_app, answerWebAppQuery)