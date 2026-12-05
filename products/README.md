# Продукты

Здесь лежат исходники продуктов, на которых построены услуги и портфолио. Это «полные движки», а `automation/` — лёгкие пилоты для быстрого старта.

| Продукт | Папка | Что делает |
|---|---|---|
| AuditLift | `auditlift/` | технический аудит сайта: SEO, AI-видимость, скорость, безопасность, отчёты |
| MailHealth | `mailhealth/` | почтовая гигиена домена: SPF, DKIM, DMARC, чёрные списки |
| AccessCheck | `accesscheck/` | доступность по WCAG/EAA и заявление о доступности |
| UptimeWatch | `uptimewatch/` | мониторинг uptime, SSL и изменений контента |
| LeadForge | `leadforge/` | подбор и скоринг локальных prospects |
| Site | `site/` | одностраничный sales-сайт |

## Что включено

- исходный код;
- тесты;
- документация;
- sales-материалы;
- deploy-конфиги;
- requirements.

## Что исключено

Чтобы публичный репозиторий оставался лёгким и без клиентских данных, исключены:

- `bin/` — бинарники и окружения;
- `dist/` — сборки;
- `.cache/` — кэш;
- `reports/` — сгенерированные отчёты;
- `samples/` — демо-данные и базы;
- `__pycache__/`, `*.pyc`;
- `*.db`, `*.sqlite`.

Если для задачи нужен конкретный sample, его можно добавить вручную, проверив на отсутствие персональных данных.

## Как запускать

Каждый продукт самодостаточен. Смотрите `README.md` внутри папки и `requirements.txt`.

Пример для AuditLift:

```bash
cd products/auditlift
python3 -m pip install -r requirements.txt
python3 -m auditlift doctor
python3 -m auditlift audit https://example.com --pages 1 --company "Demo Client"
```

## Лицензии

Код репозитория — MIT (`../LICENSE`), если в папке продукта нет отдельной лицензии.
Контент и изображения — CC BY 4.0 (`../LICENSE-CONTENT`), если не указано иное.
