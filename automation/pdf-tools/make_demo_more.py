import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "projects", "auditlift"))
from auditlift.report.fodt import Doc
from auditlift.report.pdf import write_pdf

class B:
    def __init__(self, color, tagline):
        self.name = "Пример отчёта"; self.color = color; self.ink = "#0B1B33"
        self.website = ""; self.email = ""; self.phone = ""; self.address = ""
        self.cta_title = "Так выглядит результат"; self.cta_text = "Демонстрационный пример."
        self.cta_url = ""; self.footer_note = "Демонстрационный пример."
        self.show_powered_by = False; self.tagline = tagline

def mail():
    doc=Doc(B("#0F766E","Почта домена"), title="Пример проверки почты домена", header_footer=True)
    doc.cover_band([("ПРИМЕР ОТЧЁТА","CoverSub"),("Почта","CoverTitle"),("домена","CoverTitle"),("SPF • DKIM • DMARC","CoverSub"),("Демонстрационный пример","CoverSmall")])
    doc.spacer(0.4); doc.p("Пример структуры отчёта: MX, SPF, DKIM, DMARC, MTA-STS и чёрные списки.", "LeadText")
    doc.kpi_row([("57","Оценка","warn"),("2","Критично","bad"),("2","Важно","warn"),("1","Домен","warn")])
    doc.spacer(0.2)
    doc.table([["Запись","Статус","Что сделать"],
               ["MX","настроена","Оставить"],
               ["SPF","нестрогая","Добавить -all после проверки"],
               ["DKIM","не найдена","Опубликовать селектор"],
               ["DMARC","нет записи","p=none, затем quarantine"],
               ["MTA-STS","нет","Добавить политику"],
               ["Чёрные списки","чисто","Планово проверять"]],
              ["4.2cm","3.0cm","9.8cm"], cell_style="CellBody")
    doc.page_break(); doc.eyebrow("Что входит"); doc.h1("Отчёт и записи")
    doc.bullets(["Проверка MX, SPF, DKIM, DMARC","Готовые DNS-записи","Проверка чёрных списков","Инструкция для регистратора"], "BodyText")
    doc.p("Демонстрационный пример. Не является гарантией доставляемости.", "TinyText")
    print(write_pdf(doc, os.path.join(ROOT,"portfolio","demo-mail.pdf")))

def python():
    doc=Doc(B("#1F5EFF","Python-данные"), title="Пример очистки CSV", header_footer=True)
    doc.cover_band([("ПРИМЕР РЕЗУЛЬТАТА","CoverSub"),("Очистка","CoverTitle"),("CSV","CoverTitle"),("Python • Excel • отчёт","CoverSub"),("Демонстрационный пример","CoverSmall")])
    doc.spacer(0.4); doc.p("Пример: грязный CSV → проверка → дедупликация → чистый CSV и сводка.", "LeadText")
    doc.kpi_row([("4","Строк","warn"),("3","Осталось","warn"),("1","Дубль","warn"),("0","Ошибок","good")])
    doc.spacer(0.2)
    doc.table([["До","После","Что сделано"],
               ["Иван, ivan@example.com","Иван, ivan@example.com","Убраны пробелы"],
               ["Иван, ivan@example.com","—","Дубль удалён"],
               ["Мария, maria@example.com","Мария, maria@example.com","Нормализовано"],
               ["Пустая строка","—","Удалена"]],
              ["6.0cm","5.0cm","5.6cm"], cell_style="CellBody")
    doc.page_break(); doc.eyebrow("Что входит"); doc.h1("Скрипт и результат")
    doc.bullets(["Скрипт с комментариями","Очищенный CSV","JSON-сводка","Инструкция запуска"], "BodyText")
    doc.p("Демонстрационный пример. Данные вымышлены.", "TinyText")
    print(write_pdf(doc, os.path.join(ROOT,"portfolio","demo-python.pdf")))

def linux():
    doc=Doc(B("#1F5EFF","Linux-автоматизация"), title="Пример Linux-автоматизации", header_footer=True)
    doc.cover_band([("ПРИМЕР РЕЗУЛЬТАТА","CoverSub"),("Linux","CoverTitle"),("автоматизация","CoverTitle"),("bash • systemd • backup","CoverSub"),("Демонстрационный пример","CoverSmall")])
    doc.spacer(0.4); doc.p("Пример: backup.sh + systemd + deploy.sh + проверка.", "LeadText")
    doc.kpi_row([("3","Скрипта","warn"),("1","Сервис","warn"),("7","Дней","warn"),("0","Секретов","good")])
    doc.spacer(0.2)
    doc.table([["Файл","Назначение","Проверка"],
               ["backup.sh","Архив файлов и базы","Запуск вручную"],
               ["backup.service","Ежедневный запуск","systemctl status"],
               ["deploy.sh","git pull + rsync","Тестовый стенд"]],
              ["4.5cm","7.0cm","6.0cm"], cell_style="CellBody")
    doc.page_break(); doc.eyebrow("Что входит"); doc.h1("Скрипты и инструкция")
    doc.bullets(["Bash с проверками","systemd-юнит","Ротация 7 дней","Инструкция и откат"], "BodyText")
    doc.p("Демонстрационный пример. Команды вымышлены.", "TinyText")
    print(write_pdf(doc, os.path.join(ROOT,"portfolio","demo-linux.pdf")))

def android():
    doc=Doc(B("#4338CA","Android"), title="Пример Android-приложения", header_footer=True)
    doc.cover_band([("ПРИМЕР РЕЗУЛЬТАТА","CoverSub"),("Android","CoverTitle"),("приложение","CoverTitle"),("Kotlin • API • APK","CoverSub"),("Демонстрационный пример","CoverSmall")])
    doc.spacer(0.4); doc.p("Пример: экран списка, карточки, API, локальная база и сборка APK.", "LeadText")
    doc.kpi_row([("1","Экран","warn"),("3","Карточки","warn"),("1","API","warn"),("1","APK","warn")])
    doc.spacer(0.2)
    doc.table([["Слой","Что входит","Проверка"],
               ["UI","Список и карточки","Запуск на устройстве"],
               ["Данные","API/локальная база","Пустые состояния"],
               ["Сборка","APK","Установка вручную"]],
              ["4.0cm","7.0cm","6.5cm"], cell_style="CellBody")
    doc.page_break(); doc.eyebrow("Что входит"); doc.h1("Экран и сборка")
    doc.bullets(["Экран списка","Карточки","API/база","APK и инструкция"], "BodyText")
    doc.p("Демонстрационный пример. Интерфейс вымышлен.", "TinyText")
    print(write_pdf(doc, os.path.join(ROOT,"portfolio","demo-android.pdf")))

if __name__ == "__main__":
    mail(); python(); linux(); android()
