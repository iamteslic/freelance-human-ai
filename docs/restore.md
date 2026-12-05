# Восстановление рабочего места

## 1. Клонировать

```bash
git clone git@github.com:iamteslic/freelance-human-ai.git
cd freelance-human-ai
```

Если SSH недоступен:

```bash
git clone https://github.com/iamteslic/freelance-human-ai.git
```

## 2. Окружение

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Проверка

```bash
bash scripts/smoke-test.sh
```

Скрипт запускает базовые проверки на `example.com` и проверяет, что инструменты отвечают.

## 4. Что читать

1. `START-HERE.md`
2. `AGENT_PROMPT.md`
3. `README.md`
4. `kworks/README.md`
5. `portfolio/README.md`
6. `automation/README.md`
7. `docs/automation.md`
8. `WORKSPACE.md` — как устроена рабочая папка
9. `projects/README.md` — полные движки продуктов

## 5. Продукты

В `projects/` лежат исходники AuditLift, MailHealth, AccessCheck, UptimeWatch, LeadForge и sales-сайта. Бинарники, сборки, демо-базы и отчёты исключены. Если нужен конкретный sample, добавьте его вручную после проверки на персональные данные.

## 6. Если чего-то не хватает

- Изображения и PDF лежат в `portfolio/*/`.
- Генераторы изображений — `automation/image-tools/`.
- Генераторы PDF — `automation/pdf-tools/`; часть использует AuditLift из `projects/auditlift/`.
- Если PDF-скрипт не работает, используйте готовый PDF из портфолио.

## 7. Перенос на другую ОС

- Python 3.10+.
- Для PIL-скриптов: `pillow`.
- Для IoT: Arduino IDE или PlatformIO.
- Для Android: Android Studio и JDK.
- Для КОМПАС-3D: Windows + КОМПАС-3D; шаблоны в `kworks/drafts/kompas3d/`.

## 8. Проверка

```bash
make check
```

Или:

```bash
bash scripts/smoke-test.sh
python3 scripts/check-links.py
python3 scripts/check-sensitive.py
```

## 9. После восстановления

- Проверьте `reports/account-state.md` — это снимок, а не живые данные.
- Не коммитьте новые пароли и cookies.
- Обновляйте `reports/journal.md`.
