#!/usr/bin/env python3
"""Пилот: генератор заявления о доступности сайта по WCAG 2.2 / EAA (на русском)."""
from __future__ import annotations
import argparse, html
from datetime import date


def generate(company: str, site: str, email: str, phone: str, limitations: list[str], date_str: str) -> str:
    lim = "".join(f"<li><strong>{html.escape(x)}</strong></li>" for x in limitations) or "<li>Существенных барьеров не выявлено; ручная проверка всё равно рекомендуется.</li>"
    return f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Заявление о доступности — {html.escape(company)}</title>
<style>
body{{max-width:820px;margin:36px auto;padding:0 24px;font:17px/1.7 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:#1b2b44}}
h1{{font-size:34px;letter-spacing:-.03em;margin:0 0 8px}} h2{{font-size:21px;margin-top:30px}}
.meta{{color:#63748c;font-size:14px}} .box{{background:#f3f4ff;border-left:4px solid #4338ca;padding:14px 18px;border-radius:8px}}
ul{{padding-left:22px}} code{{background:#f1f4f9;padding:1px 5px;border-radius:4px}}
</style></head><body>
<h1>Заявление о доступности</h1>
<p class="meta">Сайт: <strong>{html.escape(site)}</strong> • Дата: {html.escape(date_str)}</p>

<p>{html.escape(company)} стремится сделать сайт <strong>{html.escape(site)}</strong> доступным для как можно большего числа людей, в том числе для пользователей с инвалидностью. Мы ориентируемся на Европейский акт о доступности (EAA) и Руководство по обеспечению доступности веб-контента (WCAG) 2.2 уровня AA.</p>

<h2>Статус соответствия</h2>
<p>Сайт <strong>частично соответствует WCAG 2.2 уровня AA</strong>. Это означает, что часть контента пока не полностью соответствует стандарту. Основные известные ограничения перечислены ниже и постепенно устраняются.</p>

<h2>Что уже сделано</h2>
<ul>
<li>Доступность включена в чек-лист дизайна и приёмки сайта.</li>
<li>Сайт проверяется по WCAG 2.2 AA не реже одного раза в год.</li>
<li>Сотрудники и подрядчики получают инструкции по доступному контенту и вёрстке.</li>
<li>Обращения пользователей о барьерах фиксируются и рассматриваются.</li>
</ul>

<h2>Известные ограничения</h2>
<div class="box"><ul>{lim}</ul></div>

<h2>Обратная связь</h2>
<p>Если вы столкнулись с барьером доступности или вам нужна информация в другом формате, напишите на <strong>{html.escape(email)}</strong>{" или позвоните по телефону <strong>" + html.escape(phone) + "</strong>" if phone else ""}. Мы стараемся ответить в течение <strong>5 рабочих дней</strong>.</p>

<h2>Порядок обжалования</h2>
<p>Если ответ вас не устроил, вы можете обратиться в уполномоченный орган по вопросам доступности в вашей стране. Укажите название, сайт и контакты органа, а также порядок подачи жалобы.</p>

<h2>Как подготовлено заявление</h2>
<p>Заявление подготовлено <strong>{html.escape(date_str)}</strong> по результатам статической проверки публичных страниц сайта и критериев WCAG 2.2 AA. Последняя проверка: <strong>{html.escape(date_str)}</strong>.</p>

<h2>Техническая информация</h2>
<p>Сайт использует HTML, CSS и JavaScript. Для проверки рекомендуется использовать браузеры Chrome, Firefox, Safari и средства экранного доступа NVDA, VoiceOver, а также навигацию только с клавиатуры.</p>

<p class="meta">Это шаблон. Перед публикацией замените контакты, ограничения и сведения об органе контроля. Заявление не является сертификатом соответствия.</p>
</body></html>"""


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--company", default="ООО «Пример»")
    p.add_argument("--site", default="https://demo-company.ru")
    p.add_argument("--email", default="accessibility@demo-company.ru")
    p.add_argument("--phone", default="")
    p.add_argument("--out", default="out/statement.html")
    p.add_argument("--limitation", action="append", default=[])
    a = p.parse_args()
    lim = a.limitation or [
        "Часть изображений пока без альтернативного текста.",
        "Не все поля форм имеют явные подписи.",
        "Навигация с клавиатуры работает не на всех интерактивных элементах.",
    ]
    text = generate(a.company, a.site, a.email, a.phone, lim, date.today().strftime("%d.%m.%Y"))
    import os
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(text)
    print(a.out)
