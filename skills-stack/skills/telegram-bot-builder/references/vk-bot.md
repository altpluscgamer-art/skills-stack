# VK Bot API (VKontakte / сообщества VK)

Боты в VK работают от имени **сообщества (группы/паблика)**. Официальная документация: `dev.vk.com` (перенаправляет на `dev.vk.ru`; страницы рендерятся JS, поэтому факты ниже сверены по официальным SDK и их markdown-исходникам).

## Источники (проверено вживую)

- Официальная документация по ботам: `https://dev.vk.com/api/bots/getting-started` (живая, редирект на `dev.vk.ru`).
- Разделы событий: `dev.vk.ru/api/user-long-poll/getting-started`, `dev.vk.ru/api/bots-long-poll/getting-started`, `dev.vk.ru/api/callback/getting-started`, `dev.vk.ru/api/community-events/json-schema`.
- Официальный SDK Node.js **vk-io** — `https://github.com/negezor/vk-io` (markdown-исходники документации: `docs/ru/guide/{updates,keyboard,contexts,attachments}.md`).
- Официальный SDK Python **vkbottle** — `https://github.com/vkbottle/vkbottle` (`pip install vkbottle`, docs `vkbottle.rtfd.io`).

## Авторизация

- **Токен сообщества** (group/community access token) с правами на `messages`. Получается в Управлении сообществом → Работа с API → Ключи доступа.
- `new VK({ token })` / `new API({ token })` (vk-io), `Bot("GroupToken")` (vkbottle).
- Для Callback API дополнительно нужен **confirmation token** (код подтверждения) и **secret key** (проверка подписи).

## Транспорт — три способа получения событий

| Способ | Кому | Особенности |
|---|---|---|
| **Callback API** (вебхук) | группы | полный набор данных; версия API **> 5.130** в настройках группы; нужно включить нужные события |
| **Bots Long Poll** | группы | полный набор данных; версия > 5.130; `updates.start()` (автоопределение `pollingGroupId`) |
| **User Long Poll** | страницы пользователей | **частичные** данные — по умолчанию только ID, полные объекты перезагружаются |

В vk-io: `const updates = new Updates({ api, upload })`. Запуск вебхука: `updates.start({ webhook: { path } })` либо `updates.getWebhookCallback()` как express/koa-мидлварь или нативный http. Прямая передача событий: `updates.handleWebhookUpdate()` / `updates.handlePollingUpdate()`.

## Отправка сообщений

```ts
await api.messages.send({
    peer_id: 1,          // получатель (id пользователя/чата)
    random_id: 12345,    // idempotency
    message: 'Привет',
    keyboard: builder    // опционально
});
```

В vk-io контекст сообщения: `context.send('текст')`, `context.sendPhotos({ value: url })`, `context.sendAudioMessage({ value: url })`.

## События и контексты

- `updates.on('message_new', ctx => ...)` — входящее сообщение; имена событий совпадают с официальными (`dev.vk.ru/api/community-events/json-schema`).
- `updates.on('message', ctx => ...)` — основной тип, `ctx.subTypes` содержит подтипы (`['message_new', 'chat_kick_user']`).
- `context.is(['message'])` — проверка типа/подтипа. `context.state` — хранилище состояния.
- Контексты: `MessageContext`, `MessageEventContext` (callback-кнопка), `CommentContext`, `WallPostContext`, `VoteContext`, `LikeContext` и др.
- Кнопки: `textButton` payload приходит в `message_new` в `messagePayload`; `callbackButton` payload приходит в `message_event` в `eventPayload`. Ответ на callback — `messages.sendMessageEventAnswer`.
- Мидлвари: `updates.use((ctx, next) => ...)`; важно, чтобы middleware возвращал Promise.
- Команды: `@vk-io/hear` — `new HearManager()`, `hearManager.hear('/start', ctx => ...)`, `vk.updates.on('message_new', hearManager.middleware)`; regex `hearManager.hear(/^\/reverse (.+)/i, ctx => ctx.$match[1])`.

## Клавиатуры (vk-io `Keyboard`)

Паттерн builder. `Keyboard.builder().textButton({...}).row().callbackButton({...})` или `Keyboard.keyboard([[...]])`.

- **Сетка**: обычная клавиатура **10×4**, inline-клавиатура **6×4**. Широкие кнопки (`url`, `location`, `pay`, `application`) занимают 2 ячейки.
- Кнопки: `textButton({label, payload, color})`, `urlButton({label, url})`, `locationRequestButton({payload})`, `payButton({hash})`, `applicationButton({label, appId, ownerId, hash})`, `callbackButton({label, payload})`.
- **Payload — ≤ 255 символов JSON**; **label — ≤ 40 символов**.
- `builder.oneTime()` — закрыть клавиатуру при нажатии (не работает с inline). `builder.inline()` — прикрепить к сообщению.
- Цвета: `Keyboard.SECONDARY_COLOR` (белый), `PRIMARY_COLOR` (синий), `NEGATIVE_COLOR` (красный), `POSITIVE_COLOR` (зелёный).

## SDK

- **vk-io** (Node.js, TypeScript, ESM, Node ≥ 12.20): `npm i vk-io`. 1:1 маппинг методов API (`vk.api.users.get`). Экосистема: `@vk-io/session`, `@vk-io/scenes`, `@vk-io/hear`, `@vk-io/streaming`, `@vk-io/stateless-prompt`, `vk-io-question`, `vk-io-pages`.
- **vkbottle** (Python): `pip install vkbottle`; `from vkbottle.bot import Bot`; `@bot.on.message()`; `bot.run()`.

## Питфоллы

- Callback API и Bots Long Poll требуют версию API **> 5.130** в настройках группы и включения событий.
- User Long Poll даёт частичные данные (только ID) — нужно перезагружать объекты.
- Payload/label имеют жёсткие лимиты (255 / 40 символов).
- Параллельная отправка большого количества запросов — vk-io умеет автоматическую параллелизацию; для больших объёмов это критично.
