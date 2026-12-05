#!/usr/bin/env python3
"""Русские обложки и макеты для портфолио Kwork. Без контактов и водяных знаков."""
from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "portfolio")
os.makedirs(OUT, exist_ok=True)
BOLD = "/usr/share/fonts/truetype/lato/Lato-Bold.ttf"
BLACK = "/usr/share/fonts/truetype/lato/Lato-Black.ttf"
REG = "/usr/share/fonts/truetype/lato/Lato-Regular.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def gradient(w, h, top, bottom):
    im = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return im


def card(d, x, y, w, h, color="#101E36", outline="#2A3F63", r=18):
    d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=color, outline=outline, width=2)


def bar(d, x, y, w, pct, color):
    d.rounded_rectangle([x, y, x + w, y + 12], radius=6, fill="#22385C")
    d.rounded_rectangle([x, y, x + int(w * pct / 100), y + 12], radius=6, fill=color)


def cover_audit():
    W, H = 1200, 800
    im = gradient(W, H, (8, 20, 38), (22, 52, 98))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 10, H], fill="#1F5EFF")
    d.text((60, 50), "ТЕХНИЧЕСКИЙ АУДИТ САЙТА", font=font(BOLD, 22), fill="#8FB4FF")
    d.text((60, 88), "104 проверки", font=font(BLACK, 58), fill="#FFFFFF")
    d.text((60, 158), "Поиск • видимость в ИИ • скорость • безопасность", font=font(REG, 23), fill="#C9D7F2")
    card(d, 60, 218, 500, 505)
    d.text((90, 246), "Оценка сайта", font=font(BOLD, 22), fill="#C9D7F2")
    d.text((90, 280), "54", font=font(BLACK, 96), fill="#FFC65C")
    d.text((210, 346), "из 100", font=font(REG, 24), fill="#8FA9D8")
    d.text((90, 392), "7 категорий проверок", font=font(BOLD, 20), fill="#FFFFFF")
    labels = [("Поиск", 52, "#E9A23B"), ("Видимость в ИИ", 22, "#E5484D"),
              ("Скорость", 92, "#0FA36B"), ("Безопасность", 69, "#6FA8FF"),
              ("Контент", 20, "#E5484D")]
    y = 432
    for name, val, col in labels:
        d.text((90, y), name, font=font(REG, 17), fill="#C9D7F2")
        bar(d, 290, y + 2, 160, val, col)
        d.text((462, y - 2), str(val), font=font(BOLD, 17), fill="#FFFFFF")
        y += 52
    card(d, 590, 218, 550, 505)
    d.text((620, 246), "Что входит", font=font(BOLD, 24), fill="#FFFFFF")
    lines = [
        "Проверка 104 параметров",
        "Отчёт в PDF и HTML",
        "План исправлений по приоритетам",
        "Файлы robots, llms, schema",
        "Советы по скорости и защите",
        "Разбор видимости в ChatGPT",
    ]
    y = 300
    for line in lines:
        d.ellipse([620, y + 7, 632, y + 19], fill="#1F5EFF")
        d.text((646, y), line, font=font(REG, 20), fill="#DCE6FA")
        y += 62
    d.text((60, 748), "Пример отчёта • реальные проверки • без воды", font=font(REG, 18), fill="#8FA9D8")
    im.save(os.path.join(OUT, "audit_ru.png"), quality=95)


