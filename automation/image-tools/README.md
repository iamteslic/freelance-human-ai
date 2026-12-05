# image-tools

PIL-генераторы обложек и кейсов. Все изображения на русском.

```bash
python3 automation/image-tools/make_iot_cases.py
python3 automation/image-tools/make_new_cases.py
```

Правила:

- `case-*.png` — обложка работы портфолио, одна на карточку.
- `*_ru.png` — обложка кворка.
- Не генерировать `pcover-*.png`, `example-*.png` и обрезки обложек: это дубли и подкартинки.
- Проверьте, что в изображениях нет контактов и чужих логотипов.
