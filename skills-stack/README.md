# skills-stack

Воспроизводимая конфигурация агентов, скилов и маршрутизации для **pi** (RainCode).

## Что здесь

| Файл / папка | Назначение |
|-------------|-----------|
| `manifest.json` | Полный каталог всех 493+ скилов с источниками и описаниями |
| `agents/` | Определения 4 pi-агентов (Explore, Plan, Reviewer, Agent) |
| `skills/skill-router/SKILL.md` | Мета-скил автоматической маршрутизации |
| `skills/telegram-bot-builder/SKILL.md` | Экспертный скил сборки Telegram-ботов (Bot API, aiogram/PTB/Telegraf, вебхуки, лимиты) |
| `skills/telegram-grammy/SKILL.md` | Telegram-бот на grammY (bot.on/command, middleware, вебхуки, flood-control) |
| `skills/telegram-node-telegram-bot-api/SKILL.md` | Telegram-бот на node-telegram-bot-api v2 (wire-faithful Api, билдеры, аплоады) |
| `skills/telegram-bot-i18n/SKILL.md` | Мультиязычный Telegram-бот (@grammyjs/i18n, .ftl, /language) |
| `skills/telegram-admin-panel/SKILL.md` | Админ-панель бота (роли, /admin-меню, рассылка, статистика) |
| `skills/telegram-bot-storage/SKILL.md` | Персистентность бота (better-sqlite3, миграции, репозитории) |
| `skills/telegram-serverless-deploy/SKILL.md` | Деплой бота на serverless/edge (вебхуки) и PM2 |
| `config/raincode-agents.md` | Глобальная маршрутизация скилов |
| `config/project-agents.md` | Проектно-специфичная маршрутизация |
| `install.ps1` | Скрипт полной установки на Windows |
| `install.sh` | Скрипт установки на Linux/macOS |
| `README.md` | Этот файл |

## Воспроизведение на новом провайдере

```powershell
# 1. Клонировать репозиторий
git clone <url> skills-stack
cd skills-stack

# 2. Запустить установку
.\install.ps1

# 3. Установить расширения/CLI
# BrowserSkill extension (Chrome/Edge) — см. ниже
# ocr CLI — устанавливается автоматически
```

Или одной командой:

```powershell
irm https://raw.githubusercontent.com/Tencent/BrowserSkill/main/install.ps1 | iex
npx skills add affaan-m/ECC -g --agent '*' -y
npx skills add cloudflare/security-audit-skill -g --agent '*' -y
npx skills add addyosmani/agent-skills -g --agent '*' -y
npx skills add tt-a1i/archify -g --agent '*' -y
npx skills add Tencent/BrowserSkill -g --agent '*' -y
npx skills add tech-leads-club/agent-skills -g --agent '*' -y
npx skills add alibaba/open-code-review -g --agent '*' -y
npm install -g @alibaba-group/open-code-review
```

## Источники скилов

| Источник | Кол-во | Что даёт |
|----------|--------|---------|
| **ECC** (affaan-m/ECC) | ~188 | Полный цикл: API, BDD, тесты, деплой, безопасность |
| **addyosmani/agent-skills** | 25 | Define→Plan→Build→Test→Review→Ship |
| **cloudflare/security-audit-skill** | 1 | Многофазный security-аудит (15 markdown) |
| **tt-a1i/archify** | 2 | Интерактивные HTML-диаграммы из текста |
| **Tencent/BrowserSkill** | 1 | Браузерная автоматизация + отладка |
| **tech-leads-club/agent-skills** | ~50 | Snyk-валидированные security + test skills |
| **alibaba/open-code-review** | 2 | Precision-first code review (~1/9 токенов) |
| **vectorize-io/hindsight** | 5 | Long-term memory для агентов |
| **anthropic/financial-services** | ~10 | Skill-creator шаблоны, office-authoring |
| **custom** | 8 | skill-router (мета-маршрутизатор), telegram-bot-builder (Telegram-боты), telegram-grammy, telegram-node-telegram-bot-api, telegram-bot-i18n, telegram-admin-panel, telegram-bot-storage, telegram-serverless-deploy |
| **Другие** | ~200 | Пустые/неизвестные источники |

## Pi-агенты

| Агент | Роль | Когда использовать |
|-------|------|-------------------|
| **Explore** | Read-only исследование кода | «Где X?», «Как работает Y?», параллельный обход |
| **Plan** | Архитектурное планирование | Перед любой non-trivial реализацией |
| **Reviewer** | Код-ревью патчей | PR, diff, Git Review workflow |
| **Agent** | Multi-step implementation | 3+ файлов, рефакторинг, фичи, багфиксы |

## Skill Router

Мета-скил `skill-router` автоматически выбирает нужные скилы по типу задачи:

```
"Сделать авторизацию" → interview-me → security-review → spec-driven-development
"Написать тесты"      → tdd-workflow
"Аудит безопасности"  → security-audit
"Нарисовать архитектуру" → archify
"Ревью PR"            → reviewer + open-code-review
"Задеплой"            → deployment-patterns + docker-patterns
```

Полная карта маршрутизации — в `config/raincode-agents.md` и `skill-router/SKILL.md`.

## Браузерная автоматизация

```powershell
# CLI уже установлен через install.ps1
bsk doctor

# Нужно расширение браузера:
# Chrome: https://chromewebstore.google.com/detail/hhcmgoofomhgciiibhipgmgkgnoenaoi
# Edge:   https://microsoftedge.microsoft.com/addons/detail/browserskill/emacgiaaaiojkkpkddmmdfhmokgmnikg
```

## Hindsight (память)

```bash
# Опционально: демоны памяти для long-term контекста
uvx hindsight-embed configure
uvx hindsight-embed daemon start
```

## Verification checklist перед коммитом

1. `npm run typecheck` — нет новых type errors
2. Тесты — зелёные
3. `security-review` — если затрагивает auth/PII/secrets
4. `reviewer` — если >5 файлов или новые паттерны
5. `docs-writer` — если changed public API
