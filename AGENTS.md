# Project — Skill Routing & Workflow Guide

This project (Tender Portal) follows the skill-based workflow defined in the parent AGENTS.md.

## Project Context

- **Stack**: Next.js (frontend) + FastAPI (backend) + PostgreSQL + Supabase
- **Key domains**: Job portal automation, OTClick integration, HH.ru scraping, CV generation, salary analytics, internet research
- **Deployment**: Docker Compose, separate frontend/backend/worker services
- **Installed external tools**: agent-reach (Python, 16 platforms), hyperframes (Node.js, HTML→video), openshell (skills only, no sandbox runtime on Windows)
- **Installed MCP servers (Pi `~/.raincode/mcp.json`)**: agent-browser, github, context-mode (context-window optimizer, 11 tools), rea (reverse-engineering, 138 tools)
- **Context-optimization**: `context-mode` MCP sandboxes raw tool output (98% reduction) and keeps session memory in SQLite+FTS5 — use its `ctx_*` tools when reads would blow the context window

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
| `web-quality-audit` | Performance | Slow pages, lighthouse audits |
| `agent-reach` | Internet access (16 platforms) | Research, job board scraping, social media monitoring — Twitter/X, Reddit, YouTube, Bilibili, GitHub, V2EX, RSS, Exa search |
| `telegram-bot-builder` | Telegram bots | Any bot task: BotFather/token, polling vs webhook, keyboards, FSM, media, payments, deployment — aiogram / PTB / Telegraf |
| `telegram-grammy` | Telegram bots | grammY (Node/TS) — bot.on/command, ctx.reply, middleware, webhookCallback adapters |
| `telegram-node-telegram-bot-api` | Telegram bots | node-telegram-bot-api v2 — 1:1 Api, builders, streaming uploads, webhooks |
| `telegram-bot-i18n` | Telegram bots | Multi-language — @grammyjs/i18n, .ftl, /language |
| `telegram-admin-panel` | Telegram bots | Admin panel — /admin, role gate, broadcast, stats |
| `telegram-bot-storage` | Telegram bots | Persistence — better-sqlite3, migrations, repositories |
| `telegram-serverless-deploy` | Telegram bots | Deploy — Vercel/Lambda/Workers webhooks, PM2 |
| `fastapi-patterns`, `api-design`, `postgres-patterns`, `database-migrations`, `redis-patterns`, `prisma-patterns` | SaaS backend & data | fastapi, REST API, pydantic, postgres, redis, migrations, prisma, ORM, index, rate limit |
| `frontend-patterns`, `react-patterns`, `nextjs-turbopack`, `frontend-ui-engineering`, `frontend-blueprint` | SaaS frontend | next.js, react, app router, turbopack, UI, design system, component, state |
| `tdd-workflow`, `python-testing`, `react-testing`, `e2e-testing`, `playwright-skill`, `reviewer`, `code-review`, `constraint-driven-development` | Testing & quality | tdd, pytest, react testing, e2e, playwright, code review, quality bar, constraints |
| `security-review`, `security-audit` | Security | auth, secrets, PII, vulnerabilities, OWASP, pen test, security audit |
| `deployment-patterns`, `docker-patterns`, `kubernetes-patterns`, `vercel-deploy`, `cloudflare-deploy`, `ci-cd-and-automation` | Deploy & infra | deploy, docker, kubernetes, vercel, cloudflare, CI/CD, pipeline, prod |
| `observability-and-instrumentation`, `sentry`, `performance-optimization`, `core-web-vitals` | Observability & perf | logs, metrics, alerts, sentry, slow page, LCP, INP, CLS, bundle |
| `ai-seo`, `hyperframes` | Growth & media | seo, ai search, video, promo, demo, motion |
| `hyperframes-core`, `hyperframes-cli`, `hyperframes-animation`, `hyperframes-creative`, `hyperframes-keyframes`, `hyperframes-registry`, `hyperframes-studio`, `hyperframes-audio` | Video (hyperframes family) | hyperframes composition, cli, animation, keyframes, registry, render |
| `api-design-principles`, `architecture-patterns`, `async-python-patterns`, `cqrs-implementation`, `event-store-design`, `fastapi-templates`, `microservices-patterns`, `projection-patterns`, `python-anti-patterns`, `python-background-jobs`, `python-code-style`, `python-configuration`, `python-design-patterns`, `python-error-handling`, `python-observability`, `python-packaging`, `python-performance-optimization`, `python-project-structure`, `python-resilience`, `python-resource-management`, `python-testing-patterns`, `python-type-safety`, `saga-orchestration`, `temporal-python-testing`, `uv-package-manager`, `workflow-orchestration-patterns` | Python / FastAPI backend | python, fastapi, async, background jobs, celery, api design, architecture patterns, cqrs, saga, packaging, uv |
| `attack-tree-construction`, `sast-configuration`, `security-requirement-extraction`, `stride-analysis-patterns`, `threat-mitigation-mapping`, `distributed-tracing`, `grafana-dashboards`, `prometheus-configuration`, `slo-implementation` | Security & observability | threat model, stride, sast, attack tree, tracing, grafana, prometheus, slo, observability |
| `billing-automation`, `paypal-integration`, `pci-compliance`, `stripe-integration` | Payments (Stripe / PayPal) | billing automation, stripe, paypal, pci compliance, invoices |
| `stripe-router`, `stripe-billing-context`, `checkout-implementation`, `checkout-conversion`, `stripe-connect`, `usage-based-billing`, `subscription-plan-changes`, `webhook-implementation`, `webhook-reliability`, `stripe-health-dashboard` | Stripe billing & payments | stripe, billing, subscription, checkout, connect, usage-based billing, webhook |
| `mrr-arr-snapshot`, `revenue-forecasting`, `revenue-recognition`, `churn-analysis`, `cohort-retention`, `upsell-expansion`, `customer-360`, `customer-segmentation`, `customer-portal-setup`, `pricing-experiments`, `pricing-products-audit`, `active-subscriptions-audit`, `invoice-revenue-audit`, `past-due-dunning`, `payment-failure-audit`, `email-dunning-setup`, `financial-reconciliation`, `payout-balance-report`, `dispute-refund-audit`, `coupon-promotion-audit`, `card-funding-risk`, `radar-fraud-rules`, `stripe-security-audit`, `stripe-integration-review`, `tax-compliance` | Stripe metrics & revenue ops | mrr, arr, churn, cohort, retention, dunning, dispute, radar, tax, revenue recognition |
| `supabase-auth`, `supabase-database`, `supabase-storage`, `supabase-realtime`, `supabase-edge-functions` | Supabase (auth / data / realtime / edge) | supabase, auth, storage buckets, realtime, edge function, RLS |
| `hyperframes` | HTML → video generation | Create product demo videos, animated presentations, data visualization clips from HTML/CSS |
| `openshell-cli` | Agent security sandbox | Run agent operations in isolated sandbox with kernel-level policy enforcement (NVIDIA) |
| `context-mode` | Context-window optimizer (MCP) | When tool output is huge (logs, diffs, dirs) — prefer `ctx_execute`/`ctx_index`+`ctx_search` over raw Read/grep |
| `ponytail-yagni` | YAGNI / lazy-senior mode | Any coding task — push for the smallest complete change; say what was skipped + risk |
| `financial-orchestration` | Multi-agent orchestration pattern | Finance/untrusted-doc workflows needing reader/critic/writer isolation (see `fin-*` subagents) |
| `rea` (MCP) | Reverse engineering (138 tools) | Binary/JS static analysis, decompilation — invoke via `rea` MCP server in Pi |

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
- Skills: `deployment-patterns`, `hyperframes` (HTML-to-video for demos/presentations)

