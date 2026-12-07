# Карта репозитория

## Верхний уровень

| Путь | Назначение |
|---|---|
| `START-HERE.md` | точка входа для человека и AI-агента |
| `AGENT_PROMPT.md` | готовые промпты для нового чата |
| `README.md` | обзор репозитория |
| `AGENTS.md` | правила для AI-агентов |
| `ai-manifest.json` | машинная карта: entrypoints, проекты, кворки, автоматизация |
| `WORKSPACE.md` | как устроена локальная папка и GitHub |
| `docs/` | playbook и правила |
| `portfolio/` | карточки работ |
| `kworks/` | кворки и черновики |
| `automation/` | проверялки и шаблоны |
| `projects/` | исходники продуктов |
| `research/` | исследование ниш |
| `reports/` | снимки аккаунта и журнал |
| `templates/` | шаблоны |
| `scripts/` | bootstrap, smoke-test, проверки |

## portfolio/

Одна папка = одна услуга/пример. Внутри:

- `README.md` — что продаём, что входит, что нужно от заказчика, ссылка на кворк;
- `runbook.md` — как выполнять;
- `images/` — обложки и примеры;
- `*.pdf` — демо-отчёт, если есть.

Индекс: `portfolio/README.md`, машинный индекс: `portfolio/index.json`.

## kworks/

Одна папка = один кворк. Внутри:

- `README.md` — статус, цена, ссылка на Kwork, ссылка на портфолио, автоматизация и полный текст;
- `checklist.md` — что проверить перед публикацией/обновлением.

Черновики: `kworks/drafts/`.

Индекс: `kworks/README.md`, машинный индекс: `kworks/index.json`.

## automation/

Лёгкие пилоты для быстрого выполнения:

- `website-audit/`
- `email-deliverability/`
- `accessibility-audit/`
- `python-data/`
- `ai-visibility/`
- `security-headers/`
- `access-statement/`
- `hreflang/`
- `iot-robotics/`
- `linux-automation/`
- `android-app/`
- `monitor/`
- `image-tools/`
- `pdf-tools/`

Индекс: `automation/README.md`, машинный: `automation/index.json`.

## projects/

Полные движки продуктов:

- `auditlift/`
- `mailhealth/`
- `accesscheck/`
- `uptimewatch/`
- `leadforge/`
- `site/`

`automation/` — быстрые пилоты, `projects/` — полноценные продукты. Не дублируйте код без необходимости.

## research/ и reports/

- `research/niche-audit.md` — аудит запросов Kwork, низкоконкурентные ниши.
- `research/market.md` — рынок и стратегия.
- `reports/account-state.md` — снимок аккаунта (не живые данные).
- `reports/journal.md` — журнал.
- `reports/day-*.md` — отчёты по этапам.

## docs/

| Файл | О чём |
|---|---|
| `living-repo.md` | правило пополнения репозитория после каждой задачи |
| `platforms-and-payments.md` | площадки и платёжные маршруты |
| `platform-onboarding.md` | онбординг новой площадки |
| `international-first-order.md` | первый иностранный заказ |
| `payment-strategy.md` | стратегия платежей |
| `payment-intermediaries.md` | посредники и комиссии |
| `platform-payment-flows.md` | потоки денег на зарубежных биржах |
| `platform-payment-pairs.md` | связки биржа + вывод |
| `how-to-use.md` | как пользоваться |
| `human-ai-workflow.md` | человек + AI |
| `automation.md` | команды |
| `platform-rules.md` | правила площадки |
| `platform-rules-full.md` | полная выжимка |
| `kwork-playbook.md` | операционная работа с Kwork |
| `kwork-category-map.md` | рубрики и ID |
| `kwork-publishing-walkthrough.md` | пошаговая публикация |
| `kwork-workspace.md` | ежедневный цикл |
| `portfolio-playbook.md` | портфолио |
| `github-playbook.md` | Git/GitHub |
| `research-playbook.md` | поиск ниш |
| `expansion-playbook.md` | новые направления |
| `agent-handoff.md` | передача задачи |
| `troubleshooting.md` | ошибки |
| `glossary.md` | термины |
| `quality-checklist.md` | проверки |
| `delivery-checklist.md` | сдача заказа |
| `index-schema.md` | схема JSON-индексов |
| `restore.md` | восстановление |
| `security-and-privacy.md` | безопасность |
