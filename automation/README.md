# Автоматизация

| Инструмент | Что делает | Команда |
|---|---|---|
| `website-audit/` | технический аудит сайта | `python3 automation/website-audit/check.py https://example.com out/audit.json` |
| `email-deliverability/` | MX, SPF, DKIM, DMARC, чёрные списки | `python3 automation/email-deliverability/check.py example.com out/mail.json` |
| `accessibility-audit/` | базовая проверка WCAG | `python3 automation/accessibility-audit/check.py https://example.com out/a11y.json` |
| `python-data/` | очистка CSV и сводка | `python3 automation/python-data/clean_csv.py sample.csv out/clean.csv` |
| `ai-visibility/` | robots.txt, llms.txt, schema, FAQ | `python3 automation/ai-visibility/check.py https://example.com out/ai.json` |
| `security-headers/` | 9 заголовков и конфиги | `python3 automation/security-headers/check.py https://example.com out/headers.json` |
| `access-statement/` | генератор заявления о доступности | `python3 automation/access-statement/generate.py --out out/statement.html` |
| `hreflang/` | проверка языковых версий | `python3 automation/hreflang/check.py https://example.com out/hreflang.json` |
| `iot-robotics/` | шаблон ESP32 + MQTT | открыть `.ino` в Arduino IDE |
| `linux-automation/` | backup.sh, deploy.sh, systemd | `bash automation/linux-automation/backup.sh` |
| `android-app/` | каркас Android-приложения | открыть в Android Studio |
| `monitor/` | локальный пульт и чек-лист | открыть `dashboard.html` |
| `image-tools/` | генераторы обложек | `python3 automation/image-tools/make_iot_cases.py` |
| `pdf-tools/` | генераторы демо-PDF | см. `pdf-tools/README.md` |

## Зависимости

```bash
pip install -r requirements.txt
```

## Важно

- Проверяйте только публичные страницы или сайты, на которые есть разрешение.
- Не обходите авторизацию, капчу и ограничения.
- Не запускайте агрессивный парсинг.
- Демо-примеры не являются реальными клиентскими данными.


## Как добавить инструмент

1. Создайте `automation/<tool>/`.
2. Добавьте `README.md` с командой запуска.
3. Добавьте скрипт и пример вывода в `out/`.
4. Обновите `automation/index.json` и `automation/README.md`.
5. Обновите `ai-manifest.json`.
6. Сделайте отдельный коммит.

## Проверки

```bash
bash scripts/smoke-test.sh
python3 scripts/check-links.py
python3 scripts/check-sensitive.py
```
