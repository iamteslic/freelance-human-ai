# Локальная структура и связь с GitHub

## Где что лежит

| Что | Путь |
|---|---|
| Рабочая папка | `/home/iamteslic/Загрузки/bussines_idea_plan_solution` |
| Публичный репозиторий | `/home/iamteslic/Загрузки/bussines_idea_plan_solution/freelance-human-ai` |
| GitHub | https://github.com/iamteslic/freelance-human-ai |
| Исходные проекты | `/home/iamteslic/Загрузки/bussines_idea_plan_solution/projects` |
| Рабочие кворки | `/home/iamteslic/Загрузки/bussines_idea_plan_solution/kwork` |
| Sales-сайт | `/home/iamteslic/Загрузки/bussines_idea_plan_solution/site` |

## Как это связано

- `freelance-human-ai/` — опубликованная база знаний: портфолио, кворки, автоматизация, продукты, отчёты.
- `kwork/` — рабочие исходники, из которых собирались карточки и тексты.
- `projects/` — полные движки продуктов; их исходники продублированы в `freelance-human-ai/products/`.
- `site/` — sales-страница; её исходник продублирован в `freelance-human-ai/products/site/`.

## Синхронизация

Когда меняете портфолио, кворк или автоматизацию:

```bash
cd /home/iamteslic/Загрузки/bussines_idea_plan_solution/freelance-human-ai
git pull
# внести изменения
git add ...
git commit -m "feat: ..."
git push
```

Если меняете исходники продуктов:

1. Обновите `projects/<product>/`.
2. Скопируйте изменения в `freelance-human-ai/products/<product>/`, исключая `bin`, `dist`, `samples`, `reports`, `.cache`.
3. Сделайте отдельный коммит.

## Что не попадает в GitHub

- `dist/` — сборки.
- `.cache/` — кэш.
- `projects/*/bin/` — бинарники.
- `projects/*/samples/` — демо-данные и базы.
- `projects/*/reports/` — сгенерированные отчёты.
- Клиентские данные и секреты.

## Важно

Ссылку на репозиторий не размещайте в карточках услуг, кворках и портфолио на фриланс-площадках. Репозиторий открыт для изучения, но не является рекламным каналом.
