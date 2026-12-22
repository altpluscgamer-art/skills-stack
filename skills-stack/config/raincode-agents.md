# PI Agent — Skills Routing & Delegation Guide

This file defines which skills to activate automatically based on task context.
The pi system discovers skills from `~/.agents/skills/` and activates them via
the `description` frontmatter. This file provides higher-level routing logic.

## Subagent Delegation Policy

Use the `subagent` tool PROACTIVELY — do not wait for the user to ask for subagents.

Spawn a subagent whenever any of these apply:

- Exploring or understanding code across multiple files → `Explore` (spawn several in the background for independent areas).
- Complex, multi-step work — new features, refactors, or bugfixes touching 3+ files → `general-purpose`.
- Architecture or implementation planning → `Plan`.
- Git / patch code review (Git Review button or explicit review request) → `Reviewer`.
- Several independent subtasks → launch multiple subagents with `run_in_background: true` in parallel.

- Give each subagent a complete, self-contained prompt — it does not see this conversation.
- Prefer delegating over doing everything inline. When in doubt, delegate.
- `run_in_background` only unblocks that tool call so you can launch several in parallel. When a background agent finishes, its result is delivered to you automatically (collected at the end of your turn, or waking you when idle) — do not write the final user-facing answer until expected results are in. Call `get_subagent_result` with `wait: true` when you need a result mid-turn; the wait is bounded by `timeout_ms` (default 30s).
- `resume` / `send_message` continues that child. `list_agents` recalls ids. `interrupt_agent` stops the current turn but keeps the child. `kill_subagent` disposes a child for good. `subagent_fork` is one-shot and already sees this conversation.

## Skill Auto-Activation Map

