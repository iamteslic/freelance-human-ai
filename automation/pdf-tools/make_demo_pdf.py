import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "projects", "auditlift"))
from auditlift.report.fodt import Doc
from auditlift.report.pdf import write_pdf

class B:
    name = "Пример отчёта"
    color = "#1F5EFF"
    ink = "#0B1B33"
    website = ""
    email = ""
    phone = ""
    address = ""
    cta_title = "Так выглядит отчёт"
    cta_text = "Демонстрационный пример. Реальные данные клиента не используются."
    cta_url = ""
    footer_note = "Демонстрационный пример отчёта. Не является аудитом конкретного сайта."
    show_powered_by = False
    tagline = "Технический аудит сайта"

doc = Doc(B(), title="Пример технического аудита сайта", header_footer=True)
doc.cover_band([("ПРИМЕР ОТЧЁТА", "CoverSub"), ("Технический аудит", "CoverTitle"), ("сайта", "CoverTitle"), ("demo-site.ru", "CoverSub"), ("Демонстрационный пример", "CoverSmall")])
doc.spacer(0.4)
doc.p("Пример структуры отчёта: оценка, категории, находки и план исправлений.", "LeadText")
doc.kpi_row([("54", "Оценка", "bad"), ("E", "Грейд", "bad"), ("31", "Критичных", "bad"), ("21", "Предупреждений", "warn")])
doc.spacer(0.2)
doc.table([["Категория", "Оценка", "Что проверяется"],
           ["Поиск", "52", "Title, description, H1, canonical, sitemap"],
           ["AI-видимость", "22", "llms.txt, AI-краулеры, schema, FAQ"],
           ["Скорость", "92", "TTFB, вес, CSS/JS, кэш"],
           ["Безопасность", "69", "HTTPS, HSTS, CSP, TLS, SPF/DMARC"],
           ["Доступность", "83", "Alt, формы, заголовки, landmarks"],
           ["Контент", "20", "H1, CTA, доверие, цены"]],
          ["4.4cm", "2.2cm", "10.8cm"], cell_style="CellBody")
doc.page_break()
doc.eyebrow("Пример находок")
doc.h1("Что показывает отчёт")
for title, ev, fix in [
    ("Нет H1 на главной", "Поисковики и AI-ассистенты не понимают главный оффер.", "Добавить один H1: услуга + город + результат."),
    ("Нет meta description", "Google показывает случайный текст вместо оффера.", "Написать 120–155 символов с выгодой и CTA."),
    ("Нет DMARC", "Домен можно подделать в письмах и счетах.", "Опубликовать DMARC p=none, затем quarantine/reject."),
    ("Контент зависит от JS", "AI-краулеры видят пустую страницу.", "Server-side render или pre-render ключевых страниц."),
]:
    doc.h2(title)
    doc.p(ev, "BodyText")
    doc.p(f"**Что делать:** {fix}", "SmallText")
doc.page_break()
doc.eyebrow("Что входит")
doc.h1("Отчёт + план + файлы")
doc.bullets([
    "PDF-отчёт с оценкой по 7 категориям",
    "HTML-версия для отправки клиенту",
    "План исправлений по приоритетам",
    "Готовые robots.txt, llms.txt, schema, meta",
    "Разбор отчёта в чате",
], "BodyText")
doc.p("Демонстрационный пример. Реальные данные клиента не используются.", "TinyText")
out = os.path.join(ROOT, "kwork", "portfolio", "demo-audit.pdf")
print(write_pdf(doc, out))
