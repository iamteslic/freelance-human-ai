# Кворки

Опубликованные и черновые карточки услуг. В каждой папке:
- `README.md` — статус, цена, ссылка на портфолио, автоматизация и полный текст кворка;
- `checklist.md` — что проверить перед публикацией/обновлением.

## Опубликованные

| Кворк | Цена | Статус | Портфолио |
|---|---:|---|---|
| [Технический аудит сайта](01-website-audit/README.md) | 1 000 ₽ / 800 ₽ | активен | [портфолио](../portfolio/01-website-audit/README.md) |
| [Настройка почты домена](02-email-deliverability/README.md) | 1 000 ₽ / 800 ₽ | активен | [портфолио](../portfolio/02-email-deliverability/README.md) |
| [Аудит доступности](03-accessibility-audit/README.md) | 1 500 ₽ / 1 200 ₽ | активен | [портфолио](../portfolio/03-accessibility-audit/README.md) |
| [Поиск в ИИ](05-ai-visibility/README.md) | 1 500 ₽ / 1 200 ₽ | активен | [портфолио](../portfolio/05-ai-visibility/README.md) |
| [Заявление о доступности](07-accessibility-statement/README.md) | 1 000 ₽ / 800 ₽ | активен | [портфолио](../portfolio/07-accessibility-statement/README.md) |
| [Hreflang](08-hreflang/README.md) | 1 500 ₽ / 1 200 ₽ | активен | [портфолио](../portfolio/08-hreflang/README.md) |
| [Заголовки безопасности](06-security-headers/README.md) | 1 500 ₽ / 1 200 ₽ | активен | [портфолио](../portfolio/06-security-headers/README.md) |
| [IoT и роботы](09-iot-robotics/README.md) | 1 500 ₽ / 1 200 ₽ | активен | [портфолио](../portfolio/09-iot-robotics/README.md) |
| [Лендинг генерация ИИ](00-existing-landing/README.md) | от 500 ₽ / от 400 ₽ | активен | [портфолио](../portfolio/00-existing-landing/README.md) |

## Черновики

- [Android-приложение](drafts/android-app.md)
- [Linux-автоматизация](drafts/linux-automation.md)
- [Десктопное приложение](drafts/desktop-app.md)
- [КОМПАС-3D](drafts/kompas3d/README.md)
- [Python-данные](drafts/python-data.md)

## Правила

- Один кворк = одна услуга.
- >70% кириллицы в тексте.
- Без контактов, watermark и чужих логотипов.
- Не дублировать чужие и свои кворки.
- Не обещать гарантий.
- У каждого кворка должен быть видимый пример: демо-отчёт, PDF в «Файлах» или портфолио.
- Если рубрика не поддерживает демо-отчёт — прикрепите PDF в «Описание и файлы».
- Ссылку на этот репозиторий не размещать в карточках на площадках.


## Как добавить кворк

1. Изучите нишу по `docs/research-playbook.md`.
2. Создайте папку `kworks/<номер>-<slug>/`.
3. Заполните `README.md` по `templates/kwork-template.md`.
4. Добавьте `checklist.md`.
5. Обновите `kworks/index.json` и `kworks/README.md`.
6. Обновите `ai-manifest.json`.
7. Сделайте отдельный коммит.

Публикация: `docs/kwork-publishing-walkthrough.md`.

## Как обновить кворк

1. Откройте `/edit?id=<ID>`.
2. Измените текст/цену/обложку/демо.
3. Сохраните.
4. Дождитесь модерации.
5. Обновите `README.md` и `index.json`, если изменились цена/статус.