def cover_mail():
    W, H = 1200, 800
    im = gradient(W, H, (6, 30, 34), (15, 90, 92))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 10, H], fill="#0F766E")
    d.text((60, 50), "ПОЧТА ДОМЕНА", font=font(BOLD, 22), fill="#7FE0D2")
    d.text((60, 88), "Защита писем", font=font(BLACK, 58), fill="#FFFFFF")
    d.text((60, 158), "Подпись • антиспам • защита от подделки", font=font(REG, 23), fill="#C9E7E3")
    card(d, 60, 218, 520, 505, "#0A2A2C", "#1E5B57")
    d.text((90, 246), "Оценка домена", font=font(BOLD, 22), fill="#C9E7E3")
    d.text((90, 280), "57", font=font(BLACK, 96), fill="#FFC65C")
    d.text((210, 346), "из 100", font=font(REG, 24), fill="#7FE0D2")
    rows = [("Подпись SPF", "найдена, нестрогая", "#E9A23B"),
            ("Подпись DKIM", "не найдена", "#E5484D"),
            ("Защита DMARC", "нет записи", "#E5484D"),
            ("Шифрование MTA-STS", "нет", "#E9A23B"),
            ("Проверка DNSSEC", "нет", "#E9A23B"),
            ("Чёрные списки", "чисто", "#0FA36B")]
    y = 418
    for name, val, col in rows:
        d.text((90, y), name, font=font(BOLD, 17), fill="#FFFFFF")
        d.text((300, y), val, font=font(REG, 17), fill=col)
        y += 46
    card(d, 610, 218, 530, 505, "#0A2A2C", "#1E5B57")
    d.text((640, 246), "Что сделаю", font=font(BOLD, 24), fill="#FFFFFF")
    lines = ["Проверю MX и почтовые записи", "Найду ошибки в DNS",
             "Настрою записи по доступу", "Добавлю шифрование писем",
             "Проверю чёрные списки", "Дам отчёт и рекомендации"]
    y = 300
    for line in lines:
        d.ellipse([640, y + 7, 652, y + 19], fill="#3DDC97")
        d.text((666, y), line, font=font(REG, 20), fill="#D7F0ED")
        y += 62
    d.text((60, 748), "Проверка по публичным DNS • отчёт с записями", font=font(REG, 18), fill="#7FE0D2")
    im.save(os.path.join(OUT, "mail_ru.png"), quality=95)


def cover_access():
    W, H = 1200, 800
    im = gradient(W, H, (22, 18, 50), (67, 56, 202))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 10, H], fill="#B9A8FF")
    d.text((60, 50), "ДОСТУПНОСТЬ САЙТА", font=font(BOLD, 22), fill="#D9D7FF")
    d.text((60, 88), "Стандарт WCAG 2.2", font=font(BLACK, 58), fill="#FFFFFF")
    d.text((60, 158), "Аудит и заявление о доступности", font=font(REG, 23), fill="#D9D7FF")
    card(d, 60, 218, 500, 505, "#171438", "#4B43A8")
    d.text((90, 246), "Готовность", font=font(BOLD, 22), fill="#D9D7FF")
    d.text((90, 280), "63", font=font(BLACK, 96), fill="#FFC65C")
    d.text((210, 346), "из 100", font=font(REG, 24), fill="#B9B7FF")
    labels = [("Структура", 55, "#B9A8FF"), ("Контент", 63, "#6FA8FF"), ("Формы", 45, "#FF6B6B")]
    y = 430
    for name, val, col in labels:
        d.text((90, y), name, font=font(REG, 18), fill="#D9D7FF")
        bar(d, 280, y + 2, 170, val, col)
        d.text((462, y - 2), str(val), font=font(BOLD, 17), fill="#FFFFFF")
        y += 55
    card(d, 590, 218, 550, 505, "#171438", "#4B43A8")
    d.text((620, 246), "Что входит", font=font(BOLD, 24), fill="#FFFFFF")
    lines = ["Проверка по WCAG 2.2 AA", "Текст, формы, заголовки",
             "Навигация с клавиатуры", "Заявление о доступности",
             "План исправлений", "Повторная проверка после правок"]
    y = 300
    for line in lines:
        d.ellipse([620, y + 7, 632, y + 19], fill="#B9A8FF")
        d.text((646, y), line, font=font(REG, 20), fill="#E7E5FF")
        y += 62
    d.text((60, 748), "Статическая проверка • это план работ, а не сертификация", font=font(REG, 18), fill="#B9B7FF")
    im.save(os.path.join(OUT, "access_ru.png"), quality=95)


