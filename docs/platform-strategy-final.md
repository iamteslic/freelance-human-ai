# Итоговая стратегия: Freelancermap + EasyStaff

Дата: 2026-12-07.

## Решение

Для старта выбрана связка:

```text
Freelancermap (поиск клиента) → клиент платит EasyStaff → EasyStaff платит рубли на карту РФ
```

Почему:

- Freelancermap доступен из РФ напрямую, без VPN.
- Регистрация из РФ предусмотрена: в списке стран есть `Russian Federation`.
- Базовый тариф Freelancermap бесплатный, комиссии платформы нет.
- Freelancermap не держит деньги: клиент платит напрямую.
- EasyStaff — российский сервис, работает из РФ, регистрация бесплатная.
- EasyStaff берёт 6% с банковского перевода; не нужна зарубежная карта или ИП на ваше имя.
- Итоговая нагрузка: **6% EasyStaff + 6% НПД ≈ 12%**.

## Сравнение бирж

| Биржа | Доступ из РФ | Регистрация РФ | Payout-методы | Комиссия | Подходит без зарубежной карты/ИП | Вердикт |
|---|---|---|---|---|---|---|
| **Freelancermap** | 200 напрямую | да, `Russian Federation` | клиент платит напрямую | 0% | да, через EasyStaff/Moneyport | **выбрана** |
| PeoplePerHour | 200/403 | явного запрета нет | PayPal, Payoneer, bank | 20% / 7,5% / 3,5% | нет: name match | не подходит |
| Guru | 200/403 | явного запрета нет | PayPal, Payoneer, wire | 9% / 7% / 6% / 5% + membership | нет: name match | не подходит |
| Workana | 403 | не проверено | PayPal, Payoneer | 20% / 10% / 5% | нет | не подходит |
| Braintrust | 200 | да, но payout РФ нет | Wise, Stripe | по контракту | только direct-pay | условно |
| 99designs | 200 | Hyperwallet | Hyperwallet (PayPal) | по проекту | нет | не подходит |
| Codeable | 200 | PayPal/Wise/bank | 17,5% | нет | не подходит |
| Upwork | 403 | нет | Payoneer/Wise/PayPal | 10% | нет | закрыта |
| Fiverr | 403 | нет | PayPal/Payoneer/bank | 20% | нет | закрыта |
| Freelancer.com | 200/403 | нет | PayPal/Payoneer/Skrill | ~10% | нет | закрыта |

## Сравнение посредников

| Посредник | Модель | Комиссия | Вывод в РФ | Подходит |
|---|---|---:|---|---|
| **EasyStaff Invoice** | агент + вывод с платформ | 6% bank; 6% PayPal EUR; 8,5% PayPal USD + вывод | карта/счёт РФ, до 72 ч | **выбран** |
| Moneyport | платёжный агент | индивидуально, от $1 500 | счёт/карта РФ, 1–3 дня | запасной |
| 4dev | Contractor of Record | 0% исполнителю; компания платит от 3% | банк/карта | для прямых клиентов |
| Mellow | CoR/global invoicing | 3,5–5,5% | банк/карта | для прямых клиентов |
| Arbonum | CoR/агент | 3–10% | карта/счёт | для прямых клиентов |
| Gtpaid | агент | 3,5–7,09% | счёт Т-Банка | только ИП/ООО |
| Solar Staff | агент | от 3% для компании | карта/счёт РФ | company-side |
| Deel | EOR | платит клиент | через Deel/EasyStaff | условно |

## VPN и блокировки

Проверено 2026-12-07:

- `freelancermap.com` открывается из РФ напрямую: `200` на главной, регистрации, проектах и help.
- В регистрационной форме есть `Russian Federation`.
- На сайте есть профили фрилансеров из РФ.
- В публичных terms/FAQ не найдено запрета на работу из РФ или упоминания санкций против РФ.
- EasyStaff — российский сервис, работает из РФ без VPN.

Вывод: **для связки Freelancermap + EasyStaff VPN не обязателен**. Платформа не блокирует РФ на уровне доступа. Freelancermap работает с отключённым VPN; EasyStaff — российский сервис и тоже работает без VPN.

Но:

- отдельные заказчики могут не работать с РФ по своим юридическим причинам;
- санкции ЕС/США могут ограничивать отдельные виды услуг;
- VPN не делает аккаунт «легальным» при неверной стране/резидентстве; не используйте его для обмана платформы;
- если проект/клиент требует ЕС-резидентства, лучше отказаться, а не маскироваться.

## План старта

1. Зарегистрировать **EasyStaff Invoice**, пройти KYC.
2. Зарегистрировать **Freelancermap** (Basic, бесплатно), заполнить профиль на английском/немецком.
3. Добавить 2–3 кейса: аудит сайта, почта домена, AI-видимость.
4. Откликнуться на 5–10 проектов.
5. Первому клиенту выставить инвойс через EasyStaff.
6. Получить рубли на карту РФ, оплатить НПД 6%.
7. Записать результат в `reports/journal.md`, обновить репозиторий.

## Ограничения

- Freelancermap — не escrow-биржа: оплата и договор с клиентом на вас.
- Basic бесплатный, но Premium (€13,99/мес) даёт безлимит откликов; на старте можно без него.
- EasyStaff берёт комиссию с транзакции; лимиты и способы вывода уточнять в поддержке.
- Это не юридическая консультация.

## Источники

- Freelancermap: https://www.freelancermap.com/
- Freelancermap FAQ: https://www.freelancermap.com/help.html
- Freelancermap registration: https://www.freelancermap.com/registration
- EasyStaff Invoice: https://easystaff.io/invoice
- EasyStaff withdrawal: https://easystaff.io/help-center/withdrawal-of-funds-from-the-platform
- EasyStaff available platforms: https://easystaff.io/help-center/possibilities-of-output-from-stocks
- PeoplePerHour withdrawal: https://support.peopleperhour.com/hc/en-us/articles/205218447
- PeoplePerHour fees: https://support.peopleperhour.com/hc/en-us/articles/205218337
- Guru pricing: https://www.guru.com/pricing-freelancer/
- Workana withdrawal: https://help.workana.com/hc/en-us/articles/360041937573
- Braintrust payout: https://support.usebraintrust.com/hc/en-us/articles/41239692662807
- 99designs payments: https://support.99designs.com/hc/en-us/articles/204108829
- Codeable fees: https://help.codeable.io/en/?q=payment
