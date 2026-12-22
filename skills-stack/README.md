# skills-stack

Воспроизводимая конфигурация агентов, скилов и маршрутизации для **pi** (RainCode).

## Что здесь

| Файл / папка | Назначение |
|-------------|-----------|
| `manifest.json` | Каталог: 128 скилов в git, 84 pi-агента, источники davila7/wshobson |
| `agents/` | Определения 84 pi-агентов: 4 ядра (Explore, Plan, Reviewer, Agent) + 10 `fin-*` + 70 готовых из davila7/wshobson (research, backend/DB, quality/security/observability, video/OCR/MCP/payments, deploy, docs, git, perf, web) |
| `registry/` | Реестр готовых агентов и скилов: `catalog.json` (628 агентов + 1231 скил), `agents.md`, `skills.md`, `README.md` |
| `skills/skill-router/SKILL.md` | Мета-скил автоматической маршрутизации |
| `skills/telegram-bot-builder/SKILL.md` | Экспертный скил сборки Telegram-ботов (Bot API, aiogram/PTB/Telegraf, вебхуки, лимиты) |
| `skills/telegram-grammy/SKILL.md` | Telegram-бот на grammY (bot.on/command, middleware, вебхуки, flood-control) |
| `skills/telegram-node-telegram-bot-api/SKILL.md` | Telegram-бот на node-telegram-bot-api v2 (wire-faithful Api, билдеры, аплоады) |
| `skills/telegram-bot-i18n/SKILL.md` | Мультиязычный Telegram-бот (@grammyjs/i18n, .ftl, /language) |
| `skills/telegram-admin-panel/SKILL.md` | Админ-панель бота (роли, /admin-меню, рассылка, статистика) |
| `skills/telegram-bot-storage/SKILL.md` | Персистентность бота (better-sqlite3, миграции, репозитории) |
| `skills/telegram-serverless-deploy/SKILL.md` | Деплой бота на serverless/edge (вебхуки) и PM2 |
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
| `skills/hyperframes-audio/SKILL.md` | > |
| `skills/active-subscriptions-audit/SKILL.md` | Audits Stripe subscription counts and status mix — active, trialing, past_due, canceled, paused. Use when the user asks "how many subscribers",… |
| `skills/card-funding-risk/SKILL.md` | Analyzes Stripe payment method funding types — prepaid, debit, credit, unknown — across active and past_due subscriptions. Use when the user mentions… |
| `skills/checkout-conversion/SKILL.md` | Analyzes Stripe Checkout sessions — completion rate, abandonment, mode, and subscription signups. Use when the user mentions "checkout conversion",… |
| `skills/checkout-implementation/SKILL.md` | Implements Stripe payment flows -- Checkout Sessions, Payment Element, subscription signup, and customer reuse. Use when the user wants to "add… |
| `skills/churn-analysis/SKILL.md` | Analyzes Stripe subscription churn — cancellations, ended subs, voluntary vs involuntary signals, and period-over-period trends. Use when the user… |
| `skills/cohort-retention/SKILL.md` | Builds subscriber cohort retention and revenue-retention tables grouped by signup month from Stripe data. Use when the user mentions "cohort",… |
| `skills/coupon-promotion-audit/SKILL.md` | Audits Stripe coupons and promotion codes — active discounts, redemptions, and revenue impact. Use when the user mentions "coupons", "promo codes",… |
| `skills/customer-360/SKILL.md` | Builds a full profile for a single Stripe customer -- subscriptions, LTV, invoice history, payment health, discounts, and churn risk. Use when the… |
| `skills/customer-portal-setup/SKILL.md` | Audits and recommends Stripe Customer Portal configuration — payment method updates, cancellation flow, plan changes. Use when the user mentions… |
| `skills/customer-segmentation/SKILL.md` | Segments the Stripe subscriber base by plan, country, card funding, tenure, or value -- with per-segment MRR and churn. Use when the user mentions… |
| `skills/dispute-refund-audit/SKILL.md` | Reviews Stripe disputes, chargebacks, and refunds — volume, reasons, and revenue leakage. Use when the user mentions "disputes", "chargebacks",… |
| `skills/email-dunning-setup/SKILL.md` | Audits payment-failed and dunning email flows — Stripe built-in emails vs custom webhook emails. Use when the user asks "payment failed email",… |
| `skills/financial-reconciliation/SKILL.md` | Reconciles Stripe payouts to bank deposits and breaks down balance transactions -- gross, fees, refunds, net. Use when the user mentions… |
| `skills/invoice-revenue-audit/SKILL.md` | Reviews Stripe invoices — paid, open, uncollectible, revenue by period, and subscription billing health. Use when the user asks about "invoices",… |
| `skills/mrr-arr-snapshot/SKILL.md` | Computes current MRR, ARR, and revenue breakdown from active Stripe subscriptions — by plan, interval, and currency. Use when the user asks "what is… |
| `skills/past-due-dunning/SKILL.md` | Investigates past_due and unpaid Stripe subscriptions — failed invoice attempts, MRR at risk, and dunning/retry status. Use when the user mentions… |
| `skills/payment-failure-audit/SKILL.md` | Audits failed Stripe payments — declined charges, PaymentIntents, invoice failures, decline codes, and failure rates. Use when the user asks "how… |
| `skills/payout-balance-report/SKILL.md` | Reports Stripe balance, available/pending funds, payouts, and cash flow. Use when the user asks "Stripe balance", "payouts", "how much money in… |
| `skills/pricing-experiments/SKILL.md` | Designs Stripe pricing A/B tests, price increases, grandfathering, and elasticity analysis. Use when the user mentions "price test", "raise prices",… |
| `skills/pricing-products-audit/SKILL.md` | Maps Stripe products and prices — plans, intervals, amounts, active vs archived, and which prices appear on live subscriptions. Use when the user… |
| `skills/radar-fraud-rules/SKILL.md` | Designs and audits Stripe Radar fraud rules — block prepaid, 3DS, risk levels, lists, and decline patterns. Use when the user mentions "Radar",… |
| `skills/revenue-forecasting/SKILL.md` | Projects future MRR, ARR, and revenue run-rate from current Stripe subscription trends, new-sub velocity, and churn. Use when the user asks "revenue… |
| `skills/revenue-recognition/SKILL.md` | Explains and computes deferred revenue, recognized revenue, and MRR-vs-cash differences from Stripe data for accounting. Use when the user mentions… |
| `skills/stripe-billing-context/SKILL.md` | Creates or updates a stripe-billing-context.md with business model, Stripe account, products/prices, webhook endpoints, email flows, and KPI targets.… |
| `skills/stripe-connect/SKILL.md` | Guides Stripe Connect for marketplaces/platforms -- connected accounts, payouts to sellers, application fees, and onboarding. Use when the user… |
| `skills/stripe-health-dashboard/SKILL.md` | Full Stripe billing health check — MRR, subs, churn signals, past due, failures, disputes, and top actions. Use for "Stripe health", "billing… |
| `skills/stripe-integration-review/SKILL.md` | Reviews Stripe integration code for correctness -- idempotency, error handling, API version pinning, webhook signature checks, and race conditions.… |
| `skills/stripe-router/SKILL.md` | Single entry point that routes any Stripe billing, subscription, MRR, churn, payment failure, dunning, Radar fraud, checkout, invoice, payout,… |
| `skills/stripe-security-audit/SKILL.md` | Audits Stripe security posture -- API key hygiene, restricted keys, secret leakage, PCI scope, and webhook signature verification. Use when the user… |
| `skills/subscription-plan-changes/SKILL.md` | Analyzes subscription upgrades, downgrades, prorations, and plan migrations in Stripe. Use when the user mentions "upgrade", "downgrade", "plan… |
| `skills/tax-compliance/SKILL.md` | Audits Stripe Tax configuration, tax collected, nexus/registration coverage, and VAT/GST/sales-tax handling. Use when the user mentions "Stripe Tax",… |
| `skills/upsell-expansion/SKILL.md` | Finds expansion revenue opportunities in Stripe -- add-ons, seat upgrades, plan upgrades, and net revenue retention (NRR). Use when the user mentions… |
| `skills/usage-based-billing/SKILL.md` | Designs and audits usage-based/metered Stripe billing -- meters, usage records, tiered pricing, and credit burn-down. Use when the user mentions… |
| `skills/webhook-implementation/SKILL.md` | Implements or fixes Stripe webhook handlers -- signature verification, event routing, idempotency, and retry-safe processing. Use when the user wants… |
| `skills/webhook-reliability/SKILL.md` | Audits Stripe webhook delivery health — failed events, missing handlers, and idempotency risks. Use when the user mentions "webhooks", "stripe… |
| `skills/supabase-auth/SKILL.md` | Manage authentication and user operations in Supabase. Use for sign up, sign in, sign out, password resets, and user management. |
| `skills/supabase-database/SKILL.md` | Perform database operations (CRUD) on Supabase tables using the REST API. Use for querying, inserting, updating, and deleting data in your Supabase… |
| `skills/supabase-edge-functions/SKILL.md` | Deploy and manage Supabase Edge Functions. Use for invoking serverless functions, deploying new functions, and managing function deployments. |
| `skills/supabase-realtime/SKILL.md` | Subscribe to realtime changes in Supabase using WebSocket connections. Use for listening to database changes, presence tracking, and broadcast… |
| `skills/supabase-storage/SKILL.md` | Manage file storage operations in Supabase Storage. Use for uploading, downloading, listing, and deleting files in buckets. |
| `skills/api-design-principles/SKILL.md` | Master REST and GraphQL API design principles to build intuitive, scalable, and maintainable APIs that delight developers. Use when designing new APIs, reviewing API specifications, or establishing API design standards. |
| `skills/architecture-patterns/SKILL.md` | Implement proven backend architecture patterns including Clean Architecture, Hexagonal Architecture, and Domain-Driven Design. Use this skill when designing clean architecture for a new microservice, when refactoring a monolith to use bounded contexts, when implementing hexagonal or onion architecture patterns, or when debugging dependency cycles between application layers. |
| `skills/async-python-patterns/SKILL.md` | Master Python asyncio, concurrent programming, and async/await patterns for high-performance applications. Use when building async APIs, concurrent systems, or I/O-bound applications requiring non-blocking operations. |
| `skills/attack-tree-construction/SKILL.md` | Build comprehensive attack trees to visualize threat paths. Use when mapping attack scenarios, identifying defense gaps, or communicating security risks to stakeholders. |
| `skills/billing-automation/SKILL.md` | Build automated billing systems for recurring payments, invoicing, subscription lifecycle, and dunning management. Use when implementing subscription billing, automating invoicing, or managing recurring payment systems. |
| `skills/cqrs-implementation/SKILL.md` | Implement Command Query Responsibility Segregation for scalable architectures. Use when separating read and write models, optimizing query performance, or building event-sourced systems. |
| `skills/distributed-tracing/SKILL.md` | Implement distributed tracing with Jaeger and Tempo to track requests across microservices and identify performance bottlenecks. Use when debugging microservices, analyzing request flows, or implementing observability for distributed systems. |
| `skills/event-store-design/SKILL.md` | Design and implement event stores for event-sourced systems. Use when building event sourcing infrastructure, choosing event store technologies, or implementing event persistence patterns. |
| `skills/fastapi-templates/SKILL.md` | Create production-ready FastAPI projects with async patterns, dependency injection, and comprehensive error handling. Use when building new FastAPI applications or setting up backend API projects. |
| `skills/grafana-dashboards/SKILL.md` | Create and manage production Grafana dashboards for real-time visualization of system and application metrics. Use when building monitoring dashboards, visualizing metrics, or creating operational observability interfaces. |
| `skills/microservices-patterns/SKILL.md` | Design microservices architectures with service boundaries, event-driven communication, and resilience patterns. Use when building distributed systems, decomposing monoliths, or implementing microservices. |
| `skills/paypal-integration/SKILL.md` | Integrate PayPal payment processing with support for express checkout, subscriptions, and refund management. Use when implementing PayPal payments, processing online transactions, or building e-commerce checkout flows. |
| `skills/pci-compliance/SKILL.md` | Implement PCI DSS compliance requirements for secure handling of payment card data and payment systems. Use when securing payment processing, achieving PCI compliance, or implementing payment card security measures. |
| `skills/projection-patterns/SKILL.md` | Build read models and projections from event streams. Use when implementing CQRS read sides, building materialized views, or optimizing query performance in event-sourced systems. |
| `skills/prometheus-configuration/SKILL.md` | Set up Prometheus for comprehensive metric collection, storage, and monitoring of infrastructure and applications. Use when implementing metrics collection, setting up monitoring infrastructure, or configuring alerting systems. |
| `skills/python-anti-patterns/SKILL.md` | Use this skill when reviewing Python code for common anti-patterns to avoid. Use as a checklist when reviewing code, before finalizing implementations, or when debugging issues that might stem from known bad practices. |
| `skills/python-background-jobs/SKILL.md` | Python background job patterns including task queues, workers, and event-driven architecture. Use when implementing async task processing, job queues, long-running operations, or decoupling work from request/response cycles. |
| `skills/python-code-style/SKILL.md` | Python code style, linting, formatting, naming conventions, and documentation standards. Use when writing new code, reviewing style, configuring linters, writing docstrings, or establishing project standards. |
| `skills/python-configuration/SKILL.md` | Python configuration management via environment variables and typed settings. Use when externalizing config, setting up pydantic-settings, managing secrets, or implementing environment-specific behavior. |
| `skills/python-design-patterns/SKILL.md` | Python design patterns including KISS, Separation of Concerns, Single Responsibility, and composition over inheritance. Use this skill when designing a new service or component from scratch and choosing how to layer responsibilities, when refactoring a God class or monolithic function that has grown too large, when deciding whether to add a new abstraction or live with duplication, when evaluating a pull request for structural issues like tight coupling or leaking internal types, when choosing between inheritance and composition for a new class hierarchy, or when a codebase is becoming hard to test because of entangled I/O and business logic. |
| `skills/python-error-handling/SKILL.md` | Python error handling patterns including input validation, exception hierarchies, and partial failure handling. Use when implementing validation logic, designing exception strategies, handling batch processing failures, or building robust APIs. |
| `skills/python-observability/SKILL.md` | Python observability patterns including structured logging, metrics, and distributed tracing. Use when adding logging, implementing metrics collection, setting up tracing, or debugging production systems. |
| `skills/python-packaging/SKILL.md` | Create distributable Python packages with proper project structure, setup.py/pyproject.toml, and publishing to PyPI. Use when packaging Python libraries, creating CLI tools, or distributing Python code. |
| `skills/python-performance-optimization/SKILL.md` | Profile and optimize Python code using cProfile, memory profilers, and performance best practices. Use when debugging slow Python code, optimizing bottlenecks, or improving application performance. |
| `skills/python-project-structure/SKILL.md` | Python project organization, module architecture, and public API design. Use when setting up new projects, organizing modules, defining public interfaces with __all__, or planning directory layouts. |
| `skills/python-resilience/SKILL.md` | Python resilience patterns including automatic retries, exponential backoff, timeouts, and fault-tolerant decorators. Use when adding retry logic, implementing timeouts, building fault-tolerant services, or handling transient failures. |
| `skills/python-resource-management/SKILL.md` | Python resource management with context managers, cleanup patterns, and streaming. Use when managing connections, file handles, implementing cleanup logic, or building streaming responses with accumulated state. |
| `skills/python-testing-patterns/SKILL.md` | Implement comprehensive testing strategies with pytest, fixtures, mocking, and test-driven development. Use when writing Python tests, setting up test suites, or implementing testing best practices. |
| `skills/python-type-safety/SKILL.md` | Python type safety with type hints, generics, protocols, and strict type checking. Use when adding type annotations, implementing generic classes, defining structural interfaces, or configuring mypy/pyright. |
| `skills/saga-orchestration/SKILL.md` | Implement saga patterns for distributed transactions and cross-aggregate workflows. Use this skill when implementing distributed transactions across microservices where 2PC is unavailable, designing compensating actions for failed order workflows that span inventory, payment, and shipping services, building event-driven saga coordinators for travel booking systems that must roll back hotel, flight, and car rental reservations atomically, or debugging stuck saga states in production where compensation steps never complete. |
| `skills/sast-configuration/SKILL.md` | Configure Static Application Security Testing (SAST) tools for automated vulnerability detection in application code. Use when setting up security scanning, implementing DevSecOps practices, or automating code vulnerability detection. |
| `skills/security-requirement-extraction/SKILL.md` | Derive security requirements from threat models and business context. Use when translating threats into actionable requirements, creating security user stories, or building security test cases. |
| `skills/slo-implementation/SKILL.md` | Define and implement Service Level Indicators (SLIs) and Service Level Objectives (SLOs) with error budgets and alerting. Use when establishing reliability targets, implementing SRE practices, or measuring service performance. |
| `skills/stride-analysis-patterns/SKILL.md` | Apply STRIDE methodology to systematically identify threats. Use when analyzing system security, conducting threat modeling sessions, or creating security documentation. |
| `skills/stripe-integration/SKILL.md` | Implement Stripe payment processing for robust, PCI-compliant payment flows including checkout, subscriptions, and webhooks. Use when integrating Stripe payments, building subscription systems, or implementing secure checkout flows. |
| `skills/temporal-python-testing/SKILL.md` | Test Temporal workflows with pytest, time-skipping, and mocking strategies. Covers unit testing, integration testing, replay testing, and local development setup. Use when implementing Temporal workflow tests or debugging test failures. |
| `skills/threat-mitigation-mapping/SKILL.md` | Map identified threats to appropriate security controls and mitigations. Use when prioritizing security investments, creating remediation plans, or validating control effectiveness. |
| `skills/uv-package-manager/SKILL.md` | Master the uv package manager for fast Python dependency management, virtual environments, and modern Python project workflows. Use when setting up Python projects, managing dependencies, or optimizing Python development workflows with uv. |
| `skills/workflow-orchestration-patterns/SKILL.md` | Design durable workflows with Temporal for distributed systems. Covers workflow vs activity separation, saga patterns, state management, and determinism constraints. Use when building long-running processes, distributed transactions, or microservice orchestration. |
| `config/raincode-agents.md` | Глобальная маршрутизация скилов |
| `config/project-agents.md` | Проектно-специфичная маршрутизация |
| `install.ps1` | Скрипт полной установки на Windows |
| `install.sh` | Скрипт установки на Linux/macOS |
| `README.md` | Этот файл |