#### Video skill routing & conflict resolution
The installed bundle has one dispatcher (`hyperframes`) plus many narrow
input-type wrappers and two frameworks (HyperFrames, Remotion). Their
descriptions overlap and can all activate on the same phrase, so enforce
these deterministic rules to stop the agent from oscillating:

1. **Single entry point** — for ANY video/animation/motion request, start at
   `hyperframes`. It owns project state, validation, preview, render.
2. **Narrow wrappers activate only on exact input-type match**, never by
default:
   - `product-launch-video` — only for an explicit **commercial/product URL**
     or "promo / launch / feature reveal" brief.
   - `faceless-explainer` — only for "explain this topic / how-to / listicle"
     from **text with no site or footage**.
   - `music-to-video` — only when the **input is an audio/music track**.
   - `pr-to-video` — only when the **input is a GitHub PR/diff**.
   - `talking-head-recut` — only for **graphic overlays** on existing
talking-head footage; `embedded-captions` is the sibling for **subtitles**
     (they do NOT conflict — overlays vs captions).
3. **Framework choice is explicit only**: use **Remotion** (`remotion-video-creation`)
   only if the user asks for React/Remotion or supplies Remotion source;
   otherwise `hyperframes` is the default output framework. `remotion-to-hyperframes`
   is a one-way port and must NOT be used for fresh builds.
