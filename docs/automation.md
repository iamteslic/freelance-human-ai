# Автоматизация

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt`:

```text
requests>=2.31
beautifulsoup4>=4.12
lxml>=5.0
pillow>=10.0
```

## Инструменты

### Технический аудит сайта

```bash
python3 automation/website-audit/check.py https://example.com out/audit.json
```

Проверяет HTTPS, title, description, H1, canonical, robots, sitemap, schema, alt, заголовки безопасности, TTFB. Выдаёт JSON + HTML.

### Почта домена

```bash
python3 automation/email-deliverability/check.py example.com out/mail.json
```

Проверяет MX, SPF, DMARC, DKIM-селекторы и чёрные списки через Google DNS-over-HTTPS. Выдаёт JSON + HTML.

### Доступность

```bash
python3 automation/accessibility-audit/check.py https://example.com out/a11y.json
```

Проверяет lang, title, H1, alt, подписи полей, кнопки, ссылки, iframe, ориентиры. Выдаёт JSON + HTML.

### Очистка CSV

```bash
python3 automation/python-data/clean_csv.py automation/python-data/sample.csv out/clean.csv
```

Убирает пробелы, пустые строки и дубли. Выдаёт CSV + JSON-сводку.

### ИИ-видимость

```bash
python3 automation/ai-visibility/check.py https://example.com out/ai.json
```

Проверяет robots.txt, AI-краулеров, llms.txt, schema.org, FAQ. Выдаёт JSON + HTML + черновик llms.txt.

### Заголовки безопасности

```bash
python3 automation/security-headers/check.py https://example.com out/headers.json
```

Проверяет 9 заголовков и выдаёт конфиги Nginx/Apache.

### Заявление о доступности

```bash
python3 automation/access-statement/generate.py \
  --company "ООО Пример" \
  --site https://demo-company.ru \
  --email accessibility@demo-company.ru \
  --out out/statement.html
```

Генерирует русский HTML-документ.

### Hreflang

```bash
python3 automation/hreflang/check.py https://example.com out/hreflang.json
```

Проверяет языковые версии, взаимные ссылки, x-default и canonical.

### IoT/робототехника

```text
automation/iot-robotics/esp32_mqtt.ino
```

Шаблон ESP32: Wi-Fi, MQTT, DHT22, реле. Открыть в Arduino IDE, заменить пины и Wi-Fi.

### Linux-автоматизация

```bash
bash automation/linux-automation/backup.sh
bash automation/linux-automation/deploy.sh
```

Шаблоны бэкапа и деплоя. Проверять на тестовом окружении.

### Android

```text
automation/android-app/
```

Каркас: MainActivity.kt, activity_main.xml. Не собирается без Android SDK; это шаблон для портфолио.

## PDF и изображения

- `automation/image-tools/` — PIL-генераторы обложек и кейсов.
- `automation/pdf-tools/` — генераторы демо-отчётов. Часть скриптов использует локальный движок AuditLift, которого нет в этом репозитории. Готовые PDF лежат в `portfolio/*/`.
- Если PDF-скрипт не запускается — используйте готовый PDF или соберите отчёт вручную.

## Монитор

`automation/monitor/dashboard.html` — локальная страница со ссылками и чек-листом. Открывается в браузере, данные не отправляются.

## Расписание

Пример cron:

```cron
0 9-21/2 * * * cd /path/to/freelance-human-ai && .venv/bin/python3 automation/website-audit/check.py https://example.com out/audit.json
```

Не запускайте агрессивные проверки по расписанию без необходимости.
