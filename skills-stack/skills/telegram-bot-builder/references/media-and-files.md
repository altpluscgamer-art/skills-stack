# Media, files & uploads

What this covers: sending every media type (photo, video, document, audio, animation, sticker, voice, video note, media group), how to pass a file as URL / file_id / multipart upload, uploading from disk, captions and spoilers, receiving and downloading files, and the size limits that govern each path.

## Table of Contents

- [Sending media by type](#sending-media-by-type)
- [Passing a file: URL / file_id / upload](#passing-a-file--url--file_id--upload)
- [Uploading from disk](#uploading-from-disk)
- [Captions, parse_mode & spoilers](#captions-parse_mode--spoilers)
- [Media groups](#media-groups)
- [Receiving & downloading files](#receiving--downloading-files)
- [Stickers](#stickers)
- [voice vs audio](#voice-vs-audio)
- [forwardMessage vs copyMessage](#forwardmessage-vs-copymessage)
- [Albums (media_group_id)](#albums-media_group_id)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Sending media by type

Each type has its own send method. `sendPhoto` and `sendVideo` are the most common; `sendDocument` for any file; `sendAudio`, `sendAnimation`, `sendSticker`, `sendVoice`, `sendVideoNote` for the rest.

```python
# aiogram 3.x
from aiogram import Bot
from aiogram.types import FSInputFile

bot = Bot(token=TOKEN)
await bot.send_photo(chat_id, photo="https://example.com/pic.jpg")
await bot.send_video(chat_id, video=file_id, caption="Clip")
await bot.send_document(chat_id, document=FSInputFile("report.pdf", filename="report.pdf"))
await bot.send_audio(chat_id, audio=FSInputFile("song.mp3"), title="Track")
await bot.send_animation(chat_id, animation="https://example.com/anim.gif")
await bot.send_sticker(chat_id, sticker=sticker_file_id)
await bot.send_voice(chat_id, voice=FSInputFile("note.ogg"))
await bot.send_video_note(chat_id, video_note=FSInputFile("round.mp4"), length=240)
```

```python
# PTB (python-telegram-bot v20+)
from telegram import Bot, InputFile

bot = Bot(token=TOKEN)
await bot.send_photo(chat_id, photo=open("pic.jpg", "rb"))
await bot.send_document(chat_id, document=InputFile(open("report.pdf", "rb"), filename="report.pdf"))
await bot.send_animation(chat_id, animation="https://example.com/anim.gif")
```

**Size limits (verified):** file by URL — max **5 MB** for photos, **20 MB** for other types. File as multipart upload — max **10 MB** for photos, **50 MB** for other files. Exceeding these returns `400`.

## Passing a file: URL / file_id / upload

Every media parameter accepts one of: an **HTTP/HTTPS URL** (Telegram fetches it server-side), a **`file_id`** (already on Telegram servers, works anywhere, reusable), a **`file_unique_id`** (stable across bots but NOT usable to send — only for identification/caching), or an **upload** (local file sent as multipart).

```python
# URL — Telegram downloads it; subject to the 5MB/20MB URL limits
await bot.send_photo(chat_id, photo="https://example.com/x.jpg")
# file_id — no re-upload, no size re-check, fastest
await bot.send_document(chat_id, document=file_id)
# upload from disk — subject to 10MB/50MB limits
await bot.send_photo(chat_id, photo=FSInputFile("local.jpg"))
```

Rule of thumb: if you have a `file_id`, use it. Only fall back to URL/upload when the file never existed on Telegram.

## Uploading from disk

Open the file in binary mode, supply a filename (or it defaults to the local name) and optional content-type. aiogram's `FSInputFile` reads in chunks; PTB uses `InputFile`. For large files, prefer the upload path only when the file is ≤ the upload limit.

```python
# aiogram — FSInputFile wraps a path, streams in chunks, lets you set filename/content_type
from aiogram.types import FSInputFile
doc = FSInputFile("invoice.pdf", filename="invoice.pdf")
# optional: doc.content_type = "application/pdf"
await bot.send_document(chat_id, document=doc)
```

```python
# PTB — InputFile accepts a binary file object
from telegram import InputFile
with open("invoice.pdf", "rb") as f:
    await bot.send_document(chat_id, document=InputFile(f, filename="invoice.pdf"))
```

## Captions, parse_mode & spoilers

Captions accept `caption` + `parse_mode` (HTML / MarkdownV2). Photo captions are **1024 chars max**. Media can be spoiler-tagged: `has_spoiler` on `sendPhoto`, `has_media_spoiler` on media-group items. Video/audio/animation accept a `thumbnail` (another file) — pass a small JPEG as a thumbnail for a nicer preview.

```python
# caption + parse_mode + spoiler + thumbnail
await bot.send_photo(chat_id, photo=file_id,
                     caption="<b>Hello</b>", parse_mode="HTML",
                     has_spoiler=True)
await bot.send_video(chat_id, video=file_id, thumbnail=thumb_file_id,
                     caption="With thumb")
```

## Media groups

`sendMediaGroup` sends **2–10** items as one album. All items share **one caption** (put it on the first item). Documents/audio can **only be grouped with items of the same type** (e.g. 2 documents, or 2 audio) — photos and videos may be mixed freely with each other.

```python
# aiogram — mixed photos+videos OK; documents/audio must be homogeneous
from aiogram.types import InputMediaPhoto, InputMediaVideo
media = [
    InputMediaPhoto(media="https://example.com/a.jpg", caption="Album", parse_mode="HTML"),
    InputMediaPhoto(media=file_id_b),
    InputMediaVideo(media=file_id_c),
]
await bot.send_media_group(chat_id, media=media)
```

```python
# PTB
from telegram import InputMediaPhoto, InputMediaVideo
media = [InputMediaPhoto("https://example.com/a.jpg", caption="Album"),
         InputMediaVideo(file_id_c)]
await bot.send_media_group(chat_id, media=media)
```

## Receiving & downloading files

When a user sends a photo, Telegram sends **several sizes** in `message.photo` (a list). Always take the **largest** variant (`message.photo[-1].file_id`) for best quality, or pick by width. `message.document` / `message.video` / `message.audio` / `message.animation` / `message.sticker` / `message.voice` / `message.video_note` carry the single file.

```python
# aiogram — largest photo variant, then download
from aiogram.types import Message
async def on_photo(msg: Message, bot: Bot):
    photo = msg.photo[-1]                       # largest variant
    file = await bot.get_file(photo.file_id)    # file_path valid if <=20MB
    await bot.download_file(file.file_path, destination=f"photos/{photo.file_id}.jpg")
```

`getFile` returns a `file_path` that is **only usable directly for files ≤ 20 MB**. Larger files must be fetched **by URL**: `https://api.telegram.org/file/bot<TOKEN>/<file_path>` (and the path may 404 for very large files). Download with the client method where possible.

```python
# PTB — File.download() handles the <=20MB local case
file = await bot.get_file(message.document.file_id)
await file.download_to_drive("out.pdf")
# For >20MB, request the URL form instead of the local path
```

## Stickers

Stickers are 512×512 PNG/WebP (static) or TGS (animated) / WEBM (video). Send with `sendSticker`. Manage a user's pack with `setStickerSetTitle` / `setStickerSetThumbnail` / `uploadStickerFile`; the set name must end in `_by_<botusername>`.

```python
# aiogram — set a sticker set thumbnail
await bot.set_sticker_set_title(sticker_set_name, title="My pack")
```

## voice vs audio

**`voice`** = a voice message (OGG/Opus, usually from the recorder, has `duration`, no title/artist). **`audio`** = a music file (MP3/M4A, supports `title`, `performer`, `duration`, and `thumbnail`). Pick the type by intent; sending an MP3 as `voice` forces OGG semantics and drops metadata.

```python
# audio carries metadata; voice is a plain recording
await bot.send_audio(chat_id, audio=mp3_id, title="Song", performer="Artist")
await bot.send_voice(chat_id, voice=ogg_id)
```

## forwardMessage vs copyMessage

`forwardMessage` keeps the **"forwarded from"** attribution (user/chat name + date). `copyMessage` copies the content **without** the forwarded-from signature and lets you edit the caption. Use `copyMessage` when you re-share content into a channel/group and don't want to leak the original sender.

```python
# forward keeps attribution; copy drops it
await bot.forward_message(chat_id=channel_id, from_chat_id=user_id, message_id=mid)
await bot.copy_message(chat_id=channel_id, from_chat_id=user_id, message_id=mid,
                       caption="Reposted")
```

## Albums (media_group_id)

Messages sent together as a media group share the same **`media_group_id`**. If you buffer handlers by this id (with a short timer), you can treat an album as one unit instead of reacting to each item.

```python
# group incoming media by media_group_id
group_id = msg.media_group_id
```

## Pitfalls / gotchas

- **Inaccessible URL** → `400` (Telegram can't fetch it); test the URL is publicly reachable before sending.
- **Upload > 50 MB (or > 10 MB photo)** → `400`. Re-encode/compress, or use a `file_id` if the file already exists.
- **Wrong `file_id` type** — a photo `file_id` sent to `sendDocument` (or vice-versa) fails; file_ids are type-specific.
- **Assuming the local path exists for > 20 MB files** — `getFile`'s `file_path` is only reliably downloadable ≤ 20 MB; larger files need the URL form.
- **Mixed media-group types** — documents/audio grouped with photos/videos is rejected (homogeneous requirement).
- **Caption > 1024 chars** → `400`. Keep captions short, or split.
- **Album without `media_group_id`** on single-item sends — only actual multi-item groups carry it.
- Forgetting `filename` on `sendDocument` uploads yields an untitled file; set it explicitly.

## Official references

- [Telegram Bot API — sendPhoto / sendVideo / sendDocument / sendMediaGroup / getFile](https://core.telegram.org/bots/api)
- [Bots FAQ — file limits & media](https://core.telegram.org/bots/faq)
- [aiogram docs — sending files](https://docs.aiogram.dev/)
- [python-telegram-bot docs — InputFile / MediaGroup](https://docs.python-telegram-bot.org/)
