# Freelance Human + AI

Переносимая база знаний по фриланс-работе: портфолио, кворки, автоматизация, продукты, правила и инструкции. Репозиторий не привязан к конкретному компьютеру: его можно клонировать на любую машину и открыть человеку или AI-агенту.

## Начните здесь

- Человеку: [`START-HERE.md`](START-HERE.md)
- AI-агенту: [`AGENT_PROMPT.md`](AGENT_PROMPT.md) и [`AGENTS.md`](AGENTS.md)
- Машинная карта: [`ai-manifest.json`](ai-manifest.json)
- Карта репозитория: [`docs/repo-map.md`](docs/repo-map.md)

Короткий промпт для нового чата:

```text
Прочитай START-HERE.md и AGENT_PROMPT.md в
https://github.com/iamteslic/freelance-human-ai
и работай как агент, описанный там. Не добавляй ссылку на репозиторий
в карточки услуг и кворки на фриланс-площадках.
```

## Быстрый старт

```bash
git clone git@github.com:iamteslic/freelance-human-ai.git
cd freelance-human-ai
bash scripts/bootstrap.sh
```

Если SSH недоступен:

```bash
git clone https://github.com/iamteslic/freelance-human-ai.git
```

## Структура

```text
.
├── START-HERE.md             # точка входа
├── AGENT_PROMPT.md           # готовые промпты для AI
├── AGENTS.md                 # правила для AI-агентов
├── ai-manifest.json          # машинная карта
├── WORKSPACE.md              # локальная папка и GitHub
├── docs/                     # playbook и правила
├── portfolio/                # карточки работ
├── kworks/                   # кворки и черновики
├── automation/               # проверялки и шаблоны
├── projects/                 # исходники продуктов
├── research/                 # исследование ниш
├── reports/                  # снимки аккаунта и журнал
├── templates/                # шаблоны
└── scripts/                  # bootstrap, smoke-test, проверки
```

## Что внутри

| Раздел | Что там |
|---|---|
| `portfolio/` | 12 карточек: аудит, почта, доступность, данные, ИИ, безопасность, заявление, hreflang, IoT, Android, Linux, КОМПАС-3D |
| `kworks/` | 9 кворков и черновики |
| `automation/` | 8 проверялок, шаблоны прошивок, bash-скрипты, Android-каркас, монитор |
| `projects/` | исходники AuditLift, MailHealth, AccessCheck, UptimeWatch, LeadForge и sales-сайта |
| `research/` | аудит запросов Kwork и рынка |
| `reports/` | снимки аккаунта, журнал, отчёты по дням |
| `docs/` | Kwork, GitHub, портфолио, исследования, расширение, troubleshooting |

## Как найти работу

### Человеку

1. `kworks/README.md` — какие услуги опубликованы.
2. `portfolio/README.md` — примеры работ.
3. `portfolio/<slug>/README.md` и `runbook.md` — что входит и как выполнять.
4. `automation/<tool>/` — команды.
5. Проверить результат и отдать заказчику.

### AI-агенту

1. `AGENT_PROMPT.md`
2. `AGENTS.md`
3. `ai-manifest.json`
4. `kworks/index.json`
5. `portfolio/index.json`
6. `automation/index.json`

## Docs

| Файл | О чём |
|---|---|
| `docs/kwork-playbook.md` | аккаунт, кворки, портфолио, заказы, цены |
| `docs/kwork-publishing-walkthrough.md` | пошаговая публикация кворка |
| `docs/kwork-category-map.md` | рубрики, ID, конкуренция |
| `docs/portfolio-playbook.md` | как пополнять портфолио |
| `docs/github-playbook.md` | Git/GitHub, коммиты, push |
| `docs/research-playbook.md` | как искать ниши |
| `docs/expansion-playbook.md` | как добавлять направления |
| `docs/agent-handoff.md` | как передать задачу новому агенту |
| `docs/troubleshooting.md` | частые ошибки |
| `docs/glossary.md` | термины |
| `docs/quality-checklist.md` | чек-листы |
| `docs/restore.md` | восстановление |
| `docs/security-and-privacy.md` | безопасность |

## Проверки

```bash
bash scripts/smoke-test.sh
python3 scripts/check-links.py
python3 scripts/check-sensitive.py
```

Или:

```bash
make check
```

`check-sensitive.py` ищет абсолютные пути, реальные контакты, секреты и артефакты.

## Важное ограничение

Этот репозиторий — личная библиотека решений и шаблонов. Он открыт для изучения и использования, но не предназначен для продвижения на фриланс-площадках.

Пожалуйста, не размещайте ссылку на этот репозиторий в карточках услуг, кворках, портфолио и описаниях на фриланс-биржах. Площадки — это место, где заказчик покупает работу исполнителя, а не готовый шаблон. Когда готовые решения подаются как реклама, это обесценивает труд специалистов и уменьшает пространство для тех, кто хочет разобраться сам. Репозиторий остаётся доступным для тех, кто ищет знания и хочет учиться.

## Лицензии

- Код — MIT (`LICENSE`).
- Тексты, изображения и описания — CC BY 4.0 (`LICENSE-CONTENT`), если не указано иное.
- Демонстрационные примеры не являются реальными клиентскими проектами.

## Статус

Снимок: 2026-12-05. Аккаунт: 9 кворков, 11 новых портфолио, 0 заказов. Это не гарантия заработка, а база для быстрого старта и восстановления.