def cover_python():
    W, H = 1200, 800
    im = gradient(W, H, (10, 22, 40), (30, 60, 110))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 10, H], fill="#FFC65C")
    d.text((60, 50), "АВТОМАТИЗАЦИЯ НА PYTHON", font=font(BOLD, 22), fill="#FFC65C")
    d.text((60, 88), "Скрипт под задачу", font=font(BLACK, 58), fill="#FFFFFF")
    d.text((60, 158), "Сбор данных • Excel • отчёты • API", font=font(REG, 23), fill="#C9D7F2")
    card(d, 60, 218, 1080, 445)
    code = [
        "import requests                 # запросы к сайту",
        "from bs4 import BeautifulSoup   # разбор HTML",
        "",
        "def collect(url):",
        "    html = requests.get(url, timeout=15).text",
        "    soup = BeautifulSoup(html, 'lxml')",
        "    return [row.get_text(' ', strip=True)",
        "            for row in soup.select('.item')]",
        "",
        "data = collect('https://example.com')",
        "save_to_excel(data, 'result.xlsx')  # сохранить",
    ]
    y = 248
    for line in code:
        d.text((90, y), line, font=font(MONO, 21), fill="#DCE6FA")
        y += 34
    d.text((60, 692), "Сбор открытых данных • Excel и CSV • регулярные отчёты", font=font(REG, 20), fill="#C9D7F2")
    d.text((60, 745), "Оценка после уточнения задачи • код и инструкция", font=font(REG, 18), fill="#8FA9D8")
    im.save(os.path.join(OUT, "python_ru.png"), quality=95)


def browser_frame(d, W, H, url, accent, title):
    d.rounded_rectangle([40, 40, W - 40, H - 40], radius=20, fill="#0E1729", outline=accent, width=2)
    d.rounded_rectangle([40, 40, W - 40, 92], radius=20, fill="#16223A")
    d.rectangle([40, 74, W - 40, 92], fill="#16223A")
    for i, col in enumerate(("#FF6B6B", "#FFC65C", "#0FA36B")):
        d.ellipse([64 + i * 26, 58, 76 + i * 26, 70], fill=col)
    d.rounded_rectangle([170, 54, W - 70, 80], radius=8, fill="#0E1729")
    d.text((190, 58), url, font=font(REG, 17), fill="#9DB2D4")
    d.text((W - 300, 102), title, font=font(BOLD, 18), fill=accent)


def case_audit():
    W, H = 1200, 800
    im = gradient(W, H, (9, 18, 32), (19, 40, 74))
    d = ImageDraw.Draw(im)
    browser_frame(d, W, H, "пример-отчёта.рф/аудит", "#1F5EFF", "Демонстрационный отчёт")
    d.text((80, 130), "Отчёт об аудите сайта", font=font(BLACK, 34), fill="#FFFFFF")
    d.text((80, 180), "Сайт: example.com  •  15 страниц  •  дата: 05.12.2026", font=font(REG, 17), fill="#9DB2D4")
    d.rounded_rectangle([80, 220, 300, 400], radius=16, fill="#132544", outline="#2A3F63")
    d.text((104, 238), "Оценка", font=font(BOLD, 18), fill="#9DB2D4")
    d.text((104, 270), "54", font=font(BLACK, 76), fill="#FFC65C")
    d.text((210, 322), "из 100", font=font(REG, 18), fill="#8FA9D8")
    d.text((104, 360), "Оценка E", font=font(BOLD, 18), fill="#E5484D")
    cats = [("Поиск", 52, "#E9A23B"), ("Видимость в ИИ", 22, "#E5484D"),
            ("Скорость", 92, "#0FA36B"), ("Безопасность", 69, "#6FA8FF")]
    y = 230
    for name, val, col in cats:
        d.text((330, y), name, font=font(REG, 18), fill="#DCE6FA")
        bar(d, 540, y + 3, 380, val, col)
        d.text((940, y - 1), str(val), font=font(BOLD, 18), fill="#FFFFFF")
        y += 45
    d.text((80, 430), "Главные находки", font=font(BOLD, 26), fill="#FFFFFF")
    rows = [("Нет H1 на главной", "Поисковики не видят главный оффер", "Критично"),
            ("Нет meta description", "Сниппет в выдаче собирается случайно", "Важно"),
            ("Нет DMARC", "Домен можно подделать в письмах", "Критично"),
            ("Контент зависит от JS", "ИИ-краулеры видят пустую страницу", "Критично")]
    y = 475
    for a, b, c in rows:
        d.rounded_rectangle([80, y, 1120, y + 62], radius=12, fill="#101F3A", outline="#23395C")
        d.text((100, y + 10), a, font=font(BOLD, 18), fill="#FFFFFF")
        d.text((100, y + 36), b, font=font(REG, 15), fill="#9DB2D4")
        col = "#E5484D" if c == "Критично" else "#E9A23B"
        d.rounded_rectangle([995, y + 17, 1100, y + 45], radius=8, fill=col)
        d.text((1012, y + 22), c, font=font(BOLD, 14), fill="#08101F")
        y += 74
    d.text((80, 770), "Демонстрационный пример. Реальные данные клиента не используются.", font=font(REG, 14), fill="#7D90B0")
    im.save(os.path.join(OUT, "case-audit.png"), quality=95)


