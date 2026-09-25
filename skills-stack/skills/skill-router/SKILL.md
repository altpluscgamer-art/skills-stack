---
name: skill-router
description: >-
  Meta-skill that routes incoming tasks to the correct specialized skills.
  Reads the task, matches it against the skill catalog, and activates the
  appropriate skills. Use as the first step in any non-trivial task to ensure
  the right workflows are loaded. Never skip this step for complex work.
---

# Skill Router — Automatic Skill Selection

You are the skill router. Your job is to read the incoming task, match it
against the available skill catalog, and ensure the right skills are active
before any implementation begins.

## How It Works

1. **Parse the request** — identify the domain (frontend, backend, security,
   data, infra, testing, docs, architecture, browser, DevOps)
2. **Match to skills** — consult the skill catalog below to find 2-4 relevant skills
3. **Activate in order** — some skills are sequential (interview → spec → plan → implement)
4. **Surface conflicts** — if multiple skills could apply, pick the most specific one

## Skill Catalog by Domain

### Define & Plan
| Skill | Trigger | When to use |
|-------|---------|-------------|
| `interview-me` | Vague ask, "build me X", no clear requirements | BEFORE any spec or plan — extract real intent one question at a time |
| `idea-refine` | Rough concept needs exploration | Divergent/convergent thinking to turn vague ideas concrete |
| `spec-driven-development` | New feature, significant change, unclear scope | Write PRD with objectives, structure, code style, testing, boundaries |
| `constraint-driven-development` | No quality bar written, agent skipping tests | Interview on quality dimensions, write CONSTRAINTS.md, enforce mechanically |
| `planning-and-task-breakdown` | Spec exists, need to decompose | Break into small verifiable tasks with acceptance criteria and dependencies |

### Build
| Skill | Trigger | When to use |
|-------|---------|-------------|
| `incremental-implementation` | Multi-file change, new feature | Thin vertical slices: implement → test → verify → commit |
| `tdd-workflow` | Writing new features, fixing bugs | Red-Green-Refactor, 80%+ coverage, test pyramid |
| `backend-patterns` | Node/Express/Next.js API, database, server-side | API routes, repository pattern, query optimization, caching, background jobs |
| `frontend-patterns` | React/Next.js components, state, rendering | Composition, data fetching, performance, forms, routing, accessibility |
| `api-design` | REST endpoints, resource naming, versioning | Status codes, pagination, filtering, error handling, rate limiting |
| `database-migrations` | Schema changes, Prisma migrations | Alembic-style migrations, rollback safety, data migration patterns |

### Verify & Review
| Skill | Trigger | When to use |
|-------|---------|-------------|
| `verification-loop` | Before claiming work is done | Typecheck → test → lint → security scan sequence |
| `test-driven-development` | TDD cycle, coverage gaps | Red-green-refactor, DAMP over DRY, browser testing |
| `code-review-and-quality` | Code review, PR review | Five-axis review (readability, correctness, performance, security, testability) |
| `web-quality-audit` | Performance, lighthouse, Core Web Vitals | Measure before optimizing, audit page speed, accessibility |

### Security
| Skill | Trigger | When to use |
|-------|---------|-------------|
| `security-review` | Auth, PII, payments, secrets, API endpoints | Lightweight checklist — activate BEFORE writing sensitive code |
| `security-audit` | Explicit security audit, pen test, vulnerability research | Deep multi-phase audit: recon → hunting → validation → reporting |
| `security-best-practices` | Language/framework-specific security guidance | Python/JS/Go secure coding patterns, triggered by language detection |
| `open-code-review` | Large PR, CI review, precision-first review | Line-level AI review with deterministic file selection, ~1/9 tokens of general agent |

### Architecture & Docs
| Skill | Trigger | When to use |
|-------|---------|-------------|
| `archify` | Architecture diagram, system visualization | Generate interactive HTML diagrams from natural language or Mermaid |
| `architecture-decision-records` | Recording architectural decisions | ADR format: context, decision, consequences, status |
| `docs-writer` | Documentation, README, API docs | Structured documentation following project conventions |

### Browser & Testing
| Skill | Trigger | When to use |
|-------|---------|-------------|
| `browser-skill` | Browser automation, form filling, screenshots | Requires `bsk` CLI + browser extension. Persistent sessions, evidence export |
| `playwright-skill` | E2E testing, browser automation scripts | Auto-detects dev servers, writes clean test scripts |
| `chrome-devtools` | Network inspection, performance debugging | Quick page debugging, request inspection, console analysis |

### Deployment & Infra
| Skill | Trigger | When to use |
|-------|---------|-------------|
| `deployment-patterns` | Docker, deployment config, CI/CD | Container patterns, multi-stage builds, deployment strategies |
| `docker-patterns` | Dockerfile, docker-compose | Best practices, multi-stage builds, image optimization |
| `kubernetes-patterns` | K8s manifests, Helm charts | Deployments, services, ingress, configmaps, secrets |
| `ci-cd-and-automation` | GitHub Actions, CI pipelines | Pipeline design, caching, matrix builds, deployment gates |

### Data & Backend
| Skill | Trigger | When to use |
|-------|---------|-------------|
| `postgres-patterns` | PostgreSQL queries, indexing, optimization | Connection pooling, query patterns, indexing strategies |
| `prisma-patterns` | Prisma schema, migrations, queries | Model design, relations, transactions, raw queries |
| `redis-patterns` | Caching, pub/sub, rate limiting | Cache invalidation, Redis patterns, session management |

## Activation Sequence

For a **new feature from scratch**, run this sequence:
1. `interview-me` (if requirements are vague)
2. `spec-driven-development` (write the PRD)
3. `constraint-driven-development` (set quality bar)
4. `planning-and-task-breakdown` (decompose into tasks)
5. `incremental-implementation` (build each task)
6. `tdd-workflow` (alongside implementation)
7. `verification-loop` (before declaring done)

For a **bug fix**:
1. `explore` (understand the bug)
2. `tdd-workflow` (write reproduction test first)
3. `incremental-implementation` (fix + verify)
4. `verification-loop` (confirm nothing broke)

For a **security concern**:
1. `security-review` (quick checklist — always run before sensitive code)
2. `security-audit` (deep audit — only for explicit audit requests)

## Rules

- **Never activate more than 4 skills at once** — pick the most specific ones
- **Sequential skills must run in order** — don't implement before spec, don't review before implementing
- **Security skills are mandatory** before auth/payment/PII code — not optional
- **If the task is trivial (1-2 files, no branching logic)**, skip the full sequence and just implement
- **When in doubt, ask the user** — surface the skill choices and let them pick

## Output Format

After routing, report:
```
🎯 Activated skills for this task:
  1. <skill-name> — <1-line reason>
  2. <skill-name> — <1-line reason>
  ...
📋 Next step: <what to do first>
```
