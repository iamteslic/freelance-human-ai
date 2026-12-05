import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "projects", "auditlift"))
from auditlift.report.fodt import Doc
from auditlift.report.pdf import write_pdf
class B:
    name="Пример отчёта"; color="#0F766E"; ink="#0B1B33"; website=""; email=""; phone=""; address=""
    cta_title="Так выглядит отчёт"; cta_text="Демонстрационный пример. Данные вымышлены."; cta_url=""
    footer_note="Демонстрационный пример. Не является гарантией работы конкретного устройства."
    show_powered_by=False; tagline="IoT и робототехника"
doc=Doc(B(), title="Пример проекта IoT-устройства", header_footer=True)
doc.cover_band([("ПРИМЕР ПРОЕКТА","CoverSub"),("IoT-устройство","CoverTitle"),("на ESP32","CoverTitle"),("Wi-Fi • MQTT • датчики • реле","CoverSub"),("Демонстрационный пример","CoverSmall")])
doc.spacer(0.4)
doc.p("Пример структуры проекта: состав устройства, схема, прошивка, проверка и инструкция.", "LeadText")
doc.kpi_row([("1","устройство","warn"),("3","датчика","warn"),("2","сценария","warn"),("2–3","дня","warn")])
doc.spacer(0.2)
doc.table([["Компонент","Назначение","Примечание"],
           ["ESP32","Контроллер, Wi-Fi","Питание 3.3 В"],
           ["DHT22","Температура и влажность","Цифровой датчик"],
           ["Реле","Управление нагрузкой","Через оптопару"],
           ["MQTT-сервер","Приём данных и команд","Локальный или облачный"]],
          ["4.5cm","6.0cm","6.5cm"], cell_style="CellBody")
doc.page_break()
doc.eyebrow("Что входит")
doc.h1("Прошивка и инструкция")
doc.bullets([
    "Подключение к Wi-Fi и MQTT",
    "Опрос датчиков и публикация данных",
    "Подписка на команды управления реле",
    "Локальные сценарии и защита от зависаний",
    "Схема подключения и инструкция по прошивке",
], "BodyText")
doc.h2("Пример сценария")
doc.p("Если температура выше 28 °C — включить вентилятор и отправить уведомление. Если связь потеряна — повторить подключение и продолжить локальную логику.", "BodyText")
doc.page_break()
doc.eyebrow("Проверка")
doc.h1("Что проверяется перед сдачей")
doc.bullets([
    "Стабильность подключения к Wi-Fi",
    "Корректность показаний датчиков",
    "Реакция на команды в течение 1–2 секунд",
    "Поведение при потере связи",
    "Питание и нагрев компонентов",
], "BodyText")
doc.p("Демонстрационный пример. Реальные данные и устройство не используются.", "TinyText")
out=os.path.join(ROOT,"kwork","portfolio","demo-iot.pdf")
print(write_pdf(doc,out))
