import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "projects", "auditlift"))
from auditlift.report.fodt import Doc
from auditlift.report.pdf import write_pdf

class B:
    def __init__(self, color, tagline):
        self.name = "Пример отчёта"
        self.color = color
        self.ink = "#0B1B33"
        self.website = ""
        self.email = ""
        self.phone = ""
        self.address = ""
        self.cta_title = "Так выглядит отчёт"
        self.cta_text = "Демонстрационный пример. Реальные данные клиента не используются."
        self.cta_url = ""
        self.footer_note = "Демонстрационный пример отчёта. Не является гарантией результата."
        self.show_powered_by = False
        self.tagline = tagline


def make_ai():
    doc = Doc(B("#4338CA", "Видимость в ИИ"), title="Пример отчёта: видимость сайта в ИИ", header_footer=True)
    doc.cover_band([("ПРИМЕР ОТЧЁТА", "CoverSub"), ("Видимость", "CoverTitle"), ("в ИИ", "CoverTitle"), ("ChatGPT • Perplexity • llms.txt", "CoverSub"), ("Демонстрационный пример", "CoverSmall")])
    doc.spacer(0.4)
    doc.p("Проверка технической готовности сайта к цитированию в AI-ассистентах: доступ краулеров, llms.txt, schema.org, FAQ и структура контента.", "LeadText")
    doc.kpi_row([("46", "Оценка", "warn"), ("2", "Критично", "bad"), ("4", "Важно", "warn"), ("4", "Проверки", "warn")])
    doc.spacer(0.2)
    doc.table([["Проверка", "Статус", "Что делать"],
               ["robots.txt для ИИ", "закрыт GPTBot", "Разрешить GPTBot, OAI-SearchBot, PerplexityBot"],
               ["llms.txt", "нет файла", "Создать /llms.txt с описанием и ссылками"],
               ["Schema.org", "нет разметки", "Добавить Organization, WebSite, FAQPage"],
               ["FAQ и ответы", "нет блока", "Добавить частые вопросы и FAQPage"],
               ["Упоминания в ChatGPT", "не найдены", "Усилить контент и внешние упоминания"],
               ["Упоминания в Perplexity", "не найдены", "Добавить источники и структурированные ответы"]],
              ["4.2cm", "3.2cm", "9.8cm"], cell_style="CellBody")
    doc.page_break()
    doc.eyebrow("Что входит")
    doc.h1("Отчёт + файлы + план")
    doc.bullets(["Оценка готовности к AI-поиску", "Проверка robots.txt и AI-краулеров", "Черновик llms.txt", "Рекомендации по schema.org и FAQ", "План внедрения по приоритетам"], "BodyText")
    doc.p("Демонстрационный пример. Оценка не гарантирует упоминания в ChatGPT или Perplexity.", "TinyText")
    out = os.path.join(ROOT, "kwork", "portfolio", "demo-ai.pdf")
    print(write_pdf(doc, out))


def make_security():
    doc = Doc(B("#1F5EFF", "Заголовки безопасности"), title="Пример отчёта: заголовки безопасности", header_footer=True)
    doc.cover_band([("ПРИМЕР ОТЧЁТА", "CoverSub"), ("Заголовки", "CoverTitle"), ("безопасности", "CoverTitle"), ("CSP • HSTS • X-Frame-Options", "CoverSub"), ("Демонстрационный пример", "CoverSmall")])
    doc.spacer(0.4)
    doc.p("Проверка 9 заголовков безопасности, оценка рисков и готовые конфиги для Nginx и Apache.", "LeadText")
    doc.kpi_row([("38", "Оценка", "bad"), ("2", "Критично", "bad"), ("3", "Важно", "warn"), ("1", "Средне", "warn")])
    doc.spacer(0.2)
    doc.table([["Заголовок", "Статус", "Что сделать"],
               ["Content-Security-Policy", "не настроен", "Включить CSP без unsafe-inline"],
               ["Strict-Transport-Security", "нет", "max-age=31536000; includeSubDomains"],
               ["X-Frame-Options", "нет", "SAMEORIGIN или frame-ancestors"],
               ["X-Content-Type-Options", "нет", "nosniff"],
               ["Referrer-Policy", "нет", "strict-origin-when-cross-origin"],
               ["Permissions-Policy", "нет", "Ограничить камеру и геолокацию"]],
              ["4.4cm", "3.0cm", "9.8cm"], cell_style="CellBody")
    doc.page_break()
    doc.eyebrow("Что входит")
    doc.h1("Отчёт и готовые конфиги")
    doc.bullets(["Проверка 9 заголовков", "Оценка и приоритеты", "Конфиг Nginx", "Конфиг Apache", "План внедрения без поломки сайта"], "BodyText")
    doc.p("Перед внедрением проверьте конфиги на тестовом окружении.", "TinyText")
    out = os.path.join(ROOT, "kwork", "portfolio", "demo-security.pdf")
    print(write_pdf(doc, out))


