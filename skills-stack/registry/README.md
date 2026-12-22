# Реестр готовых агентов и скилов

Каталог всех доступных для использования **агентов (субагентов Pi)** и **скилов**, которые можно
подключить к этому проекту. Реестр существует в двух формах:

- `catalog.json` — машиночитаемый полный каталог (618 агентов + 1231 скил) с источником,
  категорией, описанием и статусом установки.
- `agents.md` / `skills.md` — человекочитаемые индексы, сгруппированные по источнику и категории.
  Легенда: ✅ = установлен в `skills-stack/agents/` или `skills-stack/skills/` (и продублирован в
  runtime: `~/.raincode/agents/`, `~/.agents/skills/`), `·` = доступен для установки.

## Источники

| Источник | Агенты | Скилы | Репозиторий |
|---|---|---|---|
| davila7/claude-code-templates | 424 | 917 | https://github.com/davila7/claude-code-templates |
| wshobson/agents | 199 | 186 | https://github.com/wshobson/agents |
| base (наш skills-stack) | 84 | 128 | https://github.com/altpluscgamer-art/skills-stack |
| runtime (установлено) | 84 | 606 | `~/.raincode/agents/`, `~/.agents/skills/` |

> `catalog.json` содержит и те агенты/скилы, что не установлены — их можно поставить по `url`
> (davila7/wshobson) или взять из исходного каталога. Установка новых — отдельная операция
> (конвертация в формат Pi + регистрация), реестр не выполняет её автоматически.

## Как пользоваться

1. Открыть `agents.md` или `skills.md`, найти нужную категорию (например `security`, `deploy`,
   `deep-research-team`, `stripe`).
2. ✅ — уже доступен ассистенту. `·` — см. `catalog.json` → `url` для исходника.
3. Для установки нового агента: конвертировать исходный `.md` в формат Pi (`display_name`,
   `description`, `tools`, `pi_web_managed`), положить в `skills-stack/agents/`, добавить в
   `manifest.json` (`pi_agents`), синхронизировать в `~/.raincode/agents/`, закоммитить.

## Статус на текущий момент

- **Агентов установлено:** 84 (4 core + 10 `fin-*` + 70 из davila7/wshobson).
- **Скилов в git:** 128 (8 telegram + skill-router + 41 SaaS/video + 40 Stripe/Supabase +
  39 wshobson).
- **Скилов в runtime (`~/.agents/skills/`):** 606.

## Обновление реестра

Реестр пересобирается из:
- `/tmp/regfetch/catalog_agents.json` + `/tmp/regfetch/catalog_skills.json` (каталоги davila7/wshobson),
- `skills-stack/agents/*.md` и `skills-stack/skills/*/SKILL.md` (база).

После изменения набора агентов/скилов в `skills-stack/` перегенерировать `catalog.json` и индексы.