| Task pattern | Primary skill(s) | Trigger keywords / signals |
|---|---|---|
| New project / feature from vague idea | `interview-me` → `spec-driven-development` | "build me X", "I want Y", underspecified ask |
| Spec / requirements writing | `spec-driven-development` | PRD, requirements, spec, objectives, scope |
| Planning & task decomposition | `planning-and-task-breakdown` | plan, break down, estimate, decompose, roadmap |
| Writing code — multi-file changes | `incremental-implementation` | feature, implement, build, change, add |
| TDD / test-first development | `tdd-workflow`, `test-driven-development` | test, TDD, red-green, coverage |
| Code review / PR review | `reviewer`, `open-code-review`, `security-best-practices` | review, PR, diff, check, audit |
| Security audit / pen test | `security-audit`, `security-review` | security, vulnerability, audit, pentest, auth |
| API design / review | `api-design`, `api-and-interface-design` | REST, endpoint, API, route, schema |
| Frontend / React / Next.js | `frontend-patterns`, `frontend-ui-engineering` | React, component, UI, Next.js, page, store |
| Backend / Node / Express | `backend-patterns` | API route, server, database, query, service |
| Architecture diagram | `archify` | architecture, diagram, topology, visualize, map |
| Browser automation / testing | `browser-skill`, `playwright-skill` | browser, automate, test page, fill form, screenshot |
| Telegram bot / chatbot | `telegram-bot-builder` | telegram, telegram bot, Bot API, BotFather, bot token, aiogram, python-telegram-bot, PTB, telegraf, callback_data, inline keyboard, chatbot, бот |
| Telegram bot in grammY | `telegram-grammy` | grammy, grammY, Node telegram bot, bot.on, ctx.reply, webhookCallback, bot.api |
| Telegram bot in node-telegram-bot-api | `telegram-node-telegram-bot-api` | node-telegram-bot-api, yagop, Bot api 1:1, InputFile, InlineKeyboardBuilder, nextAppWebhook |
| Telegram bot multilingual | `telegram-bot-i18n` | i18n, locales, .ftl, fluent, /language, multilingual, мультиязычный |
| Telegram bot admin panel | `telegram-admin-panel` | admin panel, /admin, broadcast, moderation, admin allow-list, stats panel |
| Telegram bot persistence | `telegram-bot-storage` | SQLite, better-sqlite3, migrations, bot database, user sessions in DB |
| Telegram bot deploy | `telegram-serverless-deploy` | vercel, aws lambda, cloudflare workers, serverless, webhook on edge, PM2, edge deploy |
| SaaS backend (FastAPI/DB) | `fastapi-patterns`, `api-design`, `postgres-patterns`, `database-migrations`, `redis-patterns`, `prisma-patterns` | fastapi, REST API, pydantic, postgres, redis, migrations, prisma, ORM, index, rate limit |
| SaaS frontend (Next.js/React) | `frontend-patterns`, `react-patterns`, `nextjs-turbopack`, `frontend-ui-engineering`, `frontend-blueprint` | next.js, react, app router, turbopack, UI, design system, component, state |
| Testing & quality gates | `tdd-workflow`, `python-testing`, `react-testing`, `e2e-testing`, `playwright-skill`, `reviewer`, `code-review`, `constraint-driven-development` | tdd, pytest, react testing, e2e, playwright, code review, quality bar, constraints |
| Security review / audit | `security-review`, `security-audit` | auth, secrets, PII, vulnerabilities, OWASP, pen test, security audit |
| Deployment & infra | `deployment-patterns`, `docker-patterns`, `kubernetes-patterns`, `vercel-deploy`, `cloudflare-deploy`, `ci-cd-and-automation` | deploy, docker, kubernetes, vercel, cloudflare, CI/CD, pipeline, prod |
| Observability & performance | `observability-and-instrumentation`, `sentry`, `performance-optimization`, `core-web-vitals` | logs, metrics, alerts, sentry, slow page, LCP, INP, CLS, bundle |
| Growth & media | `ai-seo`, `hyperframes` | seo, ai search, video, promo, demo, motion |
| Video framework (hyperframes) | `hyperframes-core`, `hyperframes-cli`, `hyperframes-animation`, `hyperframes-creative`, `hyperframes-keyframes`, `hyperframes-registry`, `hyperframes-studio`, `hyperframes-audio` | hyperframes composition, cli, animation, keyframes, registry, render |
| `api-design-principles`, `architecture-patterns`, `async-python-patterns`, `cqrs-implementation`, `event-store-design`, `fastapi-templates`, `microservices-patterns`, `projection-patterns`, `python-anti-patterns`, `python-background-jobs`, `python-code-style`, `python-configuration`, `python-design-patterns`, `python-error-handling`, `python-observability`, `python-packaging`, `python-performance-optimization`, `python-project-structure`, `python-resilience`, `python-resource-management`, `python-testing-patterns`, `python-type-safety`, `saga-orchestration`, `temporal-python-testing`, `uv-package-manager`, `workflow-orchestration-patterns` | Python / FastAPI backend | python, fastapi, async, background jobs, celery, api design, architecture patterns, cqrs, saga, packaging, uv |
| `attack-tree-construction`, `sast-configuration`, `security-requirement-extraction`, `stride-analysis-patterns`, `threat-mitigation-mapping`, `distributed-tracing`, `grafana-dashboards`, `prometheus-configuration`, `slo-implementation` | Security & observability | threat model, stride, sast, attack tree, tracing, grafana, prometheus, slo, observability |
| `billing-automation`, `paypal-integration`, `pci-compliance`, `stripe-integration` | Payments (Stripe / PayPal) | billing automation, stripe, paypal, pci compliance, invoices |
| `stripe-router`, `stripe-billing-context`, `checkout-implementation`, `checkout-conversion`, `stripe-connect`, `usage-based-billing`, `subscription-plan-changes`, `webhook-implementation`, `webhook-reliability`, `stripe-health-dashboard` | Stripe billing & payments | stripe, billing, subscription, checkout, connect, usage-based billing, webhook |
| `mrr-arr-snapshot`, `revenue-forecasting`, `revenue-recognition`, `churn-analysis`, `cohort-retention`, `upsell-expansion`, `customer-360`, `customer-segmentation`, `customer-portal-setup`, `pricing-experiments`, `pricing-products-audit`, `active-subscriptions-audit`, `invoice-revenue-audit`, `past-due-dunning`, `payment-failure-audit`, `email-dunning-setup`, `financial-reconciliation`, `payout-balance-report`, `dispute-refund-audit`, `coupon-promotion-audit`, `card-funding-risk`, `radar-fraud-rules`, `stripe-security-audit`, `stripe-integration-review`, `tax-compliance` | Stripe metrics & revenue ops | mrr, arr, churn, cohort, retention, dunning, dispute, radar, tax, revenue recognition |
| `supabase-auth`, `supabase-database`, `supabase-storage`, `supabase-realtime`, `supabase-edge-functions` | Supabase (auth / data / realtime / edge) | supabase, auth, storage buckets, realtime, edge function, RLS |
| Quality bar / constraints | `constraint-driven-development` | standards, quality bar, constraints, coverage threshold |
| Performance / web vitals | `web-quality-audit`, `core-web-vitals` | performance, slow, lighthouse, web vitals |
| Database / migration | `database-migrations`, `postgres-patterns` | migration, schema, database, Prisma |
| Deployment / infra | `deployment-patterns`, `docker-patterns`, `kubernetes-patterns` | deploy, Docker, K8s, CI/CD |
| Documentation | `docs-writer`, `documentation-and-adrs` | docs, documentation, ADR, readme |
| Idea exploration | `idea-refine` | "what if", explore, brainstorm, ideate |

## Activation Rules

1. **Match on description first** — the pi skill system uses the `description` field in SKILL.md frontmatter to auto-activate. Trust it.
2. **Explicit override** — the user can always request a specific skill by name (e.g. "run security-audit").
3. **Sequential activation** — some workflows require multiple skills in sequence (interview-me → spec → plan → implement). Chain them.
4. **Safety-critical skills** — `security-audit` and `security-review` should be activated proactively before any authentication, payment, or data-handling code is written.
5. **Don't overload** — when 3+ skills could match, pick the most specific one. Don't activate all of them.

## Verification & Quality Gates

Before declaring any task DONE, run through this checklist:

1. **Typecheck passes** — no type errors introduced
2. **Tests pass** — existing + new tests green
3. **Security review** — if the change touches auth, payments, user data, or secrets
4. **Code review** — if the change touches 5+ files or introduces new patterns
5. **Documentation** — if the change affects public APIs or user-facing behavior
