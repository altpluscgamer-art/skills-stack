# MAX Bot API (мессенджер MAX)

Платформа ботов мессенджера MAX (российский мессенджер, экосистема платформы «Госуслуги»-ориентированных коммуникаций). Официальный портал разработчиков — `dev.max.ru`.

> **Важно**: ботов в MAX создают только от лица **верифицированного профиля** — юрлицо / ИП / самозанятый, резидент РФ. Создаётся в интерфейсе MAX для партнёров (чат-боты), пользователи получают доступ к боту после модерации.

## Источники (проверено вживую)

- `https://dev.max.ru/docs-api` — «MAX Bot API: методы и события» (сводный справочник API).
- `https://dev.max.ru/docs/chatbots/bots-coding/prepare` — «Подготовка к разработке ботов» (требования к аккаунту, библиотеки).
- Официальные библиотеки: **JavaScript** и **Golang** (GitHub), плюс OpenAPI-спецификация.

## Авторизация

- Токен: из кабинета платформы MAX для партнёров → **Чат-боты → ⋮ → Настройки**.
- Передаётся в **HTTP-заголовке `Authorization: <access_token>`** (передача токена query-параметром — устаревший вариант).
- Базовый URL: `https://platform-api2.max.ru/` (порт от `platform-api.max.ru`; требуется доверенный сертификат Минцифры).
- Коды ответа: `200`, `400`, `401`, `404`, `405`, `429`, `503`. Тело ошибки: `{"success": false, "code": "not.found", "message": "..."}` либо `{code, message}`.
- Rate limit: **30 запросов/с** на `platform-api2.max.ru`.

## Транспорт

- **Webhook**: `POST /subscriptions` (подписка/отписка/список). С **25 мая 2026** HTTP-вебхуки и самоподписанные сертификаты **не поддерживаются** — только HTTPS с сертификатом от доверенного CA.
- **Long Polling**: `GET /subscriptions` (получение обновлений). Ограничен по частоте и **не предназначен для продакшена**. Webhook и Long Polling нельзя включать одновременно.

## Отправка сообщений

- `POST /messages` — отправить сообщение (тело `NewMessageBody`). Есть `PUT /messages` (редактирование), `DELETE /messages` (удаление), `GET /messages` (список), `GET /messages/{id}` (получить).
- `POST /upload` — загрузка медиа (для вложений).
- Ответ на callback-кнопку: `POST /messages/callback` (ответ на callback).

## Входящие события

- `Update`-объект приходит на вебхук или из Long Polling. Среди `update_types` — событие **`bot_started`** (пользователь запустил бота через deep link).
- Методы `subscriptions` (вебхук/long polling) и типы `Update`, `Message`, `CommentMessage`, `NewMessageBody`, `NewCommentBody`, `ScheduledMessage`, `NewScheduledMessageBody`.

## Объекты и методы

- **`bots`**: `GET /me` (инфо о боте: `user_id`, `first_name`, `name`, `username`, `is_bot`, `last_activity_time`), `PATCH` (команды).
- **`chats`**: `GET/PATCH` инфо, `POST` действие бота, `pin`/`unpin`, `membership`, `admins`, `participants`, удаление бота из чата. **`GET /chats` устарел с июня 2026** — список чатов через `POST /subscriptions`. `POST /chats/{chatId}/members` ограничен с 9 сентября 2026.
- **`messages`**: отправка/правка/удаление/получение, `GET /messages/{id}/video` (видео), callback-ответ.
- **`comments`**: `GET/POST/PUT/DEL`, получение по ID.
- **`scheduled-messages`**: `GET/POST/PUT/DEL`, получение по ID.

## Deep links

`https://max.ru/<botName>?start=<payload>` — payload **≤ 128 символов**. При переходе приходит событие `bot_started`.

## Права бота (bot admin rights)

`read_all_messages`, `write`, `edit`, `delete`, `pin_message`, `change_chat_info`, `add_remove_members`, `add_admins`, `edit_link`, `can_call`, `view_stats`. Минимальный набор для работы: **`read_all_messages` + `write`**.

- Первый бот-админ добавляется в чат только через интерфейс мессенджера; далее — `POST /chats/{chatId}/members/admins`.
- Нельзя добавить бота в личный диалог с пользователем.

## Официальная документация и библиотеки

- Документация: `dev.max.ru/docs-api`, `dev.max.ru/docs/chatbots/...`.
- Библиотеки: официальные **JS** и **Golang** (GitHub), OpenAPI YAML-спецификация.
- Существует **официальный MAX Messenger Agent Skill** для AI-агентов — готовый skill для сборки MAX-ботов (см. `dev.max.ru/docs/chatbots`).

## Питфоллы

- Требуется верифицированный профиль (юрлицо/ИП/самозанятый, резидент РФ) и модерация бота.
- Long Polling не для продакшена; webhook и long polling взаимоисключающие.
- Самоподписанные сертификаты не поддерживаются с 25 мая 2026.
