# WhatsApp Cloud API (Meta Business Messaging)

Боты для WhatsApp строятся на **WhatsApp Business Platform** через Meta Graph API. Документация отдаётся в формате markdown: `developers.facebook.com/documentation/business-messaging/whatsapp/...` (старый путь `developers.facebook.com/docs/whatsapp/cloud-api/...` редиректит туда).

## Источники (проверено вживую)

- Message API reference: `https://developers.facebook.com/documentation/business-messaging/whatsapp/reference/whatsapp-business-phone-number/message-api`
- Webhooks overview: `https://developers.facebook.com/documentation/business-messaging/whatsapp/webhooks/overview`
- Setup: `.../whatsapp/webhooks/create-webhook-endpoint`, тестовый webhook/echo-бот: `.../whatsapp/webhooks/set-up-whatsapp-echo-bot`

## Авторизация

- Заголовки: **`Authorization: Bearer <access token>`** (обязательно) и **`Content-Type`** (`application/json`, `application/x-www-form-urlencoded` или `multipart/form-data`).
- Для прямых разработчиков — **system user token**; нужны разрешения **`whatsapp_business_messaging`** (webhooks `messages`, `calls`) и **`whatsapp_business_management`** (остальные webhooks). Для партнёров — advanced access через App Review.
- Настроеняется в App Dashboard → **WhatsApp → Configuration** (или Use cases → Customize → Configuration) — там же подписка на поля вебхука.

## Отправка сообщений

Base URL: **`https://graph.facebook.com`**, endpoint **`POST /{Version}/{Phone-Number-ID}/messages`**.

Общие свойства (`BaseMessageProperties`):

| Поле | Тип | Обязательно |
|---|---|---|
| `messaging_product` | string (`"whatsapp"`) | ✓ |
| `recipient_type` | `individual` \| `group` | ✓ |
| `to` | номер получателя / `group-id` | ✓ |
| `type` | тип сообщения | ✓ |
| `context` | `{message_id}` — ответ на сообщение | — |

Типы сообщений: `text`, `audio`, `video`, `document`, `image`, `location`, `sticker`, `reaction`, `interactive`.

### Interactive (кнопки, списки, каталоги)

`InteractiveObject`: `type` ∈ **`button` | `call_permission_request` | `catalog_message` | `list` | `product` | `product_list` | `flow`** (обязательно), `header`, `body`, `footer`, `action` (обязательно).
`HeaderObject`: `type` ∈ `text` | `video` | `image` | `document` (+ `text`, `sub_text`), эмодзи поддерживаются, **markdown — нет**. `MediaObject`: требуется `id` или `link`.
В справочнике Message API задокументированы сценарии: reply buttons, list messages, reply-to-*, template text/media/interactive, flows (draft/published), typing indicator и read receipt.

## Входящие события (webhook)

Поле вебхука `messages`. Структура:

```json
{
  "object": "whatsapp_business_account",
  "entry": [{
    "id": "102290129340398",
    "changes": [{
      "value": {
        "messaging_product": "whatsapp",
        "metadata": { "display_phone_number": "15550783881", "phone_number_id": "106540352242922" },
        "contacts": [{ "profile": { "name": "Sheena Nelson" }, "wa_id": "16505551234", "user_id": "US.13491208655302741918" }],
        "messages": [{
          "from": "16505551234", "from_user_id": "US.13491208655302741918",
          "id": "wamid.HBgL...", "timestamp": "1749416383",
          "type": "text", "text": { "body": "Does it come in another color?" }
        }]
      },
      "field": "messages"
    }]
  }]
}
```

**BSUID** (business-scoped user ID): если пользователь завёл username, поля `wa_id`/`from` могут отсутствовать — идентифицировать пользователя по `user_id` / `from_user_id`.

Другие поля вебхука: `account_alerts` (ограничения сообщений, бизнес-профиль, OBA), `calls` и т.д.

## Ограничения

- Messaging limits номера: описаны в `.../whatsapp/messaging-limits`, уведомления приходят полем `account_alerts`.
- Free-form / utility / marketing шаблонные сообщения различаются — см. reference Message API (шаблонные сообщения требуют утверждённых templates).

## Питфоллы

- `Authorization` и `Content-Type` обязательны; без Bearer-токена запрос отклоняется.
- `recipient_type: "group"` требует `to` = `group-id`, а не номер.
- Для ответов на конкретное сообщение — `context.message_id`.
- Не путайте `wa_id` (номер) и BSUID (`user_id`) — надёжный ключ — BSUID.
