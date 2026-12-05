# Расширение репозитория

## 1. Новое направление

1. Исследуйте нишу по `docs/research-playbook.md`.
2. Проверьте, что услуга легальна и не запрещена Kwork.
3. Создайте пилот в `automation/<tool>/`.
4. Создайте карточку в `portfolio/<номер>-<slug>/`.
5. Создайте кворк в `kworks/<номер>-<slug>/`.
6. Обновите индексы и `ai-manifest.json`.
7. Сделайте отдельные коммиты.

## 2. Пилот

- Минимальный рабочий скрипт.
- README с командой запуска.
- Пример вывода в `out/`.
- Без реальных контактов.

## 3. Портфолио

- `README.md` по шаблону.
- `runbook.md` по шаблону.
- 1–3 изображения.
- PDF, если нужен.
- Ссылка на кворк.

## 4. Кворк

- Текст по шаблону.
- Цена, срок, объём.
- Обложка.
- Демо-отчёт, если требуется.
- Чек-лист.

## 5. Индексы

- `portfolio/README.md` + `portfolio/index.json`
- `kworks/README.md` + `kworks/index.json`
- `automation/README.md` + `automation/index.json`
- `ai-manifest.json`

## 6. Коммиты

```text
feat(automation): add <tool>
feat(portfolio): add <service>
feat(kworks): add <offer>
docs: update indexes
```

## 7. Проверка

```bash
bash scripts/smoke-test.sh
python3 scripts/check-links.py
python3 scripts/check-sensitive.py
```

## 8. Что не делать

- Не добавлять услугу без пилота или понятного runbook.
- Не публиковать кворк в «Очень высокой» конкуренции без кейса.
- Не копировать чужие тексты и картинки.
- Не коммитить чужие контакты.