def case_mail():
    W, H = 1200, 800
    im = gradient(W, H, (6, 25, 29), (13, 70, 72))
    d = ImageDraw.Draw(im)
    browser_frame(d, W, H, "пример-отчёта.рф/почта", "#3DDC97", "Демонстрационная проверка")
    d.text((80, 130), "Проверка почты домена", font=font(BLACK, 34), fill="#FFFFFF")
    d.text((80, 180), "Домен: example.com  •  сервис: Яндекс 360", font=font(REG, 17), fill="#9ED8D0")
    d.rounded_rectangle([80, 220, 1120, 720], radius=16, fill="#0A2426", outline="#1E5B57")
    headers = [("Запись", 110), ("Статус", 430), ("Что значит", 650)]
    for name, x in headers:
        d.text((x, 244), name, font=font(BOLD, 18), fill="#7FE0D2")
    d.line([(100, 278), (1100, 278)], fill="#1E5B57", width=2)
    rows = [("MX", "настроена", "Почта принимает письма", "#0FA36B"),
            ("SPF", "нестрогая", "Можно подделать отправителя", "#E9A23B"),
            ("DKIM", "не найдена", "Нет подписи писем", "#E5484D"),
            ("DMARC", "нет записи", "Нет правил для подделок", "#E5484D"),
            ("MTA-STS", "нет", "Нет обязательного шифрования", "#E9A23B"),
            ("Чёрные списки", "чисто", "Домен не заблокирован", "#0FA36B")]
    y = 300
    for name, status, meaning, col in rows:
        d.text((110, y), name, font=font(BOLD, 19), fill="#FFFFFF")
        d.rounded_rectangle([430, y - 4, 590, y + 26], radius=8, fill=col)
        d.text((448, y), status, font=font(BOLD, 15), fill="#06181A")
        d.text((650, y), meaning, font=font(REG, 17), fill="#C9E7E3")
        d.line([(100, y + 46), (1100, y + 46)], fill="#123C3E", width=1)
        y += 62
    d.text((80, 755), "Демонстрационный пример. Реальные данные клиента не используются.", font=font(REG, 14), fill="#6FA8A2")
    im.save(os.path.join(OUT, "case-mail.png"), quality=95)


