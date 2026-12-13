# Formatting messages: HTML, MarkdownV2, entities

What this covers: the three `parse_mode` options, every HTML tag Telegram honors, the exact MarkdownV2 escaping rules, when to use the `entities` array instead of markup, the hard 4096/1024 length limits, how to split long text safely, and copy-paste escape helpers for Python. Written for an agent that already knows Python/Node and Telegram basics.

## Table of Contents

- [parse_mode options](#parse_mode-options)
- [HTML tags](#html-tags)
- [MarkdownV2 escaping](#markdownv2-escaping)
- [entities vs parse_mode](#entities-vs-parse_mode)
- [Length limits & splitting long messages](#length-limits--splitting-long-messages)
- [Link previews](#link-previews)
- [Emoji / unicode](#emoji--unicode)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## parse_mode options

| `parse_mode` | Behavior |
|---|---|
| omitted / `None` | Plain text. **No parsing.** Safest for user-controlled content. |
| `HTML` | Telegram recognizes a small, **valid-HTML subset** (tags below). Unbalanced tags → `400 can't parse entities`. |
| `MarkdownV2` | Superset of old `Markdown`; **all special chars must be backslash-escaped** or it fails. |

- Old `Markdown` (single `*bold*`, `_italic_`) is legacy/deprecated — use `MarkdownV2` for consistency.
- **HTML is usually the better default**: forgiving, human-readable, and much easier to sanitize than MarkdownV2 escaping.

```python
# HTML is the safest default when you control the text
await bot.send_message(chat_id, "<b>Done</b>\nStep <i>2</i> finished.", parse_mode="HTML")
```

## HTML tags

| Tag | Effect |
|---|---|
| `<b>`, `<strong>` | Bold |
| `<i>`, `<em>` | Italic |
| `<u>`, `<ins>` | Underline |
| `<s>`, `<strike>`, `<del>` | Strikethrough |
| `<span class="tg-spoiler">` | Spoiler (blacked out) |
| `<a href="URL">text</a>` | Hyperlink |
| `<code>text</code>` | Monospace inline |
| `<pre>code</pre>` | Monospace block; `<pre><code class="language-python">` for a language tag |
| `<blockquote>` | Quoted block (indented) |
| `<tg-emoji emoji_id="1234567890">` | Custom emoji by ID |

```python
# Build HTML safely: escape user text, then wrap tags ourselves
import html
name = html.escape(user_text, quote=False)          # neutralize < > &
await bot.send_message(chat_id, f'<a href="https://t.me/{html.escape(user_name, quote=False)}">{name}</a>', parse_mode="HTML")
```

Pitfalls / gotchas: **unbalanced or unknown tags → `400 Bad Request: can't parse entities`.** Escape all user text with `html.escape(..., quote=False)` *before* inserting your own tags. Note `quote=False` — HTML tags need literal `"`; escaping them would break `href`.

## MarkdownV2 escaping

In `MarkdownV2` you **must** backslash-escape every literal occurrence of:

`_` `*` `[` `]` `(` `)` `~` `` ` `` `>` `#` `+` `-` `=` `|` `{` `}` `.` `!`

(escape them with `\`, e.g. `\*`, `\.`). `\\` is an escaped backslash.

```python
# Escape every MarkdownV2 special char in user text before formatting
import re
_MDV2_RE = re.compile(r"([_*[\]()~`>#+\-=|{}.!])")
def markdownv2_escape(s: str) -> str:
    return _MDV2_RE.sub(r"\\\1", s)
```

Pitfalls / gotchas: **any unescaped special char → `400 Bad Request: can't parse entities`.** A single literal `.` in a URL (e.g. `example.com`) breaks the whole message. If your text contains URLs, escape the dots and slashes or prefer HTML.

## entities vs parse_mode

**Prefer the `entities` array over `parse_mode` whenever the text is user-controlled** — it sidesteps parsing entirely and prevents markup injection.

`MessageEntity`: `{type, offset, length}` plus optional `url`, `user`, `language`, `custom_emoji_id`. `type` ∈ `mention`, `hashtag`, `cashtag`, `bot_command`, `url`, `email`, `bold`, `italic`, `underline`, `strikethrough`, `spoiler`, `block_keyword`, `code`, `pre`, `text_link`, `text_mention`.

```python
# Use entities when text is user-controlled — no parse_mode, no injection
text = "hello " + user_input                     # raw, never parsed
await bot.send_message(chat_id, text,
                       entities=[{"type": "bold", "offset": 0, "length": 5}])  # "hello" only
```

- Offsets are UTF-16 code units, not Python string indices. For non-ASCII, compute with `len(text.encode("utf-16-le")) // 2` or build the `text` after escaping.
- When you only need to bold a substring you computed yourself, compute the entity offset on the **final** string, not the raw one.

## Length limits & splitting long messages

- **Text (`sendMessage` / `editMessageText`): 4096 chars.**
- **Caption (media): 1024 chars.** Longer caption → `400 Bad Request`.
- Splitting rules: chunk on **paragraph** (`\n\n`) then **sentence/line** boundary; **never split inside a tag or entity**; truncate with `…`; keep the same `parse_mode` on every chunk.

```python
# Split long text on paragraph/line boundaries, never mid-tag; add ellipsis
def split_into_chunks(text: str, limit: int = 4096) -> list[str]:
    """Split text into <= limit-char chunks on paragraph boundaries.

    A single overlong paragraph is hard-truncated with an ellipsis and the
    remainder continues in the next chunk (no data loss).
    """
    chunks: list[str] = []
    for para in text.split("\n\n"):
        while len(para) > limit:
            chunks.append(para[: limit - 1].rstrip() + "…")
            para = para[limit - 1 :]
        if not para:
            continue
        if chunks and len(chunks[-1]) + 2 + len(para) <= limit:
            chunks[-1] += "\n\n" + para
        else:
            chunks.append(para)
    return chunks
```

```python
# Send many chunks with a tiny guard; respect per-chat rate limits
for i, chunk in enumerate(split_into_chunks(long_text)):
    await bot.send_message(chat_id, chunk, parse_mode="HTML" if i == 0 else None)
    await asyncio.sleep(1.0)        # ~1 msg/s per chat, ~20/min per group
```

Pitfalls / gotchas: **splitting mid-entity/mid-tag → parse error on the second half** (a `<b>` opened in chunk 1 has no `</b>`). Split *before* injecting markup, or rewrap each chunk independently. Never pass a single unsplit 5000-char string to `sendMessage` — it fails with `400 text is too long`.

## Link previews

| Field | Purpose |
|---|---|
| `link_preview_options.is_disabled` | Turn previews off (modern replacement for `link_preview_is_disabled`). |
| `link_preview_options.url` | Explicit URL to preview (when the text URL isn't parseable). |
| `link_preview_options.prefer_small_media` | Prefer compact preview. |
| `link_preview_options.prefer_large_media` | Prefer large preview (legacy: `link_preview_prefer_large_media`). |
| `link_preview_options.show_above_text` | Render preview above the text. |
| `link_preview_is_disabled` | Legacy boolean (still accepted). |

```python
# Disable link previews for chat-style messages (no scraping cost, cleaner UI)
await bot.send_message(chat_id, "Check out https://t.me/example",
                       link_preview_options={"is_disabled": True})
```

Pitfalls / gotchas: an untrusted URL with a preview triggers Telegram-side rendering — disable previews for user-supplied links. On some bots `link_preview_options` requires the `link_preview_is_disabled` legacy flag not to be contradictory.

## Emoji / unicode

- Telegram handles Unicode natively; there is no `entities` requirement for emoji.
- Custom emoji use `<tg-emoji emoji_id="…">` (HTML) or `MessageEntity` type with `custom_emoji_id`.
- **Emoji can contain variation selectors / ZWJ**, which inflate byte length — the 4096 limit counts characters, so a long emoji chain is fine, but measure with `len(text)`, not bytes.

## Pitfalls / gotchas

- **Unbalanced HTML tag** → `400 Bad Request: can't parse entities`. Always close every tag you open; validate with a regex or escape before wrapping.
- **Unescaped char in MarkdownV2** → `400 can't parse entities`. One literal `.` or `!` in a URL breaks everything. Prefer HTML unless you need MarkdownV2 specifically.
- **Splitting mid-entity** → second chunk fails to parse (orphan tag). Split plain text first, then apply markup per chunk.
- **Caption > 1024 chars** → `400 Bad Request`. Truncate captions with `…` and link to a longer post.
- **Text > 4096 chars** → `400 text is too long`. Always chunk before sending.
- **User input passed through with `parse_mode`** → markup injection / formatting breakage (a user typing `<b>` becomes bold, a stray `*` breaks MarkdownV2). Escape with `html.escape(quote=False)` for HTML, or switch to `entities`.
- **`parse_mode` only affects text/caption**, not `reply_markup` JSON — but the JSON must still be valid.
- **`entities` offsets are UTF-16**, so Chinese/Japanese text computed with Python `len()` is off by 2x. Compute offsets on the final encoded string.

## Official references

- https://core.telegram.org/bots/api#parse-mode
- https://core.telegram.org/bots/api#messageentity
- https://core.telegram.org/bots/api#sendmessage
- https://aiogram.dev
- https://docs.python-telegram-bot.org