def make_statement():
    doc = Doc(B("#4338CA", "Доступность сайта"), title="Пример заявления о доступности", header_footer=True)
    doc.cover_band([("ПРИМЕР ДОКУМЕНТА", "CoverSub"), ("Заявление", "CoverTitle"), ("о доступности", "CoverTitle"), ("WCAG 2.2 AA • EAA", "CoverSub"), ("Демонстрационный пример", "CoverSmall")])
    doc.spacer(0.4)
    doc.p("Готовый документ для сайта: статус соответствия, известные ограничения, обратная связь и порядок обжалования.", "LeadText")
    doc.h2("Статус соответствия")
    doc.p("Сайт частично соответствует WCAG 2.2 уровня AA. Часть контента пока не полностью соответствует стандарту.", "BodyText")
    doc.h2("Что уже сделано")
    doc.bullets(["Доступность включена в чек-лист дизайна и приёмки", "Проверка по WCAG 2.2 AA не реже раза в год", "Инструкции для сотрудников и подрядчиков", "Обращения пользователей фиксируются"], "BodyText")
    doc.page_break()
    doc.h2("Известные ограничения")
    doc.bullets(["Часть изображений без альтернативного текста", "Не все поля форм имеют явные подписи", "Навигация с клавиатуры работает не на всех элементах"], "BodyText")
    doc.h2("Обратная связь")
    doc.p("Если вы столкнулись с барьером, напишите на accessibility@demo-company.ru. Мы стараемся ответить в течение 5 рабочих дней.", "BodyText")
    doc.h2("Порядок обжалования")
    doc.p("Если ответ вас не устроил, обратитесь в уполномоченный орган по вопросам доступности. Укажите название, сайт и порядок подачи жалобы.", "BodyText")
    doc.p("Демонстрационный шаблон. Не является сертификатом соответствия.", "TinyText")
    out = os.path.join(ROOT, "kwork", "portfolio", "demo-statement.pdf")
    print(write_pdf(doc, out))


def make_hreflang():
    doc = Doc(B("#A56A0A", "Мультиязычный SEO"), title="Пример отчёта: проверка hreflang", header_footer=True)
    doc.cover_band([("ПРИМЕР ОТЧЁТА", "CoverSub"), ("Проверка", "CoverTitle"), ("hreflang", "CoverTitle"), ("RU • EN • DE", "CoverSub"), ("Демонстрационный пример", "CoverSmall")])
    doc.spacer(0.4)
    doc.p("Проверка языковых версий, взаимных ссылок, x-default и canonical. Отчёт с матрицей и планом исправлений.", "LeadText")
    doc.kpi_row([("52", "Оценка", "warn"), ("3", "Находки", "warn"), ("3", "Языка", "warn"), ("1", "Критично", "bad")])
    doc.spacer(0.2)
    doc.table([["Страница", "Проблема", "Что сделать"],
               ["demo-company.ru/de/", "нет ссылки на RU", "Добавить взаимные hreflang"],
               ["demo-company.ru/", "нет x-default", "Указать версию по умолчанию"],
               ["demo-company.ru/de/", "canonical конфликтует", "Canonical на саму языковую версию"]],
              ["5.0cm", "5.0cm", "7.2cm"], cell_style="CellBody")
    doc.page_break()
    doc.eyebrow("Что входит")
    doc.h1("Матрица и план исправлений")
    doc.bullets(["Проверка всех языковых версий", "Взаимные ссылки", "x-default", "Конфликты canonical", "Готовые HTML-фрагменты"], "BodyText")
    doc.p("Демонстрационный пример. Проверка без Google Search Console.", "TinyText")
    out = os.path.join(ROOT, "kwork", "portfolio", "demo-hreflang.pdf")
    print(write_pdf(doc, out))


if __name__ == "__main__":
    make_ai()
    make_security()
    make_statement()
    make_hreflang()
