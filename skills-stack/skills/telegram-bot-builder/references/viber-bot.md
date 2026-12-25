# Viber Bot API (REST Bot API)

Боты Viber работают через **Viber REST API** (`chatapi.viber.com`). Версия документации — **Viber API Documentation 7.3.0**. Источник: `https://developers.viber.com/docs/api/rest-bot-api/` (статические HTML, проверено вживую).

## Источники (проверено вживую)

- `https://developers.viber.com/docs/api/rest-bot-api/` — «Viber REST API» (все методы, параметры, схемы).
- Важно: **с 05.02.2024 Viber-боты создаются только на коммерческих условиях** — заявка через Rakuten Viber или официальных партнёров.

## Авторизация

- **Authentication token** (он же application key) — выдаётся при создании бота, виден в `More > Settings > Bots > Edit Info > Your app key` (или в Viber Admin Panel).
- Каждый запрос обязан содержать HTTP-заголовок **`X-Viber-Auth-Token: <token>`**. Без него — ошибка `missing_auth_token`.

## Транспорт — Webhook

- `POST https://chatapi.viber.com/pa/set_webhook` — задать вебхук один раз при настройке аккаунта.
- Body: `{"url": "https://my.host.com", "event_types": [...], "send_name": true, "send_photo": true}`.
- `event_types` (опционально; без параметра — все события): **`delivered`**, **`seen`**, **`failed`**, **`subscribed`**, **`unsubscribed`**, **`conversation_started`**, **`message`**.
- **Только HTTPS с сертификатом от доверенного CA** (список Sun Java trusted roots); самоподписанные — не поддерживаются.
- После `set_webhook` Viber присылает callback-проверку: ваш URL должен вернуть **HTTP 200**; ответ должен содержать `"status": 0`. При установке вебхука включается личная переписка 1-на-1 с аккаунтом (удаление вебхука отключает).
- `send_name`/`send_photo` (default `true`) — получать имя/фото пользователя; работают при включённом «Content Personalisation» у пользователя, иначе приходят плейсхолдеры.

## Отправка сообщений

- `POST https://chatapi.viber.com/pa/send_message`.
- Общие параметры: **`receiver`** (уникальный Viber user id, обязателен) и **`type`** (тип сообщения, обязателен).
- Типы: `text`, `picture`, `video`, `file`, `contact`, `location`, `url`, `sticker`, `rich_media`, `keyboard`.
- Ответ: `{"status": 0, "status_message": "ok", "message_token": 5741311803571721087, "chat_hostname": "SN-CHAT-05_", "billing_status": 1}`.
- `billing_status` отражает сессию: 1 — 1:1 сообщение/клавиатура в сессии; 3/4 — free вне сессии; 5 — charged вне сессии.
- При частичной доставке — `failed_list` с `receiver` и `status` (например `status: 6` = «Not subscribed»).

## Rich Media (кнопки/карточки)

- `rich_media` объект: `Type: "rich_media"`, `ButtonsGroupColumns` (напр. 6), `ButtonsGroupRows` (напр. 7), `BgColor: "#FFFFFF"`, `Buttons: [...]`.
- Кнопка: `Columns`, `Rows`, `ActionType`, `ActionBody`, `Text`, `TextSize` (`small`/`medium`/`large`), `TextVAlign`, `TextHAlign`.
- `ActionType`: `open-url`, `reply`, `location-picker`, `share-phone`, ... — **`location-picker` и `share-phone` НЕ поддерживаются для Rich Media**.

## Клавиатуры

- `keyboard` в `send_message` — отправка кастомной клавиатуры: `ButtonsGroupRows`, `ButtonsGroupColumns`, `DefaultHeight`, `BgColor`, `Buttons`; отображается вместо нативной клавиатуры.
- Клавиатуру можно прикрепить к любому типу сообщения.

## Прочее

- `POST /pa/get_account_info` → `{"status":0, "id":"pa:...", "name":"account name", "uri":"accountUri", "icon":"https://..."}`.
- `set_account_info` — обновление данных аккаунта.
- **Нет API для получения всех подписчиков** — сохраняйте `sender.id` (Message callback) / `user.id` (Subscribed callback). Подписка: `subscribed` в `conversation_started`. Первое сообщение делает пользователя подписанным, но **не** генерирует `Subscribed` callback.
- Платформы: iOS/Android Viber ≥ 6.5, desktop ≥ 6.5.3.

## Питфоллы

- Обязательный заголовок `X-Viber-Auth-Token` и HTTPS-сертификат от доверенного CA.
- `set_webhook` требует, чтобы URL отвечал 200 и `"status": 0`.
- Нет списка всех подписчиков — ведите свою базу `sender.id`.
- Боты только на коммерческих условиях с 05.02.2024.
