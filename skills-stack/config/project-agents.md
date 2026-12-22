# Project — Skill Routing & Workflow Guide

This project (Tender Portal) follows the skill-based workflow defined in the parent AGENTS.md.

## Project Context

- **Stack**: Next.js (frontend) + FastAPI (backend) + PostgreSQL + Supabase
- **Key domains**: Job portal automation, OTClick integration, HH.ru scraping, CV generation, salary analytics
- **Deployment**: Docker Compose, separate frontend/backend/worker services

## Active Skills for This Project

The following skills are most relevant to this codebase:

| Skill | Purpose | When to activate |
|-------|---------|-----------------|
| `explore` | Codebase navigation | Any "where is X" / "how does Y work" question |
| `plan` | Implementation planning | Before any non-trivial feature or refactor |
| `reviewer` | Code review | On PRs, patch reviews, explicit review requests |
| `general-purpose` | Multi-step tasks | Anything touching 3+ files or requiring subagent delegation |
| `spec-driven-development` | PRD / requirements | Starting a new feature or significant change |
| `incremental-implementation` | Building features | Any multi-file implementation |
| `tdd-workflow` | Test-first dev | Writing new features or fixing bugs |
| `backend-patterns` | FastAPI / Node backend | Backend work, API routes, database queries |
| `frontend-patterns` | Next.js / React frontend | Frontend work, components, state management |
| `api-design` | REST API design | Designing or reviewing API endpoints |
| `database-migrations` | DB schema changes | Any migration or schema update |
| `security-review` | Security checklist | Auth, payments, PII handling, secrets |
| `security-audit` | Deep security audit | Explicit security audit requests |
| `browser-skill` | Browser automation | Website testing, form filling, screenshots |
| `archify` | Architecture diagrams | System analysis, technical discussions |
| `playwright-skill` | E2E testing | Automated browser tests |
| `deployment-patterns` | Docker / deployment | Container changes, CI/CD, infra |
| `docs-writer` | Documentation | README, API docs, ADRs |
| `telegram-bot-builder` | Telegram bots | Any bot task: BotFather, token, polling/webhook, keyboards, FSM, media, payments |
| `telegram-grammy` | Telegram bots | grammY bots, Node/TS telegram, webhookCallback, flood-control |
| `telegram-node-telegram-bot-api` | Telegram bots | node-telegram-bot-api v2, wire-faithful Api, builders, uploads |
| `telegram-bot-i18n` | Telegram bots | multi-language, .ftl, /language, locales |
| `telegram-admin-panel` | Telegram bots | admin panel, /admin menu, broadcast, moderation |
| `telegram-bot-storage` | Telegram bots | SQLite, better-sqlite3, migrations, bot state |
| `telegram-serverless-deploy` | Telegram bots | Vercel/Lambda/Workers webhook, PM2, edge deploy |
| `fastapi-patterns`, `api-design`, `postgres-patterns`, `database-migrations`, `redis-patterns`, `prisma-patterns` | SaaS backend & data | fastapi, REST API, pydantic, postgres, redis, migrations, prisma, ORM, index, rate limit |
| `frontend-patterns`, `react-patterns`, `nextjs-turbopack`, `frontend-ui-engineering`, `frontend-blueprint` | SaaS frontend | next.js, react, app router, turbopack, UI, design system, component, state |
| `tdd-workflow`, `python-testing`, `react-testing`, `e2e-testing`, `playwright-skill`, `reviewer`, `code-review`, `constraint-driven-development` | Testing & quality | tdd, pytest, react testing, e2e, playwright, code review, quality bar, constraints |
| `security-review`, `security-audit` | Security | auth, secrets, PII, vulnerabilities, OWASP, pen test, security audit |
| `deployment-patterns`, `docker-patterns`, `kubernetes-patterns`, `vercel-deploy`, `cloudflare-deploy`, `ci-cd-and-automation` | Deploy & infra | deploy, docker, kubernetes, vercel, cloudflare, CI/CD, pipeline, prod |
| `observability-and-instrumentation`, `sentry`, `performance-optimization`, `core-web-vitals` | Observability & perf | logs, metrics, alerts, sentry, slow page, LCP, INP, CLS, bundle |
| `ai-seo`, `hyperframes` | Growth & media | seo, ai search, video, promo, demo, motion |
| `hyperframes-core`, `hyperframes-cli`, `hyperframes-animation`, `hyperframes-creative`, `hyperframes-keyframes`, `hyperframes-registry`, `hyperframes-studio`, `hyperframes-audio` | Video (hyperframes family) | hyperframes composition, cli, animation, keyframes, registry, render |
| `api-design-principles`, `architecture-patterns`, `async-python-patterns`, `cqrs-implementation`, `event-store-design`, `fastapi-templates`, `microservices-patterns`, `projection-patterns`, `python-anti-patterns`, `python-background-jobs`, `python-code-style`, `python-configuration`, `python-design-patterns`, `python-error-handling`, `python-observability`, `python-packaging`, `python-performance-optimization`, `python-project-structure`, `python-resilience`, `python-resource-management`, `python-testing-patterns`, `python-type-safety`, `saga-orchestration`, `temporal-python-testing`, `uv-package-manager`, `workflow-orchestration-patterns` | Python / FastAPI backend | Python & FastAPI: async, background jobs, API design, architecture, CQRS/saga, packaging, uv |
| `attack-tree-construction`, `sast-configuration`, `security-requirement-extraction`, `stride-analysis-patterns`, `threat-mitigation-mapping`, `distributed-tracing`, `grafana-dashboards`, `prometheus-configuration`, `slo-implementation` | Security & observability | Threat modelling (STRIDE), SAST, attack trees, distributed tracing, Grafana/Prometheus, SLO |
| `billing-automation`, `paypal-integration`, `pci-compliance`, `stripe-integration` | Payments (Stripe / PayPal) | Billing automation, Stripe, PayPal, PCI compliance |
| `stripe-router`, `stripe-billing-context`, `checkout-implementation`, `checkout-conversion`, `stripe-connect`, `usage-based-billing`, `subscription-plan-changes`, `webhook-implementation`, `webhook-reliability`, `stripe-health-dashboard` | Stripe billing & payments | Stripe checkout, subscriptions, Connect, usage-based billing, webhooks, health |
| `mrr-arr-snapshot`, `revenue-forecasting`, `revenue-recognition`, `churn-analysis`, `cohort-retention`, `upsell-expansion`, `customer-360`, `customer-segmentation`, `customer-portal-setup`, `pricing-experiments`, `pricing-products-audit`, `active-subscriptions-audit`, `invoice-revenue-audit`, `past-due-dunning`, `payment-failure-audit`, `email-dunning-setup`, `financial-reconciliation`, `payout-balance-report`, `dispute-refund-audit`, `coupon-promotion-audit`, `card-funding-risk`, `radar-fraud-rules`, `stripe-security-audit`, `stripe-integration-review`, `tax-compliance` | Stripe metrics & revenue ops | MRR/ARR, churn, cohorts, dunning, disputes, Radar, tax, revenue recognition |
| `supabase-auth`, `supabase-database`, `supabase-storage`, `supabase-realtime`, `supabase-edge-functions` | Supabase (auth/data/realtime/edge) | Supabase auth, REST, storage, realtime, edge functions |
| `web-quality-audit` | Performance | Slow pages, lighthouse audits |

