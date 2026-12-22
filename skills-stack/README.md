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
| `skills/telegram-serverless-deploy/SKILL.md
| `skills/fastapi-patterns/SKILL.md` | FastAPI best practices covering project structure, Pydantic v2 schemas, dependency injection, async handlers, authentica |
| `skills/api-design/SKILL.md` | REST API design patterns including resource naming, status codes, pagination, filtering, error responses, versioning, an |
| `skills/postgres-patterns/SKILL.md` | PostgreSQL database patterns for query optimization, schema design, indexing, and security. |
| `skills/database-migrations/SKILL.md` | Database migration best practices for schema changes, data migrations, rollbacks, and zero-downtime deployments across P |
| `skills/redis-patterns/SKILL.md` | Redis data structure patterns, caching strategies, distributed locks, rate limiting, pub/sub, and connection management  |
| `skills/prisma-patterns/SKILL.md` | Prisma ORM patterns for TypeScript backends — schema design, query optimization, transactions, pagination, and critical  |
| `skills/frontend-patterns/SKILL.md` | Frontend development patterns for React, Next.js, state management, performance optimization, and UI best practices. |
| `skills/react-patterns/SKILL.md` | React 18/19 patterns including hooks discipline, server/client component boundaries, Suspense + error boundaries, form a |
| `skills/nextjs-turbopack/SKILL.md` | Next.js 16+ and Turbopack — incremental bundling, FS caching, dev speed, and when to use Turbopack vs webpack. |
| `skills/frontend-ui-engineering/SKILL.md` | Builds production-quality, accessible, responsive user-facing UIs. |
| `skills/frontend-blueprint/SKILL.md` | AI frontend specialist and design consultant that guides users through a structured discovery process before generating  |
| `skills/tdd-workflow/SKILL.md` | Use this skill when writing new features, fixing bugs, or refactoring code. |
| `skills/python-testing/SKILL.md` | Python testing strategies using pytest, TDD methodology, fixtures, mocking, parametrization, and coverage requirements. |
| `skills/react-testing/SKILL.md` | React component testing with React Testing Library, Vitest/Jest, MSW for network mocking, accessibility assertions with  |
| `skills/e2e-testing/SKILL.md` | Playwright E2E testing patterns, Page Object Model, configuration, CI/CD integration, artifact management, and flaky tes |
| `skills/playwright-skill/SKILL.md` | Complete browser automation with Playwright. |
| `skills/reviewer/SKILL.md` | Code review specialist. |
| `skills/code-review/SKILL.md` | Review changed code against project standards. |
| `skills/constraint-driven-development/SKILL.md` | Establishes a project's quality bar as a written contract and stops agents quietly lowering it. |
| `skills/security-review/SKILL.md` | Use this skill when adding authentication, handling user input, working with secrets, creating API endpoints, or impleme |
| `skills/security-audit/SKILL.md` | Security guidance and vulnerability review for codebases, APIs, services, CLI tools, libraries, and daemons. |
| `skills/deployment-patterns/SKILL.md` | Deployment workflows, CI/CD pipeline patterns, Docker containerization, health checks, rollback strategies, and producti |
| `skills/docker-patterns/SKILL.md` | Docker and Docker Compose patterns for local development, hardened CLI installer harnesses, container security, networki |
| `skills/kubernetes-patterns/SKILL.md` | Kubernetes workload patterns, resource management, RBAC, probes, autoscaling, ConfigMap/Secret handling, and kubectl deb |
| `skills/vercel-deploy/SKILL.md` | Deploy applications and websites to Vercel. |
| `skills/cloudflare-deploy/SKILL.md` | Deploy applications and infrastructure to Cloudflare using Workers, Pages, and related platform services. |
| `skills/ci-cd-and-automation/SKILL.md` | Automates CI/CD pipeline setup. |
| `skills/observability-and-instrumentation/SKILL.md` | Instruments code so production behavior is visible and diagnosable. |
| `skills/sentry/SKILL.md` | Inspect Sentry issues, summarize production errors, and pull health data via the Sentry API (read-only). |
| `skills/performance-optimization/SKILL.md` | Optimizes application performance across frontend, backend, queries, and databases. |
| `skills/core-web-vitals/SKILL.md` | Optimize Core Web Vitals (LCP, INP, CLS) for better page experience and search ranking. |
| `skills/ai-seo/SKILL.md` | "When the user wants to build programmatic SEO with AI, create competitor alternative pages, optimize for AI Overviews,  |
| `skills/hyperframes/SKILL.md` | > |
| `skills/hyperframes-core/SKILL.md` | The HyperFrames composition contract — build one renderable project. |
| `skills/hyperframes-cli/SKILL.md` | > |
| `skills/hyperframes-animation/SKILL.md` | "All animation knowledge for HyperFrames — atomic motion rules, multi-phase scene blueprints, scene transitions, broader |
| `skills/hyperframes-creative/SKILL.md` | Non-animation creative direction for HyperFrames videos. |
| `skills/hyperframes-keyframes/SKILL.md` | > |
| `skills/hyperframes-registry/SKILL.md` | Search, install, and wire registry blocks and components into HyperFrames compositions. |
| `skills/hyperframes-studio/SKILL.md` | > |
| `skills/hyperframes-audio/SKILL.md` | > |` | Деплой бота на serverless/edge (вебхуки) и PM2 |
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
| **custom** | 49 | skill-router (мета-маршрутизатор), telegram-bot-builder (Telegram-боты), telegram-grammy, telegram-node-telegram-bot-api, telegram-bot-i18n, telegram-admin-panel, telegram-bot-storage, telegram-serverless-deploy, fastapi-patterns, api-design, postgres-patterns, database-migrations, redis-patterns, prisma-patterns, frontend-patterns, react-patterns, nextjs-turbopack, frontend-ui-engineering, frontend-blueprint, tdd-workflow, python-testing, react-testing, e2e-testing, playwright-skill, reviewer, code-review, constraint-driven-development, security-review, security-audit, deployment-patterns, docker-patterns, kubernetes-patterns, vercel-deploy, cloudflare-deploy, ci-cd-and-automation, observability-and-instrumentation, sentry, performance-optimization, core-web-vitals, ai-seo, hyperframes, hyperframes-core, hyperframes-cli, hyperframes-animation, hyperframes-creative, hyperframes-keyframes, hyperframes-registry, hyperframes-studio, hyperframes-audio |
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
