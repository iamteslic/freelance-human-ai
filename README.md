# Freelance Human + AI

Личная открытая база знаний по фриланс-задачам: портфолио, тексты кворков, пилотные решения, инструкции и правила. Репозиторий нужен, чтобы быстро восстановить работу на любой машине и чтобы человек или AI-агент мог понять, что уже сделано и как это повторить.

## Зачем это

- Сохранить портфолио, тексты услуг и инструкции в одном месте.
- Не начинать с нуля при переносе на другую ОС или компьютер.
- Дать AI-агенту точку входа: что за задача, какие файлы, как проверить результат.
- Отделить «витрину» от «рабочей кухни»: на площадках публикуются только услуги, а не ссылка на этот репозиторий.

## Быстрый старт

```bash
git clone git@github.com:iamteslic/freelance-human-ai.git
cd freelance-human-ai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
bash scripts/smoke-test.sh
```

Дальше:

1. `kworks/README.md` — какие услуги опубликованы и что с ними делать.
2. `portfolio/README.md` — карточки проектов и примеры.
3. `automation/README.md` — скрипты и команды.
4. `docs/human-ai-workflow.md` — как работать человеку и AI-агенту вместе.
5. `ai-manifest.json` — машинная карта репозитория.
6. `WORKSPACE.md` — где репозиторий лежит локально и как он связан с рабочей папкой.

## Структура

```text
.
├── README.md
├── AGENTS.md                 # инструкции для AI-агентов
├── ai-manifest.json          # машинная карта проектов
├── WORKSPACE.md              # связь локальной папки и GitHub
├── docs/                     # правила, workflow, автоматизация, восстановление
├── portfolio/                # карточки проектов и примеры
├── kworks/                   # опубликованные кворки и черновики
├── automation/               # пилоты, монитор, генераторы изображений
├── projects/                 # исходники полных движков
├── research/                 # аудит ниш и рынка
├── reports/                  # снимки состояния и отчёты
├── templates/                # шаблоны для новых задач
└── scripts/                  # bootstrap и smoke-test
```

## Как найти работу

### Человеку

1. Откройте `kworks/README.md`.
2. Выберите услугу.
3. Перейдите в `portfolio/<номер>/README.md` и `runbook.md`.
4. Запустите автоматизацию из `automation/`.
5. Проверьте результат по чек-листу и отдайте заказчику на площадке.

### AI-агенту

1. Прочитайте `AGENTS.md`.
2. Прочитайте `ai-manifest.json`.
3. Возьмите задачу из `kworks/index.json`.
4. Откройте `portfolio/<slug>/README.md` и `runbook.md`.
5. Используйте `automation/<tool>/`.
6. Проверьте результат и не добавляйте ссылку на репозиторий в карточки на площадках.

## Важное ограничение

Этот репозиторий — личная библиотека решений и шаблонов. Он открыт для изучения и использования, но не предназначен для продвижения на фриланс-площадках.

Пожалуйста, не размещайте ссылку на этот репозиторий в карточках услуг, кворках, портфолио и описаниях на фриланс-биржах. Площадки — это место, где заказчик покупает работу исполнителя, а не готовый шаблон. Когда готовые решения подаются как реклама, это обесценивает труд специалистов и уменьшает пространство для тех, кто хочет разобраться сам. Репозиторий остаётся доступным для тех, кто ищет знания и хочет учиться.

## Что внутри

| Раздел | Что там |
|---|---|
| `portfolio/` | 12 карточек: аудит, почта, доступность, данные, ИИ, безопасность, заявление, hreflang, IoT, Android, Linux, КОМПАС-3D |
| `kworks/` | 9 опубликованных кворков и черновики |
| `automation/` | 8 рабочих проверялок, шаблоны прошивок, bash-скрипты, Android-каркас, монитор |
| `projects/` | исходники AuditLift, MailHealth, AccessCheck, UptimeWatch, LeadForge и sales-сайта |
| `research/` | аудит ~140 запросов Kwork и рынка |
| `reports/` | снимки аккаунта, журнал, отчёты по дням |

## Автоматизация

```bash
python3 automation/website-audit/check.py https://example.com out/audit.json
python3 automation/email-deliverability/check.py example.com out/mail.json
python3 automation/accessibility-audit/check.py https://example.com out/a11y.json
python3 automation/ai-visibility/check.py https://example.com out/ai.json
python3 automation/security-headers/check.py https://example.com out/headers.json
python3 automation/hreflang/check.py https://example.com out/hreflang.json
python3 automation/access-statement/generate.py --out out/statement.html
python3 automation/python-data/clean_csv.py automation/python-data/sample.csv out/clean.csv
```

Подробнее: `docs/automation.md`.

## Восстановление

- `docs/restore.md` — как поднять рабочее место с нуля.
- `docs/human-ai-workflow.md` — как работать человеку и AI-агенту.
- `docs/platform-rules.md` — правила площадки в сжатом виде.
- `docs/security-and-privacy.md` — что нельзя коммитить.

## Лицензии

- Код — MIT (`LICENSE`).
- Тексты, изображения и описания — CC BY 4.0 (`LICENSE-CONTENT`), если не указано иное.
- Демонстрационные примеры не являются реальными клиентскими проектами.

## Статус

Снимок: 2026-12-05. Аккаунт: 9 кворков, 11 новых портфолио, 0 заказов. В репозитории также лежат исходники продуктов и sales-сайта. Это не гарантия заработка, а база для быстрого старта и восстановления.