4. **`video-editing` is for post-production** of existing footage (FFmpeg/fal.ai/
   Remotion polish). It does not own generation — route generation to `hyperframes`.
5. **Media sourcing**: prefer `fal-ai-media` (cloud gen) / `media-use` (asset
   resolve) over adding a local ComfyUI stack unless offline/local-GPU is a
   hard requirement.

If a request is ambiguous between two video skills, **do not guess** — pick
`hyperframes` and confirm the input type with the user.

### Internet Research & Scraping
- Job board monitoring, social media analysis, competitor research
- Skills: `agent-reach` (16 platforms: Twitter, Reddit, YouTube, Bilibili, GitHub, V2EX, RSS, Exa), `browser-skill`

### Reverse Engineering (`rea` MCP)
- Binary / application / runtime analysis via Ghidra/Hopper bridges, JS & Electron static analysis
- 138 MCP tools registered in Pi — invoke directly, no native engine needed for JS analysis

### Financial Agent Orchestration (`fin-*` subagents)
- 10 orchestrator subagents in `~/.raincode/agents/`: `fin-earnings-reviewer`, `fin-gl-reconciler`, `fin-kyc-screener`, `fin-market-researcher`, `fin-meeting-prep-agent`, `fin-model-builder`, `fin-month-end-closer`, `fin-pitch-agent`, `fin-statement-auditor`, `fin-valuation-reviewer`
- Pattern: orchestrator (no write) → reader (untrusted, schema-only JSON) → critic (verify vs trusted sources) → writer (only leaf with Write)
- Vendor MCP (FactSet/Daloopa) stripped; swap in local skills (`gl-recon`, `kyc-rules`, `earnings-analysis`, `competitive-analysis`, `xlsx-author`)
- Skill: `financial-orchestration` documents the topology + mapping

### Ready-Made Subagents (converted from davila7/wshobson)
- 70 ready-made agents converted to Pi format (`display_name` / `tools` / `pi_web_managed`) from `davila7/claude-code-templates` (424 agents, 29 categories) and `wshobson/agents` (199 agents, has a Pi adapter). Stored in `skills-stack/agents/` (84 total incl. 4 core + 10 `fin-*`), synced to `~/.raincode/agents/`.
- **Research & Data (5)**: `research-orchestrator`, `multi-source-searcher`, `fact-checker`, `report-generator`, `data-researcher`
- **Backend & DB (7)**: `fastapi-pro`, `python-pro`, `backend-architect`, `backend-developer`, `postgres-pro`, `supabase-schema-architect`, `schema-migration-specialist`
- **Quality / Security / Observability (6)**: `tdd-orchestrator`, `test-automator`, `security-auditor`, `threat-modeling-expert`, `observability-engineer`, `performance-engineer`
- **Video / OCR / MCP / Payments / Frontend (8)**: `video-editor`, `audio-mixer`, `document-structure-analyzer`, `ocr-quality-assurance`, `mcp-developer`, `mcp-server-architect`, `payment-integration`, `frontend-developer`
- **Deploy / DevOps / modernization (5)**: `deployment-engineer`, `kubernetes-specialist`, `microservices-architect`, `monitoring-specialist`, `legacy-modernizer`
- **Data & AI (5)**: `data-analyst`, `ml-engineer`, `adr-generator`, `code-tour`, `database-optimizer`
- **Dev team & tools (8)**: `code-architect`, `fullstack-developer`, `test-generator`, `sdd-spec-writer`, `code-reviewer`, `refactoring-specialist`, `debugger`, `performance-profiler`
- **Documentation & advisors (5)**: `technical-writer`, `api-documenter`, `agent-expert`, `knowledge-synthesizer`, `implementation-plan`
- **Security (3)**: `api-security-audit`, `penetration-tester`, `compliance-auditor`
- **Research & business (4)**: `technical-researcher`, `research-synthesizer`, `market-researcher`, `seo-specialist`
- **API / GraphQL / real-time (4)**: `api-architect`, `graphql-architect`, `websocket-engineer`, `event-sourcing-architect`
- **Web / UI / accessibility (5)**: `web-accessibility-checker`, `react-performance-optimizer`, `expert-nextjs-developer`, `screenshot-ui-analyzer`, `accessibility-tester`
- **MCP & git (4)**: `mcp-integration-engineer`, `mcp-testing-engineer`, `git-workflow-manager`, `commit-guardian`
- **Languages / finance / media (7)**: `golang-pro`, `nextjs-developer`, `django-developer`, `risk-manager`, `podcast-editor`, `audio-quality-controller`, `llm-architect`
- **AI specialists & perf (3)**: `prompt-engineer`, `load-testing-specialist`, `text-comparison-validator`
- Conversion notes: `name`→`display_name`; Claude tools→Pi (`Read`→`read`, `Bash`→`bash`, `Glob`→`find`, `Task`→`subagent`, `TodoWrite`→`todo`, `WebFetch`→`web_fetch`); `model` dropped (Pi selects); `<example>`/`<commentary>` noise stripped; descriptions ≤ ~145 chars and bodies ≤ ~7.5 KB to keep context light (agent descriptions are injected into the subagent tool schema every turn).

