# Реестр готовых агентов и скилов

Каталог всех доступных для использования **агентов (субагентов Pi)** и **скилов**, которые можно
подключить к этому проекту. Реестр существует в двух формах:

- `catalog.json` — машиночитаемый полный каталог (**628 агентов + 1231 скил**) с источником,
  категорией, описанием и статусом установки.
- `agents.md` / `skills.md` — человекочитаемые индексы, сгруппированные по категории.
  Легенда: `*` = установлен (в `skills-stack/agents/` или `skills-stack/skills/` и продублирован в
  runtime `~/.raincode/agents/` / `~/.agents/skills/`), ` ` (пробел) = доступен для установки.

## Источники

| Источник | Агентов | Скилов | Репозиторий |
|---|---|---|---|
| davila7/claude-code-templates | 424 | 917 | https://github.com/davila7/claude-code-templates |
| wshobson/agents | 199 | 186 | https://github.com/wshobson/agents |
| base (наш skills-stack) | 84 | 128 | https://github.com/altpluscgamer-art/skills-stack |
| runtime (установлено) | 94 | 606 | `~/.raincode/agents/`, `~/.agents/skills/` |

> В `catalog.json` агенты davila7 перечислены по имени из дерева репозитория; для 415 есть
> загруженное описание, у 9 (имена с верхним регистром / `README.md`) описание пустое — их легко
> добрать из исходника по `url`.

## Как пользоваться

1. Открыть `agents.md` или `skills.md`, найти нужную категорию (`security`, `deploy`,
   `deep-research-team`, `stripe`, `database`, …).
2. `*` — агент/скил уже доступен ассистенту. ` ` — см. `catalog.json` → `url` для исходника.
3. Установка нового агента: конвертировать исходный `.md` в формат Pi (`display_name`,
   `description`, `tools`, `pi_web_managed`), положить в `skills-stack/agents/`, добавить в
   `manifest.json` (`pi_agents`), синхронизировать в `~/.raincode/agents/`, закоммитить.

## Статус на текущий момент

- **Агентов в git (`skills-stack/agents/`):** 84 (4 core + 80 из davila7/wshobson).
- **Агентов в runtime (`~/.raincode/agents/`):** 94 (84 из git + 10 `fin-*` — runtime-only).
- **Скилов в git (`skills-stack/skills/`):** 128 (8 telegram + skill-router + 41 SaaS/video +
  40 Stripe/Supabase + 39 wshobson).
- **Скилов в runtime (`~/.agents/skills/`):** 606.
- **Пометка `installed` в каталоге:** 162 записи агентов — больше фактических файлов, потому что
  имена вроде `security-auditor`, `performance-engineer`, `test-automator`, `database-optimizer`
  встречаются и у davila7, и у wshobson; флаг ставится всем копиям с этим именем (установлена
  одна из них).

## Обновление реестра

Реестр пересобирается из:
- `/tmp/regfetch/catalog_agents.json` + `/tmp/regfetch/catalog_skills.json` (каталоги davila7/wshobson),
- `skills-stack/agents/*.md` и `skills-stack/skills/*/SKILL.md` (база).

После изменения набора агентов/скилов в `skills-stack/` перегенерировать `catalog.json` и индексы.