def case_access():
    W, H = 1200, 800
    im = gradient(W, H, (20, 16, 44), (52, 44, 150))
    d = ImageDraw.Draw(im)
    browser_frame(d, W, H, "пример-отчёта.рф/доступность", "#B9A8FF", "Демонстрационный отчёт")
    d.text((80, 130), "Доступность сайта", font=font(BLACK, 34), fill="#FFFFFF")
    d.text((80, 180), "Стандарт WCAG 2.2 AA  •  проверено 12 страниц", font=font(REG, 17), fill="#D9D7FF")
    d.rounded_rectangle([80, 220, 1120, 720], radius=16, fill="#171438", outline="#4B43A8")
    checks = [("Структура и заголовки", "55", "Есть пропуски уровней", "#E9A23B"),
              ("Альтернативный текст", "63", "Часть картинок без описания", "#E9A23B"),
              ("Формы и подписи", "45", "Не все поля подписаны", "#E5484D"),
              ("Навигация с клавиатуры", "78", "Почти всё доступно", "#0FA36B"),
              ("Контраст текста", "60", "Есть слабые места", "#E9A23B"),
              ("Заявление о доступности", "0", "Документа пока нет", "#E5484D")]
    y = 248
    for name, val, note, col in checks:
        d.text((110, y), name, font=font(BOLD, 19), fill="#FFFFFF")
        d.text((480, y), note, font=font(REG, 16), fill="#C9C5F2")
        d.text((980, y), val, font=font(BLACK, 24), fill=col)
        d.line([(100, y + 50), (1100, y + 50)], fill="#2E2A5E", width=1)
        y += 66
    d.text((80, 755), "Демонстрационный пример. Это план работ, а не сертификация.", font=font(REG, 14), fill="#A9A3E8")
    im.save(os.path.join(OUT, "case-access.png"), quality=95)


def case_python():
    W, H = 1200, 800
    im = gradient(W, H, (9, 20, 36), (22, 45, 80))
    d = ImageDraw.Draw(im)
    browser_frame(d, W, H, "пример-отчёта.рф/мониторинг", "#FFC65C", "Демонстрационный дашборд")
    d.text((80, 130), "Мониторинг цен", font=font(BLACK, 34), fill="#FFFFFF")
    d.text((80, 180), "Сбор открытых данных  •  обновление раз в день  •  выгрузка в Excel", font=font(REG, 17), fill="#C9D7F2")
    d.rounded_rectangle([80, 220, 1120, 720], radius=16, fill="#101E36", outline="#2A3F63")
    headers = [("Товар", 110), ("Магазин", 520), ("Цена", 760), ("Изменение", 930)]
    for name, x in headers:
        d.text((x, 244), name, font=font(BOLD, 18), fill="#FFC65C")
    d.line([(100, 278), (1100, 278)], fill="#2A3F63", width=2)
    rows = [("Ноутбук 14 дюймов", "Магазин А", "54 990 ₽", "−1 200 ₽"),
            ("Смартфон 128 ГБ", "Магазин Б", "39 490 ₽", "без изменений"),
            ("Наушники беспроводные", "Магазин В", "8 990 ₽", "+300 ₽"),
            ("Монитор 27 дюймов", "Магазин А", "21 990 ₽", "−700 ₽"),
            ("Клавиатура механическая", "Магазин Г", "5 490 ₽", "без изменений")]
    y = 300
    for a, b, c, e in rows:
        d.text((110, y), a, font=font(REG, 18), fill="#FFFFFF")
        d.text((520, y), b, font=font(REG, 18), fill="#C9D7F2")
        d.text((760, y), c, font=font(BOLD, 18), fill="#FFFFFF")
        col = "#0FA36B" if e.startswith("−") else ("#E5484D" if e.startswith("+") else "#8FA9D8")
        d.text((930, y), e, font=font(REG, 17), fill=col)
        d.line([(100, y + 48), (1100, y + 48)], fill="#22385C", width=1)
        y += 64
    d.text((80, 755), "Демонстрационный пример. Данные вымышлены.", font=font(REG, 14), fill="#7D90B0")
    im.save(os.path.join(OUT, "case-python.png"), quality=95)


if __name__ == "__main__":
    cover_audit()
    cover_mail()
    cover_access()
    cover_python()
    case_audit()
    case_mail()
    case_access()
    case_python()
    print("готово:", sorted(os.listdir(OUT)))