## Project-Specific Conventions

### Frontend (`frontend/`)
- Next.js 14+ with App Router
- Supabase for auth and database
- Tailwind CSS for styling
- Skills: `frontend-patterns`, `spec-driven-development`

### Backend (`portal/server/`)
- FastAPI with Pydantic v2
- PostgreSQL via SQLAlchemy / Alembic
- Celery / asyncio workers
- Skills: `backend-patterns`, `api-design`, `database-migrations`

### Automation Workers (`Osint_bot/`, `career-ops/`)
- Python scripts for job scraping and processing
- OTClick browser automation
- Skills: `browser-skill`, `playwright-skill`

### Video Generation (`MoneyPrinterTurbo/`)
- TTS + video assembly pipeline
- Skills: `deployment-patterns`

## Workflow Triggers

When the user says:
- **"plan"** → activate `plan` skill
- **"review"** → activate `reviewer` skill
- **"spec"** or **"write a spec"** → activate `spec-driven-development`
- **"interview me"** → activate `interview-me`
- **"security"** or **"audit"** → activate `security-audit`
- **"diagram"** or **"architecture"** → activate `archify`
- **"test"** or **"TDD"** → activate `tdd-workflow`
- **"deploy"** → activate `deployment-patterns`
- **"browser"** or **"automate"** → activate `browser-skill`
- **"telegram bot"** / **"телеграм-бот"** → activate `telegram-bot-builder`

## Verification Checklist

Before committing any change:
1. `npm run typecheck` or `python -m pyright` — no type errors
2. Run relevant test suite — all green
3. Check `security-review` if touching auth, PII, or secrets
4. Update docs if API surface changed