### Registry of ready-made agents & skills
- `skills-stack/registry/` — full catalog of installable agents + skills, duplicated in git:
  - `catalog.json`: 628 agents (davila7 424 + wshobson 199 + base 84/runtime-only fin-*) + 1231 skills (davila7 917 + wshobson 186 + base 128), each with source, category, description, `installed` flag.
  - `agents.md` / `skills.md`: human-readable indexes grouped by source + category (`✅` = installed).
  - `README.md`: usage + how to regenerate.
- `installed: true` = in `skills-stack/agents/`+`~/.raincode/agents/` (agents) or `skills-stack/skills/`+`~/.agents/skills/` (skills). The rest are cataloged as available-to-install (source URL in `catalog.json`).

## Skill Conflict Resolution

Several installed skills share trigger phrases and will all activate on the same
request. To stop the agent from oscillating, enforce explicit priority in these
clusters. When a request is genuinely ambiguous, pick the highest-priority skill
and confirm intent with the user rather than guessing.

### Code review cluster (HIGH conflict)
All of `reviewer`, `code-review`, `open-code-review`, `the-judge`,
`code-review-and-quality` trigger on "review code / review PR". Priority:
1. **`the-judge`** — when the goal is a **merged/merge-blocking PR verdict posted to GitHub** (needs `gh`; installed).
2. **`open-code-review`** — when the user wants **line-level review via the `ocr` CLI** and/or auto-apply fixes (needs `ocr`; installed).
3. **`reviewer`** — **read-only git/patch review**, bugs P0–P3 + verdict, no writes. Use for the Git Review workflow.
4. **`code-review`** — run **after implementing**, as a self-check (tests/dead code/lint/types).
5. **`code-review-and-quality`** — multi-axis pre-merge assessment when none of the above fits.
Do NOT run two of these for the same change unless the user asks for a second opinion.

### Browser automation cluster (HIGH conflict)
`browser-skill` (bsk CLI, logged-in Chromium), `playwright-skill` (dev-server
testing), and `chrome-devtools` (MCP, debugging) overlap on forms/screenshots/UI.
- Use **`browser-skill`** for **real logged-in user sessions**: fill forms, scrape,
  operate tabs, manual UI tasks.
- Use **`playwright-skill`** for **repeatable E2E tests / automation scripts** (it
  auto-detects dev servers).
- Use **`chrome-devtools`** only for **debugging** (console/network/perf), never for
  full E2E or fill-and-scrape flows.

### Diagram cluster (MEDIUM conflict)
`archify`, `mermaid-studio`, `excalidraw-studio` overlap on "architecture /
sequence diagram".
- **`archify`** — architecture/workflow/sequence/state diagrams as polished standalone
  HTML (default for system/topology/lifecycle visuals).