## Агенты

В `agents/` — 84 pi-агента (frontmatter `display_name` / `tools` / `pi_web_managed`). 4 ядра идут с базой, 10 — `fin-*` (финтех), остальные 70 — готовые агенты, сконвертированные из `davila7/claude-code-templates` (424 агента, 29 категорий) и `wshobson/agents` (199 агентов, есть Pi-адаптер). Полный список по категориям — в `registry/agents.md`.

| Группа | Агенты |
|--------|--------|
| Research & Data (5) | `research-orchestrator`, `multi-source-searcher`, `fact-checker`, `report-generator`, `data-researcher` |
| Backend & DB (7) | `fastapi-pro`, `python-pro`, `backend-architect`, `backend-developer`, `postgres-pro`, `supabase-schema-architect`, `schema-migration-specialist` |
| Quality / Security / Observability (6) | `tdd-orchestrator`, `test-automator`, `security-auditor`, `threat-modeling-expert`, `observability-engineer`, `performance-engineer` |
| Video / OCR / MCP / Payments / Frontend (8) | `video-editor`, `audio-mixer`, `document-structure-analyzer`, `ocr-quality-assurance`, `mcp-developer`, `mcp-server-architect`, `payment-integration`, `frontend-developer` |
| Deploy / DevOps / modernization (5) | `deployment-engineer`, `kubernetes-specialist`, `microservices-architect`, `monitoring-specialist`, `legacy-modernizer` |
| Data & AI (5) | `data-analyst`, `ml-engineer`, `adr-generator`, `code-tour`, `database-optimizer` |
| Dev team & tools (8) | `code-architect`, `fullstack-developer`, `test-generator`, `sdd-spec-writer`, `code-reviewer`, `refactoring-specialist`, `debugger`, `performance-profiler` |
| Documentation & advisors (5) | `technical-writer`, `api-documenter`, `agent-expert`, `knowledge-synthesizer`, `implementation-plan` |
| Security (3) | `api-security-audit`, `penetration-tester`, `compliance-auditor` |
| Research & business (4) | `technical-researcher`, `research-synthesizer`, `market-researcher`, `seo-specialist` |
| API / GraphQL / real-time (4) | `api-architect`, `graphql-architect`, `websocket-engineer`, `event-sourcing-architect` |
| Web / UI / accessibility (5) | `web-accessibility-checker`, `react-performance-optimizer`, `expert-nextjs-developer`, `screenshot-ui-analyzer`, `accessibility-tester` |
| MCP & git (4) | `mcp-integration-engineer`, `mcp-testing-engineer`, `git-workflow-manager`, `commit-guardian` |
| Languages / finance / media (7) | `golang-pro`, `nextjs-developer`, `django-developer`, `risk-manager`, `podcast-editor`, `audio-quality-controller`, `llm-architect` |
| AI specialists & perf (3) | `prompt-engineer`, `load-testing-specialist`, `text-comparison-validator` |

