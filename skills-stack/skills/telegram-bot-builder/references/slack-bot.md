# Slack Bot API (Slack Apps / Bolt)

Слэк-боты — это **Slack Apps** с Bot User OAuth Token (`xoxb-...`). Официальный фреймворк — **Bolt** (JS и Python). Документация: `api.slack.com` / `docs.slack.dev`.

## Источники (проверено вживую)

- bolt-js: `https://github.com/slackapi/bolt-js` (README + docs `docs.slack.dev/tools/bolt-js`).
- Официальные API: `docs.slack.dev/apis/events-api`, `docs.slack.dev/interactivity/*`, `docs.slack.dev/reference/methods/chat.postMessage`.

## Авторизация

- Приложение создаётся в **api.slack.com/apps**; боту выдаётся **Bot User OAuth Token** (`SLACK_BOT_TOKEN`, `xoxb-...`) и **Signing Secret** (`SLACK_SIGNING_SECRET`).
- В Bolt: `new App({ signingSecret, token })`.

## Транспорт — Events API (вебхук)

- Request URL **обязан** иметь путь **`/slack/events`**: `https://my-slack-app.example.com/slack/events`. Иначе входящие запросы не обрабатываются.
- `app.start(PORT)` запускает HTTP-сервер. Альтернатива — Socket Mode (WebSocket).

## Отправка сообщений

- `say(...)` в обработчике — отправка в канал события; `say` принимает строку (простой текст) или объект с **blocks** (Block Kit). Возвращает `chat.postMessage` response.
- `respond(...)` — ответ через `response_url` (для actions/shortcuts/view/slash-commands).
- `client` — Web API client с токеном события; например `client.chat.postMessage`.

## Слушатели (listeners)

```js
app.action(actionId, fn);                 // Block Kit элементы (кнопки, меню)
app.action({ callback_id }, fn);          // dialog submit
app.command(commandName, fn);             // slash-команды
app.event(eventType, fn);                 // события Events API (app_mention, message, ...)
app.function(callbackId, fn);             // кастомный шаг workflow
app.message([pattern ,] fn);              // только message-события (строка или RegExp)
app.options(actionId, fn);                // options-запросы select-меню
app.shortcut(callbackId, fn);             // глобальные/сообщений шорткаты
app.view(callbackId, fn);                 // view_submission (модалки)
```

## Аргументы слушателей

| Аргумент | Назначение |
|---|---|
| `payload` | содержимое события (плюс алиасы `message`/`event`/`action`/`shortcut`/`view`/`command`/`options`) |
| `say` | отправить в канал события (только если есть `channel_id`) |
| `ack` | **обязательно вызвать** для actions/shortcuts/view/slash-command/options — подтверждение приёма |
| `client` | Web API client |
| `respond` | ответ через `response_url` |
| `context` | контекст события (например `botId`) |
| `body` | весь body запроса (надмножество `payload`) |
| `complete` / `fail` | сигнал успеха/провала кастомного шага workflow |

События Events API: `app_mention`, `message` (и подтипы `message.channels`, `message.groups` и т.п.), `member_joined_channel` и др.

## Питфоллы

- **Request URL должен заканчиваться на `/slack/events`** — иначе ничего не придёт.
- **`ack()` обязателен** в обработчиках actions/shortcuts/view/slash-command/options — без него Slack посчитает приложение зависшим и будет ретраить.
- Для событий Events API `ack` нет; отвечайте через `say`.
- `say` доступен только в слушателях с `channel_id` (в основном `message`-события); иначе используйте `client.chat.postMessage`.
