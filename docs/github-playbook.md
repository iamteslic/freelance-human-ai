# GitHub: playbook

## 1. Клонирование

```bash
git clone git@github.com:iamteslic/freelance-human-ai.git
cd freelance-human-ai
```

Если SSH недоступен:

```bash
git clone https://github.com/iamteslic/freelance-human-ai.git
```

## 2. Ветки

Для небольших правок можно работать в `main`. Для крупных изменений:

```bash
git checkout -b feature/new-service
```

После проверки — merge/pull request.

## 3. Коммиты

Один коммит = одна логическая часть:

- `feat(portfolio): add ...`
- `feat(kworks): add ...`
- `feat(automation): add ...`
- `docs: add ...`
- `refactor: ...`
- `chore: ...`

Не смешивайте код, тексты и картинки без необходимости.

## 4. Что коммитить

- исходники;
- тексты;
- изображения;
- PDF-примеры;
- документацию;
- индексы.

## 5. Что не коммитить

- `samples/` — демо-данные с чужими контактами;
- `bin/`, `dist/`, `.cache/`, `reports/` — сборки и кэш;
- `*.db`, `*.sqlite`, `*.log`, `*.pyc`;
- пароли, токены, cookies, приватные ключи;
- телефоны, email, адреса клиентов;
- абсолютные пути вида `/path/to/repo` или `C:\path\to\repo`.

## 6. Обновление индексов

После добавления работы/кворка:

1. `portfolio/README.md` — таблица.
2. `portfolio/index.json` — машинный индекс.
3. `kworks/README.md` — таблица.
4. `kworks/index.json` — машинный индекс.
5. `automation/index.json` — если добавили инструмент.
6. `ai-manifest.json` — общие entrypoints и projects.

## 7. Push

```bash
git pull --rebase
git push
```

Если push отклонён:

- `git pull --rebase`, разрешить конфликты, push;
- не делать `--force`, если не переписывали историю.

## 8. Переписывание истории

Только если в историю попали секреты/чужие данные:

```bash
git filter-branch --force --index-filter \
  'git rm -r --cached --ignore-unmatch ":(glob)**/samples/**"' \
  --prune-empty -- --all
git push --force origin main
```

После force push предупредите всех, у кого есть клон.

## 9. Проверки

```bash
bash scripts/smoke-test.sh
python3 scripts/check-links.py
python3 scripts/check-sensitive.py
```

## 10. Восстановление

`docs/restore.md`.

## 11. Правила

- Не публиковать ссылку на репозиторий в карточках услуг.
- Не коммитить чужие данные.
- Демо помечать как демо.
- Один коммит = одна часть.
