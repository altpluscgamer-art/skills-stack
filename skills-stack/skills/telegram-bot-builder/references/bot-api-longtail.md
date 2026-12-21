# Bot API long tail (beyond messaging)

What this covers: the Bot API surface a messaging-only skill never touches — **streaming message drafts**, **rich messages**, gifts, stories, suggested posts, invite links, games, Stars subscriptions, boosts, business accounts, managed bots, stickers, reactions, the typing indicator — plus a list of method names that are **absent from the current docs** and must not be coded against. All values verified against `core.telegram.org/bots/api`.

## Table of Contents

- [Streaming message drafts](#streaming-message-drafts)
- [Rich messages](#rich-messages)
- [Typing indicator: sendChatAction](#typing-indicator-sendchataction)
- [Reactions](#reactions)
- [Gifts](#gifts)
- [Stories](#stories)
- [Suggested posts](#suggested-posts)
- [Invite links](#invite-links)
- [Games](#games)
- [Stars subscriptions & boosts](#stars-subscriptions--boosts)
- [Business accounts & managed bots](#business-accounts--managed-bots)
- [Stickers](#stickers)
- [Names to avoid](#names-to-avoid)
- [Pitfalls / gotchas](#pitfalls--gotchas)
- [Official references](#official-references)

## Streaming message drafts

The single most useful long-tail feature for an AI-driven bot: stream partial output while the model generates.

- `sendMessageDraft` streams a partial **text** message. The draft is **ephemeral** and acts as a **30-second preview**; once the output is finalized you **must** call `sendMessage` with the complete message to persist it in the user's chat.
- `draft_id` is required, **non-zero**; sending another draft with the **same** `draft_id` **animates** the change, a different id replaces it without animation.
- `text` is 0-4096 chars after entity parsing; **pass an empty `text` to show a "Thinking…" placeholder**.
- `sendRichMessageDraft` is the rich-message variant: `rich_message` (`InputRichMessage`) is required; **direct upload of new files and explicit upload of files by URL are not supported**.
- `can_stop=True` shows a **stop button**; if the user presses it the bot receives an Update `stopped_message_generation`. `keep_on_stop` controls whether the last draft is kept.

```python
# stream an LLM reply with sendMessageDraft
await bot.send_message_draft(chat_id=user_id, draft_id=1, text="Thinking…")
for chunk in generate():
    await bot.send_message_draft(chat_id=user_id, draft_id=1, text=chunk)  # same id -> animated
await bot.send_message(chat_id=user_id, text=full)                         # finalize: persist
```

## Rich messages

- `sendRichMessage` sends a structured rich message: up to **32768 UTF-8 characters** of text (including custom-emoji alt text and formula source) and up to **50 media attachments** in total.
- Formatting is block-based: `InputRichBlockParagraph`, `InputRichBlockSectionHeading`, `InputRichBlockPreformatted`, `InputRichBlockPullQuotation`, `InputRichBlockCollage`, `InputRichBlockSlideshow`, `InputRichBlockTable`, `InputRichBlockDetails`, `InputRichBlockThinking`, `InputRichBlockExpandableBlockQuotation`.
- If a block carries a media element, the bot needs the right to send that media to the chat. Rich messages are only usable with clients that support them; classic `sendMessage` text stays at 4096.

## Typing indicator: sendChatAction

Use `sendChatAction` when a response will take a noticeable moment, so the user sees "typing…" instead of nothing. The status is set for **5 seconds or less** and is cleared as soon as the bot's message arrives.

```python
await bot.send_chat_action(chat_id, "upload_photo")   # then send the photo
```

Valid `action` values: `typing`, `upload_photo`, `record_video`, `upload_video`, `record_voice`, `upload_voice`, `upload_document`, `choose_sticker`, `find_location`, `record_video_note`, `upload_video_note`.

## Reactions

- `setMessageReaction(chat_id, message_id, reaction=[...], is_big=...)` sets reactions on a message. `reaction` is a list of `ReactionType`; bots can currently set **up to one reaction per message**.
- A custom-emoji reaction is allowed only if it is already on the message or explicitly allowed by chat administrators.
- **Bots cannot use paid reactions.** Some service messages cannot be reacted to.

## Gifts

- `getAvailableGifts()` returns the list of gifts the bot can send. Then `sendGift(user_id=..., gift_id=...)` (or `chat_id=` for a channel; **limited gifts cannot be sent to channel chats**).
- `pay_for_upgrade=True` pays for the gift upgrade from the bot's balance, making the upgrade free for the receiver.
- `text` is **0-128 chars**; only bold/italic/underline/strikethrough/spoiler/custom_emoji/date_time entities are honored.
- Management: `getUserGifts`, `getChatGifts`, `getBusinessAccountGifts`, `transferGift`, `upgradeGift`, `convertGiftToStars`, `getUserProfileAudios`.

## Stories

Stories are posted **on behalf of a managed business account**, not the bot's own chat:

- `postStory(business_connection_id, content, active_period, ...)` requires the **`can_manage_stories`** business bot right. `content` is `InputStoryContent` (photo or video).
- `active_period` must be one of `6*3600`, `12*3600`, `86400`, or `2*86400` seconds.
- `caption` is **0-2048 chars**; `areas` adds clickable `StoryArea`s; `post_to_chat_page=True` keeps the story reachable after it expires.
- `editStory`, `repostStory`, `deleteStory` manage an existing story. (Note: the method is `postStory`, **not** `sendStory`.)

## Suggested posts

Channel-direct-message flows let users receive a "suggested post" and accept or reject it:

- `approveSuggestedPost(chat_id, message_id, send_date=...)` — bot needs the **`can_post_messages`** admin right in the channel.
- `declineSuggestedPost(chat_id, message_id, comment=...)` — bot needs the **`can_manage_direct_messages`** admin right.
- `send_date`, if given, must be no more than **2678400 seconds (30 days)** in the future.

## Invite links

- `createChatInviteLink(chat_id, ...)` — bot must be an admin with the right to invite members. `name` is **0-32 chars**; `member_limit` is **1-99999**; `creates_join_request=True` makes joiners wait for approval and **then `member_limit` cannot be specified**.
- `editChatInviteLink`, `revokeChatInviteLink` manage non-primary links; `createChatSubscriptionInviteLink` / `editChatSubscriptionInviteLink` create paid-subscription links.

## Games

- `sendGame(chat_id, game_short_name, ...)` sends a game; `game_short_name` is registered via **@BotFather**. Games **cannot be sent to channel direct-message chats or channel chats**.
- `setGameScore` / `getGameHighScores` manage scores. (There is no `answerGameQuery` method.)

## Stars subscriptions & boosts

- `editUserStarSubscription(user_id, telegram_payment_charge_id, is_canceled)` cancels or re-enables **extension** of a subscription paid in Stars. `is_canceled=True` requires the subscription be active to the end of the current period; `False` re-enables a bot-canceled one.
- Boosts: `getUserChatBoosts(chat_id, user_id)` reads a user's boosts in a chat. (Use `getUserChatBoosts`, **not** `getMyBoosts`.)

## Business accounts & managed bots

- `getBusinessConnection(business_connection_id)` → `BusinessConnection`; use it to act on behalf of a business account.
- Business-account settings: `setBusinessAccountName`, `setBusinessAccountBio`, `setBusinessAccountUsername`, `setBusinessAccountProfilePhoto`, `setBusinessAccountGiftSettings`.
- Stars/balance: `transferBusinessAccountStars`, `getBusinessAccountStarBalance`; messages: `deleteBusinessMessages`, `readBusinessMessage`, `deleteBusinessAccountGift`.
- **Managed bots**: `getManagedBotToken(user_id)`, `replaceManagedBotToken(user_id)`, `getManagedBotAccessSettings(user_id)` let a manager read/rotate a managed bot's token.

## Stickers

`getStickerSet`, `uploadStickerFile`, `createNewStickerSet`, `addStickerToSet`, `replaceStickerInSet`, `deleteStickerFromSet`, `deleteStickerSet`, `setStickerEmojiList`, `setStickerKeywords`, `setStickerMaskPosition`, `setStickerSetThumbnail`, `setStickerSetTitle`, `setChatStickerSet`, `deleteChatStickerSet`, `getForumTopicIconStickers`, `getCustomEmojiStickers`. Upload files with the same `multipart/form-data` rules as other uploads.

## Names to avoid

These names appear in older references and tutorials but are **not in the current Bot API** — do not code against them:

- `streamMessage` (use `sendMessageDraft` / `sendRichMessageDraft`)
- `sendStory` (use `postStory`)
- `getMyBoosts` (use `getUserChatBoosts`)
- `getStarTransaction` (use `getUserChatBoosts` / transaction objects)
- `answerGameQuery` (no such method)
- `requestPassportData` / `retrievePassportFile` / `refusePassportData` (the passport **types** like `PassportData`, `PassportFile`, `EncryptedPassportElement` and `setPassportDataErrors` exist; the request methods do not appear in the current method list)

## Pitfalls / gotchas

- **Streaming a draft and forgetting `sendMessage`.** The draft vanishes after ~30 s; always finalize.
- **Reusing a `draft_id` across two independent generations.** Same id animates, so two parallel streams collide; use a unique id per generation.
- **Rich message sent to a client that does not support it** — falls back or errors; gate on client support.
- **`sendChatAction` without a follow-up message.** The typing status clears on the next message or after ~5 s; don't rely on it as a long-lived spinner.
- **`postStory` without `can_manage_stories`** — returns an error; stories need a business connection, not a plain bot.
- **Sending a limited gift to a channel chat** — fails; send limited gifts to users only.
- **`member_limit` together with `creates_join_request=True`** — rejected by the API.
- **Using a name from "Names to avoid"** — 404/`method not found` at runtime even though the client accepts it.

## Official references

- core.telegram.org/bots/api (methods listed above, "available-methods" section)
- core.telegram.org/bots/api-changelog (streaming drafts, rich messages, gifts, stories)