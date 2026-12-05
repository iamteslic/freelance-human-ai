# Настройка почты домена: SPF, DKIM, DMARC

**Статус:** активен  
**Цена:** 1 000 ₽ / 800 ₽ нетто  
**Срок:** 1 день  
**Объём:** 1 домен  
**Платформа:** Kwork  
**Ссылка:** https://kwork.ru/server-administration/55708734/nastroyu-spf-dkim-i-dmarc-dlya-domena-i-pochty

## Портфолио

[`portfolio/02-email-deliverability/`](../../portfolio/02-email-deliverability/)

## Инструкция

- Runbook: [`portfolio/02-email-deliverability/runbook.md`](../../portfolio/02-email-deliverability/runbook.md)
- Автоматизация: `automation/email-deliverability`
- Команда: `python3 automation/email-deliverability/check.py example.com out/mail.json`

## Полный текст

# Кворк: Настройка почты домена

- URL: https://kwork.ru/server-administration/55708734/nastroyu-spf-dkim-i-dmarc-dlya-domena-i-pochty
- Рубрика: Разработка и IT → Сервера и хостинг → Домены → Настройка почты
- Цена для покупателя: 1 000 ₽
- Цена нетто: 800 ₽
- Срок: 1 день
- Объём: 1 домен
- Статус: активен
- Обложка: `portfolio/02-email-deliverability/images/mail_ru.png`

## Название

Настрою SPF, DKIM и DMARC для домена и почты

## Описание

Проверю и настрою почтовые DNS-записи домена: SPF, DKIM, DMARC, MTA-STS и TLS-RPT. Это нужно, чтобы письма не попадали в спам, а домен нельзя было подделать в фишинговых письмах.

Что входит:
— Проверка MX, SPF, DKIM, DMARC, MTA-STS, DNSSEC.
— Поиск ошибок и конфликтов в записях.
— Настройка записей, если есть доступ к DNS.
— Проверка домена в чёрных списках.
— Тест отправки и разбор заголовков письма.
— Отчёт: что было, что изменил, что осталось сделать.

Что нужно от вас: домен и доступ к DNS (или скриншоты панели). Если доступа нет — дам точные записи и инструкцию для вашего регистратора.

Объём: 1 домен. Срок: 1 день. Работаю с Яндекс 360, Mail.ru, Google Workspace, Zoho и почтой на хостинге.

## От покупателя нужно

Домен, список почтовых сервисов (Яндекс 360, Mail.ru, Google Workspace и т.п.) и доступ к DNS-панели. Если доступа нет — пришлите скриншоты текущих записей.


## Чек-лист

- [ ] Цена и срок совпадают с карточкой.
- [ ] В тексте >70% кириллицы.
- [ ] Нет контактов, watermark и чужих логотипов.
- [ ] Нет дублей и обещаний гарантий.
- [ ] Ссылка на репозиторий не добавлена в карточку.


## Пример работы

- Пример результата: `portfolio/02-email-deliverability/images/example-mail.png`
- Демо-отчёт: `portfolio/02-email-deliverability/demo-mail.pdf`
- На Kwork PDF прикреплён в блоке «Файлы» описания, потому что рубрика не поддерживает демо-отчёт.