Конвертация: `name`→`display_name`; инструменты Claude→Pi (`Read`→`read`, `Bash`→`bash`, `Glob`→`find`, `Task`→`subagent`, `TodoWrite`→`todo`, `WebFetch`→`web_fetch`); `model` убран (модель выбирает pi); шум `<example>`/`<commentary>` вычищен; описания ≤ ~145 символов, тела ≤ ~7,5 КБ ради экономии контекста (описания всех агентов живут в системном промпте каждый ход). Синк в `~/.raincode/agents/`.

## Реестр готовых агентов и скилов

`registry/` — полный каталог того, что можно подключить (локально + продублировано в git):

| Файл | Содержимое |
|---|---|
| `registry/catalog.json` | 628 агентов + 1231 скил: источник, категория, описание, `installed` |
| `registry/agents.md` | Индекс агентов по категории (davila7 424 + wshobson 199 + base 84) |
| `registry/skills.md` | Индекс скилов по категории (davila7 917 + wshobson 186 + base 128) |
| `registry/README.md` | Как пользоваться и обновлять реестр |

Что такое `installed: true`: агент лежит в `skills-stack/agents/` и в `~/.raincode/agents/`; скил — в
`skills-stack/skills/` и в `~/.agents/skills/`. Остальные записи реестра — это «доступно для установки»:
забрать из исходника по ссылке, сконвертировать, добавить в manifest.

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
| **custom** | 128 | skill-router (мета-маршрутизатор), telegram-bot-builder (Telegram-боты), telegram-grammy, telegram-node-telegram-bot-api, telegram-bot-i18n, telegram-admin-panel, telegram-bot-storage, telegram-serverless-deploy, fastapi-patterns, api-design, postgres-patterns, database-migrations, redis-patterns, prisma-patterns, frontend-patterns, react-patterns, nextjs-turbopack, frontend-ui-engineering, frontend-blueprint, tdd-workflow, python-testing, react-testing, e2e-testing, playwright-skill, reviewer, code-review, constraint-driven-development, security-review, security-audit, deployment-patterns, docker-patterns, kubernetes-patterns, vercel-deploy, cloudflare-deploy, ci-cd-and-automation, observability-and-instrumentation, sentry, performance-optimization, core-web-vitals, ai-seo, hyperframes, hyperframes-core, hyperframes-cli, hyperframes-animation, hyperframes-creative, hyperframes-keyframes, hyperframes-registry, hyperframes-studio, hyperframes-audio, active-subscriptions-audit, card-funding-risk, checkout-conversion, checkout-implementation, churn-analysis, cohort-retention, coupon-promotion-audit, customer-360, customer-portal-setup, customer-segmentation, dispute-refund-audit, email-dunning-setup, financial-reconciliation, invoice-revenue-audit, mrr-arr-snapshot, past-due-dunning, payment-failure-audit, payout-balance-report, pricing-experiments, pricing-products-audit, radar-fraud-rules, revenue-forecasting, revenue-recognition, stripe-billing-context, stripe-connect, stripe-health-dashboard, stripe-integration-review, stripe-router, stripe-security-audit, subscription-plan-changes, tax-compliance, upsell-expansion, usage-based-billing, webhook-implementation, webhook-reliability, supabase-auth, supabase-database, supabase-edge-functions, supabase-realtime, supabase-storage | api-design-principles, architecture-patterns, async-python-patterns, attack-tree-construction, billing-automation, cqrs-implementation, distributed-tracing, event-store-design, fastapi-templates, grafana-dashboards, microservices-patterns, paypal-integration, pci-compliance, projection-patterns, prometheus-configuration, python-anti-patterns, python-background-jobs, python-code-style, python-configuration, python-design-patterns, python-error-handling, python-observability, python-packaging, python-performance-optimization, python-project-structure, python-resilience, python-resource-management, python-testing-patterns, python-type-safety, saga-orchestration, sast-configuration, security-requirement-extraction, slo-implementation, stride-analysis-patterns, stripe-integration, temporal-python-testing, threat-mitigation-mapping, uv-package-manager, workflow-orchestration-patterns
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
