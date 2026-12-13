# Groups, supergroups, admin & rights

What this covers: Telegram chat types and where a bot works best, `privacy_mode` and BotFather `/setprivacy`, `my_chat_member` / `chat_member` updates for tracking join/leave, administrator rights (`can_send_*`, `can_restrict_members`, etc.), ban/unban/restrict and permissions objects, `getChatMember` statuses and admin checks, `deleteMessage` constraints, forum/topic threads, and chat join requests. Written for an agent that already knows Python and Telegram basics.

## Table of Contents

- [Chat types](#chat-types)
- [privacy_mode](#privacy_mode)
- [Chat member updates](#chat-member-updates)
- [Administrator rights](#administrator-rights)
- [Ban / unban / restrict](#ban--unban--restrict)
- [getChatMember statuses](#getchatmember-statuses)
- [deleteMessage constraints](#deletemessage-constraints)
- [Forum / topic threads](#forum--topic-threads)
- [Join requests](#join-requests)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Chat types

- **private**: direct 1:1 with a user. Best for onboarding, forms, FSM flows, personal dashboards.
- **group**: legacy basic group — **no** admin bot rights beyond a basic set, deprecated for new bots. Avoid.
- **supergroup**: modern group with full admin rights, pinned messages, topics, join requests. **The best place to run a group bot.**
- **channel**: broadcast target; bots can post and moderate but not chat like a user. Use `sendMessage`/`editMessageText` with a `channel` chat id (negative, e.g. `-1001234567890`).
- Detect via `message.chat.type` / `ChatType` enum; `ChatTypeFilter([ChatType.SUPERGROUP])` in aiogram.

## privacy_mode

- `privacy_mode` defaults to **True** for groups: the bot receives **only** commands (`/x`), mentions (`@bot`), replies to the bot's messages, service messages, and media it was explicitly pointed at. All other messages are invisible to the bot.
- Turn it **off** to receive every message: talk to **@BotFather** → `/setprivacy` → select the bot → `Disable`. This makes the bot a full group participant and lets it moderate all messages.
- Privacy mode only affects **groups/supergroups**, not private chats. Private chats always deliver all messages.
- `getMyDefaultAdministratorRights` / `setMyDefaultAdministratorRights` set default admin rights applied when a user promotes the bot, independent of privacy mode.
- For a moderation bot you almost always need privacy off + admin rights. For a command-only helper bot, keep privacy on.

## Chat member updates

```python
# handlers/chat_member.py: react to bot being added/kicked
from aiogram import Router
from aiogram.filters.chat_member_updated import ChatMemberUpdatedFilter, KICKED, LEFT, MEMBER, JOIN_TRANSITION
from aiogram.types import ChatMemberUpdated

router = Router(name="chat_member")

@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=JOIN_TRANSITION))
async def bot_joined(event: ChatMemberUpdated) -> None:
    await event.answer(f"Thanks for adding me to {event.chat.title}!")

@router.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=KICKED))
async def bot_kicked(event: ChatMemberUpdated) -> None:
    await event.answer("I was removed. Bye!")
```

- `my_chat_member` fires when **the bot's own** membership changes (added, kicked, promoted, restricted) — this is how you know you were added to a group.
- `chat_member` fires when **any user** in the chat changes status (join, leave, promoted, banned) — requires the bot to have admin rights or privacy off.
- `ChatMemberUpdatedFilter(member_status_changed=JOIN_TRANSITION)` matches add/join; `KICKED`, `LEFT`, `MEMBER` etc. are exported from `aiogram.filters.chat_member_updated`.
- Must pass `allowed_updates=["my_chat_member", "chat_member"]` to `start_polling`/`setWebhook`, or these updates never arrive.

## Administrator rights

| Right | Purpose |
|---|---|
| `can_send_messages` | send regular text/commands |
| `can_send_media_messages` | send photos/videos/documents |
| `can_send_other_messages` | send stickers, animations, voice notes, video notes |
| `can_send_polls` | send polls/quizzes |
| `can_send_audios` / `can_send_videos` / `can_send_documents` / `can_send_photos` | per-media send rights (Bot API 7.0+) |
| `can_send_voice_notes` / `can_send_animations` / `can_send_paid_media` | other media send rights |
| `can_add_web_page_previews` | send link previews |
| `can_manage_chat` | pin, edit, delete, manage topics |
| `can_restrict_members` | ban/restrict/unban users |
| `can_delete_messages` | delete other users' messages |
| `can_promote_members` | promote/demote admins |

- The `can_send_*` rights are set per-chat on the bot's `ChatMember.administrator` entry. A bot **without** them silently fails with `403 Forbidden` (in aiogram: `TelegramForbiddenError`) on the corresponding action.
- A bot can send messages only if **either** the chat is not restricted **or** the bot has `can_send_messages`. If the chat has a "slow mode" or a permission restriction, the bot needs the matching `can_send_*` right.

## Ban / unban / restrict

```python
# handlers/moderation.py: ban, restrict, unban
from aiogram import Router
from aiogram.types import Message, ChatPermissions

router = Router(name="moderation")

@router.message(Command("ban"))
async def ban_user(message: Message) -> None:
    target = message.reply_to_message.from_user.id if message.reply_to_message else message.from_user.id
    await message.chat.ban(user_id=target)                    # banChatMember
    await message.answer("User banned.")

@router.message(Command("mute"))
async def mute_user(message: Message) -> None:
    target = message.reply_to_message.from_user.id if message.reply_to_message else message.from_user.id
    # restrictChatMember with a ChatPermissions object
    await message.chat.restrict(user_id=target, permissions=ChatPermissions(can_send_messages=False))
    await message.answer("User muted.")

@router.message(Command("unban"))
async def unban_user(message: Message) -> None:
    target = message.reply_to_message.from_user.id if message.reply_to_message else message.from_user.id
    await message.chat.unban(user_id=target)                  # unbanChatMember
    await message.answer("User unbanned.")
```

- `banChatMember(chat_id, user_id)` — ban; `unbanChatMember(chat_id, user_id)` — unban (must be admin with `can_restrict_members`).
- `restrictChatMember(chat_id, user_id, permissions=ChatPermissions(...))` — apply a permission set; passing `ChatPermissions(can_send_messages=False)` is the classic mute. To unmute, pass `ChatPermissions()` (all enabled) or re-permit.
- `ChatPermissions` fields map to the `can_send_*` rights; use `ChatPermissions(can_send_messages=True, can_send_other_messages=True)` etc.
- `banChatSenderChat` bans a linked channel in the group; `leaveChat` makes the bot leave a chat.
- All ban/restrict ops require the bot to be an admin with `can_restrict_members`, and the target must not be a higher-ranked admin.

## getChatMember statuses

- `getChatMember(chat_id, user_id)` returns a `ChatMember` object whose `.status` is one of: `creator`, `administrator`, `member`, `restricted`, `left`, `kicked`.
- `creator` = the group owner; `administrator` = promoted admin; `member` = normal; `restricted` = muted/can't send; `left`/`kicked` = not in chat.
- Admin check: `status in {"creator", "administrator"}`. For the bot itself use the same on `getChatMember(chat.id, bot.id)`.

```python
# filters/is_admin.py: per-message admin check via getChatMember
from aiogram.types import Message

async def is_admin(message: Message) -> bool:
    if message.chat.type in ("private",): return True
    member = await message.bot.get_chat_member(message.chat.id, message.from_user.id)
    return member.status in {"creator", "administrator"}
```

- `ChatMemberAdministrator` has `.custom_title`, `.can_delete_messages`, etc. — useful for precise right checks.
- Cache the result (e.g. 60s) to avoid a `getChatMember` call per message in busy groups.

## deleteMessage constraints

- `deleteMessage(chat_id, message_id)` — requires the bot to be admin with `can_delete_messages`, **or** the bot to be the sender, **or** the user to be the sender (if the bot is deleting its own or the user's message).
- Messages older than **48 hours** cannot be deleted — a bot (even an admin) gets `TelegramBadRequest` (`message to delete not found` / `can't delete`). Store your own message ids if you may need to clean up later.
- A bot cannot delete **another administrator's** messages (unless it is a higher-ranked admin in some cases — generally it cannot delete admin messages it did not send).
- Delete by id from `callback_query.message.message_id`, or from `message.reply_to_message.message_id`. Keep the id in `state.update_data` if you need it later.

## Forum / topic threads

- Supergroups can be forums: messages are sent in threads. Use `message_thread_id` to target a specific topic.
- `createForumTopic(chat_id, name, icon_color=..., icon_custom_emoji_id=...)` creates a topic; `sendMessage(chat_id, text, message_thread_id=123)` posts into it.
- `message_thread_id` comes from `callback_query.message.message_thread_id` / `message.message_thread_id` for the current topic.
- `ChatPermissions` and `getChatMember` work within a topic when `message_thread_id` is supplied.
- Topic icons are set by `icon_color` (one of the named colors) or `icon_custom_emoji_id` (a custom emoji id). Use `BotCommand`/`setMyCommands` normally; forum-specific commands can be scoped per topic.

## Join requests

```python
# handlers/join_request.py: approve/decline join requests
from aiogram import Router
from aiogram.types import ChatJoinRequest, InlineKeyboardMarkup, InlineKeyboardButton

router = Router(name="join_request")

@router.chat_join_request()
async def handle_join(event: ChatJoinRequest) -> None:
    await event.bot.approve_chat_join_request(event.chat.id, event.from_user.id)   # or decline_chat_join_request
```

- Join requests arrive as a `chat_join_request` update — enabled only if the bot is admin with `can_invite_users` and the chat's join request feature is on.
- `approveChatJoinRequest(chat_id, user_id)` / `declineChatJoinRequest(chat_id, user_id)` accept/reject. Optionally show an inline keyboard first and approve on callback.
- `setChatPermissions` sets a default permission set applied to new members.
- Must pass `allowed_updates=["chat_join_request"]` to receive the update.

## Pitfalls / gotchas

- **Bot without admin rights silently fails (403) on delete/ban.** The bot is not an admin or lacks `can_restrict_members`/`can_delete_messages`, so the API call raises `TelegramForbiddenError`. Promote the bot and grant the right, or catch the error and tell the user.
- **`privacy_mode` on hides non-command messages.** A moderation bot that relies on reading every message gets nothing unless `/setprivacy` is `Disable` and `allowed_updates` includes the needed types.
- **Trying to delete a message >48h old → error.** `TelegramBadRequest` (`message to delete not found`). Store ids, never assume a message is still deletable.
- **Sending to a group without `can_send_*` → 403.** The chat is restricted or the bot lacks the matching send right. Check `getChatMember` or `getChat` before sending.
- **`reply_to_message` of another admin.** You cannot delete/ban a message or user that is a higher-ranked admin — you get a 403 or the action no-ops. Check target status first.
- **Missing `allowed_updates`.** Without listing `my_chat_member`, `chat_member`, `chat_join_request` in `start_polling`/`setWebhook`, those updates never reach the bot — membership tracking silently does nothing.
- **Banning without `can_restrict_members`** raises `TelegramForbiddenError`; ensure the bot is promoted before using moderation commands.

## Official references

- core.telegram.org/bots/api
- docs.aiogram.dev
- aiogram.dev