- **`mermaid-studio`** — when the deliverable is **Mermaid code** (C4/AWS/ERD/ASCII) or
  you must render existing `.mmd`.
- **`excalidraw-studio`** — only when an **Excalidraw `.excalidraw` JSON** file is
  required (whiteboard style).

### Research cluster (MEDIUM conflict)
`agent-reach`, `deep-research`, `research-ops` overlap on "research the web".
- **`agent-reach`** — MANDATORY for **fetching content from specific platforms/URLs**
  (Twitter/X, Reddit, YouTube, Bilibili, LinkedIn/Boss, RSS, GitHub search, etc.); it
  only retrieves, no analysis.
- **`deep-research`** — when the deliverable is a **synthesized cited report** across
  many sources (firecrawl/exa).
- **`research-ops`** — when the user wants an **evidence-first recommendation** built
  from public + local context.
If a platform-specific fetch is involved, `agent-reach` wins over the other two.

### React / frontend cluster (MEDIUM conflict)
`frontend-patterns`, `react-patterns`, `react-best-practices`, `react-performance`,
`react-composition-patterns` all trigger on "React component".
- **`react-composition-patterns`** — component API / composition design decisions.
- **`react-best-practices`** — Vercel **performance** patterns (data fetch, bundle).
- **`react-performance`** — deeper perf optimization beyond the above.
- **`react-patterns`** — general React 18/19 idioms (hooks, boundaries, state).
- **`frontend-patterns`** — broadest Next.js/React umbrella; use only when none of the
  narrower React skills match.
Do NOT load two React skills for one component edit.

### Security cluster (MEDIUM conflict)
`security-review` vs `security-audit`.
- **`security-review`** — lightweight **checklist** while adding auth/secrets/API/PII/
  payments (inline during implementation).
- **`security-audit`** — full **codebase audit / vuln research / pen-test** report (only
  on explicit request).

### Low-conflict (no rule needed)
- **Docs**: `docs-writer` (how-to/README/guides) vs `documentation-and-adrs` (ADRs) —
  ADRs are clearly scoped.
- **Web quality**: `web-quality-audit` orchestrates `core-web-vitals`/`seo` for focused
  areas; `web-best-practices`/`web-accessibility` are not installed.
- **TDD**: `tdd-workflow` and `test-driven-development` are near-synonyms — use either,
  prefer `tdd-workflow` (has plan-file contract).

When the user says:
- **"plan"** → activate `plan` skill
- **"spec"** or **"write a spec"** → activate `spec-driven-development`
- **"interview me"** → activate `interview-me`
- **"security"** or **"audit"** → activate `security-audit` (lightweight inline checklist while coding → `security-review`)
- **"diagram"** or **"architecture"** → activate `archify` (default) — see diagram cluster rules for `mermaid-studio`/`excalidraw-studio`
- **"test"** or **"TDD"** → activate `tdd-workflow`
- **"deploy"** → activate `deployment-patterns`
- **"browser"** or **"automate"** → activate `browser-skill` (E2E scripts → `playwright-skill`; debug only → `chrome-devtools`)
- **"review"** / **"review PR"** → activate a code-review skill per the Code review cluster priority in Skill Conflict Resolution (default `reviewer` for read-only; `the-judge` to post a GitHub verdict)
- **"research"** / **"search the web"** / **"look up"** / **"调研报告"** → activate `agent-reach` (platform fetch) — see research cluster rules for when `deep-research`/`research-ops` apply instead
- **"video"** / **"make a video"** / **"demo video"** → activate `hyperframes` (dispatcher; see Video skill routing rules in Video Generation — narrow wrappers only on exact input-type match, Remotion only when explicitly requested)
- **"sandbox"** / **"secure agent runtime"** → activate `openshell-cli`
- **"ponytail"** / **"yagni"** / **"keep it minimal"** → activate `ponytail-yagni`
- **"reverse"** / **"binary"** / **"decompile"** → use `rea` MCP
- **"financial orchestration"** / **"gl-reconciler"** / **"kyc-screener"** → spawn `fin-*` subagent (see `financial-orchestration`)

## Verification Checklist

Before committing any change:
1. `npm run typecheck` or `python -m pyright` — no type errors
2. Run relevant test suite — all green
3. Check `security-review` if touching auth, PII, or secrets
4. Update docs if API surface changed
