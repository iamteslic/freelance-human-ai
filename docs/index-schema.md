# Схема JSON-индексов

Все пути — относительно корня репозитория. Индексы обновляются вручную после добавления карточки, кворка или инструмента.

## portfolio/index.json

Массив объектов.

| Поле | Тип | Обязательно | Значение |
|---|---|---|---|
| `id` | string | да | slug папки, например `01-website-audit` |
| `title` | string | да | название работы |
| `status` | string | да | `опубликовано`, `черновик` |
| `price` | string | да | цена покупателя / нетто |
| `term` | string | да | срок |
| `kwork_url` | string | нет | ссылка на кворк или пустая строка |
| `path` | string | да | `portfolio/<slug>/` |
| `card` | string | да | `portfolio/<slug>/README.md` |
| `runbook` | string | да | `portfolio/<slug>/runbook.md` |
| `automation` | string/null | нет | `automation/<tool>` или `null` |
| `tags` | string[] | да | ключевые слова |
| `cover` | string/null | да | `portfolio/<slug>/images/case-*.png` или `null` для черновика |
| `examples` | string[] | да | `portfolio/<slug>/demo-*.pdf` |
| `demo` | string/null | да | основной демо-пример |

Правило: `cover` — одна обложка, `examples` — отдельные PDF, не обрезки обложки.

## kworks/index.json

Массив объектов.

| Поле | Тип | Обязательно | Значение |
|---|---|---|---|
| `id` | string | да | slug папки, например `01-website-audit` |
| `title` | string | да | название кворка |
| `status` | string | да | `active`, `draft` |
| `price` | string | да | цена покупателя / нетто |
| `term` | string | да | срок |
| `kwork_url` | string | да | публичная ссылка |
| `portfolio` | string | да | `portfolio/<slug>/` |
| `runbook` | string/null | да | `portfolio/<slug>/runbook.md` |
| `automation` | string/null | нет | `automation/<tool>` |
| `tags` | string[] | да | ключевые слова |
| `example` | string/null | да | путь к демо-PDF или `null` |
| `demo` | string/null | да | путь к демо-PDF или `null` |

## automation/index.json

Массив объектов.

| Поле | Тип | Значение |
|---|---|---|
| `id` | string | slug инструмента |
| `path` | string | `automation/<tool>/` |
| `command` | string | команда запуска |
| `output` | string | что создаёт |

## ai-manifest.json

| Поле | Тип | Значение |
|---|---|---|
| `schema_version` | number | версия схемы |
| `name` | string | имя репозитория |
| `purpose` | string | назначение |
| `updated` | string | дата `YYYY-MM-DD` |
| `entrypoints` | object | пути к главным файлам |
| `projects` | array | продукты из `projects/` |
| `kworks` | array | зеркало `kworks/index.json` |
| `automation` | array | зеркало `automation/index.json` |
| `safety` | object | правила безопасности |
| `conventions` | string[] | правила работы с репозиторием |

## Проверка

```bash
python3 -m json.tool portfolio/index.json >/dev/null
python3 -m json.tool kworks/index.json >/dev/null
python3 -m json.tool automation/index.json >/dev/null
python3 -m json.tool ai-manifest.json >/dev/null
make check
```
