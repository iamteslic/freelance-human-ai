# Локальная структура и GitHub

## Главное

Корень репозитория — это и есть рабочая папка:

`/home/iamteslic/Загрузки/bussines_idea_plan_solution`

Внутри больше нет вложенной копии `freelance-human-ai/` и нет отдельной рабочей папки `kwork/`. Всё лежит в одном месте и версионируется одним git-репозиторием.

GitHub:

https://github.com/iamteslic/freelance-human-ai

## Структура

| Папка | Что внутри |
|---|---|
| `portfolio/` | карточки работ, изображения, PDF |
| `kworks/` | опубликованные кворки и черновики |
| `automation/` | проверялки, монитор, генераторы |
| `projects/` | реализованные продукты и сайты: AuditLift, MailHealth, AccessCheck, UptimeWatch, LeadForge, site |
| `research/` | аудит ниш и рынка |
| `reports/` | состояние аккаунта, журнал, отчёты |
| `docs/` | правила, workflow, восстановление |
| `templates/` | шаблоны для новых задач |
| `scripts/` | bootstrap и smoke-test |

## Синхронизация

```bash
cd /home/iamteslic/Загрузки/bussines_idea_plan_solution
git pull
# изменения
git add ...
git commit -m "feat: ..."
git push
```

## Что не попадает в git

- `projects/*/bin/` — бинарники и окружения.
- `projects/*/dist/` — сборки.
- `projects/*/.cache/` — кэш.
- `projects/*/reports/` — сгенерированные отчёты.
- `projects/*/samples/` — демо-примеры с данными сторонних сайтов; остаются локально.
- `__pycache__/`, `*.pyc`, `*.db`, `*.sqlite`, `*.log`.
- Клиентские данные и секреты.


## Важно

Ссылку на репозиторий не размещайте в карточках услуг, кворках и портфолио на фриланс-площадках. Репозиторий открыт для изучения, но не является рекламным каналом.
