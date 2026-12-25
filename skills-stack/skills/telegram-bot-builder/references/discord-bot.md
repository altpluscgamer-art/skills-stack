# Discord Bot API

Боты Discord работают через официальный **Discord API** + **Gateway** (WebSocket) и/или **Interactions** (slash commands). Документация: `discord.com/developers/docs/intro` (JS-рендерится). Ниже факты сверены по официальным SDK.

## Источники (проверено вживую)

- discord.js: `https://github.com/discordjs/discord.js` (официальный Node.js SDK, `discord.js` + семейство `@discordjs/*`); docs `discord.js.org/docs`, гайд `discordjs.guide`.
- discord.py: `https://github.com/Rapptz/discord.py` (`README.rst`); docs `discordpy.readthedocs.io`.
- Официальная API-документация: `https://discord.com/developers/docs/intro`.

## discord.js (Node.js)

**Node.js 24.17.0 или новее.** `npm install discord.js`. Опционально: `zlib-sync` (сжатие WebSocket), `bufferutil` (быстрый WebSocket), `@discordjs/voice` (голос).

### Сlash commands (REST)

```js
import { REST, Routes } from 'discord.js';

const commands = [{ name: 'ping', description: 'Replies with Pong!' }];
const rest = new REST({ version: '10' }).setToken(TOKEN);
await rest.put(Routes.applicationCommands(CLIENT_ID), { body: commands });
```

### Бот (Gateway)

```js
import { Client, Events, GatewayIntentBits } from 'discord.js';

const client = new Client({ intents: [GatewayIntentBits.Guilds] });

client.on(Events.ClientReady, readyClient => {
  console.log(`Logged in as ${readyClient.user.tag}!`);
});

client.on(Events.InteractionCreate, async interaction => {
  if (!interaction.isChatInputCommand()) return;
  if (interaction.commandName === 'ping') {
    await interaction.reply('Pong!');
  }
});

client.login(TOKEN);
```

Ключевые API-объекты: `Client`, `Events`, `GatewayIntentBits`, `REST`, `Routes`, `ApplicationCommandManager`, `Message`. Пакеты семейства: `@discordjs/rest`, `@discordjs/builders`, `@discordjs/ws`, `@discordjs/formatters`, `@discordjs/collection`, `@discordjs/core`, `create-discord-bot` (CLI-скаффолдер).

## discord.py (Python)

**Python 3.8+**: `pip install -U discord.py` (голос: `discord.py[voice]`, нужен PyNaCl).

```python
import discord

class MyClient(discord.Client):
    async def on_ready(self):
        print('Logged on as', self.user)

    async def on_message(self, message):
        if message.author == self.user:
            return
        if message.content == 'ping':
            await message.channel.send('pong')

intents = discord.Intents.default()
intents.message_content = True   # привилегированный Message Content Intent
client = MyClient(intents=intents)
client.run('token')
```

Командный бот: `commands.Bot(command_prefix='>', intents=intents)`, декоратор `@bot.command()`, `ctx.send('pong')`, `bot.run('token')`.

## Питфоллы

- **Intents**: без `Guilds` события серверов не приходят. **`intents.message_content = True`** обязателен для чтения текста сообщений (privileged Message Content Intent — включается в Developer Portal для крупных ботов).
- Slash commands регистрируются **отдельным REST-вызовом** (`rest.put(Routes.applicationCommands(...))`), а не при старте бота.
- `Events.InteractionCreate` — единый вход для slash commands; проверяйте `interaction.isChatInputCommand()` и `interaction.commandName`.
- Discord — не «вебхуковый» мессенджер: входящие события приходят по WebSocket Gateway, а не POST-ом на ваш URL.
