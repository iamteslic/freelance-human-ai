from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"portfolio")
BOLD="/usr/share/fonts/truetype/lato/Lato-Bold.ttf"; BLACK="/usr/share/fonts/truetype/lato/Lato-Black.ttf"; REG="/usr/share/fonts/truetype/lato/Lato-Regular.ttf"; MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def f(p,s):
    try:return ImageFont.truetype(p,s)
    except:return ImageFont.load_default()
def grad(w,h,a,b):
    im=Image.new("RGB",(w,h),a); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/(h-1); d.line([(0,y),(w,y)],fill=tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3)))
    return im
def frame(d,W,H,url,accent,title):
    d.rounded_rectangle([40,40,W-40,H-40],radius=20,fill="#0E1729",outline=accent,width=2)
    d.rounded_rectangle([40,40,W-40,92],radius=20,fill="#16223A"); d.rectangle([40,74,W-40,92],fill="#16223A")
    for i,c in enumerate(("#FF6B6B","#FFC65C","#0FA36B")): d.ellipse([64+i*26,58,76+i*26,70],fill=c)
    d.rounded_rectangle([170,54,W-70,80],radius=8,fill="#0E1729"); d.text((190,58),url,font=f(REG,17),fill="#9DB2D4")
    d.text((W-330,102),title,font=f(BOLD,18),fill=accent)
def pcover(title,sub,bullets,c1,c2,accent,out):
    W,H=1200,800; im=grad(W,H,c1,c2); d=ImageDraw.Draw(im)
    d.rectangle([0,0,14,H],fill=accent); d.text((70,80),sub.upper(),font=f(BOLD,24),fill=accent); d.text((70,130),title,font=f(BLACK,64),fill="#FFFFFF"); d.line([(70,250),(300,250)],fill=accent,width=5)
    y=310
    for b in bullets:
        d.ellipse([74,y+8,90,y+24],fill=accent); d.text((112,y),b,font=f(REG,30),fill="#E8EEF9"); y+=78
    d.text((70,720),"Демонстрационный пример работы",font=f(REG,20),fill="#9FB3D1")
    im.save(os.path.join(OUT,out),quality=95)
def case_iot():
    W,H=1200,800; im=grad(W,H,(8,30,28),(14,70,60)); d=ImageDraw.Draw(im)
    frame(d,W,H,"пример-отчёта.рф/iot","#3DDC97","Демонстрационный пример")
    d.text((80,130),"Устройство онлайн",font=f(BLACK,34),fill="#FFFFFF")
    d.text((80,180),"ESP32 • Wi-Fi • MQTT • датчики • реле",font=f(REG,17),fill="#B9E8D8")
    # cards
    cards=[("Температура","23.4 °C","#3DDC97"),("Влажность","41 %","#6FA8FF"),("Реле","Включено","#FFC65C"),("Сигнал","−61 dBm","#C4B5FF")]
    x=80
    for name,val,col in cards:
        d.rounded_rectangle([x,220,x+245,330],radius=14,fill="#0A2426",outline="#1E5B57")
        d.text((x+18,238),name,font=f(REG,15),fill="#9ED8D0")
        d.text((x+18,270),val,font=f(BLACK,26),fill=col)
        x+=265
    # chart
    d.rounded_rectangle([80,360,760,700],radius=14,fill="#0A2426",outline="#1E5B57")
    d.text((100,380),"Показания за 24 часа",font=f(BOLD,17),fill="#FFFFFF")
    pts=[(120,620),(180,600),(240,610),(300,560),(360,575),(420,520),(480,540),(540,500),(600,515),(660,470),(720,490)]
    d.line(pts,fill="#3DDC97",width=4)
    for p in pts: d.ellipse([p[0]-4,p[1]-4,p[0]+4,p[1]+4],fill="#3DDC97")
    d.text((100,665),"Температура • влажность • состояние реле",font=f(REG,13),fill="#7FB8AE")
    # logs
    d.rounded_rectangle([790,360,1120,700],radius=14,fill="#07181A",outline="#1E5B57")
    d.text((810,380),"Журнал",font=f(BOLD,17),fill="#FFFFFF")
    logs=["12:00 датчик опрошен","12:01 реле включено","12:02 данные отправлены","12:03 связь стабильна","12:04 команда принята"]
    y=415
    for line in logs:
        d.text((810,y),line,font=f(MONO,13),fill="#9ED8D0"); y+=38
    d.text((80,735),"Демонстрационный пример. Устройство и данные вымышлены.",font=f(REG,14),fill="#7FB8AE")
    im.save(os.path.join(OUT,"case-iot.png"),quality=95)
def case_android():
    W,H=1200,800; im=grad(W,H,(18,18,40),(45,35,90)); d=ImageDraw.Draw(im)
    d.text((70,70),"МОБИЛЬНОЕ ПРИЛОЖЕНИЕ",font=f(BOLD,22),fill="#C4B5FF")
    d.text((70,110),"Android-приложение",font=f(BLACK,48),fill="#FFFFFF")
    d.text((70,175),"Kotlin • API • локальная база • сборка APK",font=f(REG,20),fill="#D9D7FF")
    # phone 1
    for ox in (70, 380):
        d.rounded_rectangle([ox,250,ox+270,720],radius=28,fill="#0F1B31",outline="#4B43A8",width=3)
        d.rounded_rectangle([ox+14,270,ox+256,700],radius=18,fill="#F6F8FC")
        d.rounded_rectangle([ox+105,282,ox+165,292],radius=5,fill="#0F1B31")
        d.text((ox+28,310),"Мои задачи",font=f(BLACK,22),fill="#171438")
        d.text((ox+28,340),"Сегодня, 5 декабря",font=f(REG,13),fill="#6B6B8A")
        items=[("Проверить заказ","В работе","#E9A23B"),("Собрать отчёт","Готово","#0FA36B"),("Позвонить клиенту","Новое","#5B9DFF")]
        y=380
        for a,b,c in items:
            d.rounded_rectangle([ox+22,y,ox+248,y+74],radius=12,fill="#FFFFFF",outline="#DDE3EC")
            d.text((ox+36,y+14),a,font=f(BOLD,14),fill="#171438"); d.text((ox+36,y+38),b,font=f(REG,12),fill=c); y+=88
        d.rounded_rectangle([ox+22,660,ox+248,690],radius=10,fill="#8B5CF6")
        d.text((ox+75,668),"Добавить задачу",font=f(BOLD,13),fill="#FFFFFF")
    # details
    d.rounded_rectangle([700,250,1130,720],radius=16,fill="#171438",outline="#4B43A8")
    d.text((725,275),"Что входит",font=f(BOLD,22),fill="#FFFFFF")
    items=["Экран списка и карточки","API и авторизация","Локальная база","Сборка APK","Инструкция по установке"]
    y=325
    for it in items:
        d.ellipse([725,y+7,737,y+19],fill="#B9A8FF"); d.text((750,y),it,font=f(REG,18),fill="#E7E5FF"); y+=62
    d.text((70,755),"Демонстрационный пример. Интерфейс и данные вымышлены.",font=f(REG,14),fill="#B9B7FF")
    im.save(os.path.join(OUT,"case-android.png"),quality=95)
def case_linux():
    W,H=1200,800; im=grad(W,H,(8,18,32),(20,40,70)); d=ImageDraw.Draw(im)
    d.text((70,70),"LINUX И АВТОМАТИЗАЦИЯ",font=f(BOLD,22),fill="#6FA8FF")
    d.text((70,110),"Скрипты и systemd",font=f(BLACK,48),fill="#FFFFFF")
    d.text((70,175),"Bash • cron • systemd • резервные копии • деплой",font=f(REG,20),fill="#C9D7F2")
    # terminal
    d.rounded_rectangle([70,240,760,720],radius=16,fill="#07101F",outline="#2A3F63")
    d.rounded_rectangle([70,240,760,285],radius=16,fill="#16223A"); d.rectangle([70,270,760,285],fill="#16223A")
    for i,c in enumerate(("#FF6B6B","#FFC65C","#0FA36B")): d.ellipse([90+i*24,252,102+i*24,264],fill=c)
    d.text((180,252),"user@server: ~",font=f(MONO,13),fill="#9DB2D4")
    lines=[("$ systemctl status backup.service","#6FA8FF"),("● backup.service - Ежедневный бэкап","#3DDC97"),("   Active: active (running)","#3DDC97"),("$ bash deploy.sh","#6FA8FF"),("Проверка конфигурации... OK","#3DDC97"),("Сборка... OK","#3DDC97"),("Перезапуск сервиса... OK","#3DDC97"),("$ crontab -l","#6FA8FF"),("0 3 * * * /opt/backup.sh","#C9D7F2")]
    y=310
    for line,col in lines:
        d.text((95,y),line,font=f(MONO,14),fill=col); y+=38
    # panel
    d.rounded_rectangle([800,240,1130,720],radius=16,fill="#101E36",outline="#2A3F63")
    d.text((825,265),"Что входит",font=f(BOLD,22),fill="#FFFFFF")
    items=["Скрипт резервного копирования","Юнит systemd","Расписание cron","Скрипт деплоя","Инструкция и проверка"]
    y=315
    for it in items:
        d.ellipse([825,y+7,837,y+19],fill="#5B9DFF"); d.text((850,y),it,font=f(REG,18),fill="#E8EEF9"); y+=62
    d.text((70,755),"Демонстрационный пример. Команды и вывод вымышлены.",font=f(REG,14),fill="#8FA9D8")
    im.save(os.path.join(OUT,"case-linux.png"),quality=95)
def kompas_placeholder():
    W,H=1200,800; im=Image.new("RGB",(W,H),(235,238,244)); d=ImageDraw.Draw(im)
    d.rectangle([40,40,W-40,H-40],outline="#222222",width=3)
    d.rectangle([70,70,W-70,H-70],outline="#222222",width=1)
    d.text((100,90),"КОМПАС-3D",font=f(BLACK,34),fill="#111111")
    d.text((100,135),"Чертёж детали / 3D-модель",font=f(REG,20),fill="#333333")
    # simple bracket drawing
    d.line([(300,300),(520,300),(520,380),(700,380),(700,460),(520,460),(520,540),(300,540)],fill="#111111",width=5)
    d.line([(300,300),(300,540)],fill="#111111",width=5)
    d.text((430,560),"120",font=f(REG,16),fill="#111111")
    d.text((710,410),"Ø 40",font=f(REG,16),fill="#111111")
    # title block
    d.rectangle([700,620,1130,730],outline="#111111",width=2)
    d.line([(700,675),(1130,675)],fill="#111111",width=1)
    d.line([(880,620),(880,730)],fill="#111111",width=1)
    d.text((720,635),"Деталь",font=f(BOLD,14),fill="#111111")
    d.text((900,635),"Масса",font=f(BOLD,14),fill="#111111")
    d.text((720,690),"Лист 1",font=f(REG,13),fill="#111111")
    d.text((900,690),"Масштаб 1:1",font=f(REG,13),fill="#111111")
    d.text((100,750),"Шаблон. Замените на реальный чертёж или 3D-модель перед публикацией.",font=f(REG,16),fill="#444444")
    im.save(os.path.join(OUT,"kompas_placeholder.png"),quality=95)
if __name__=="__main__":
    case_iot(); case_android(); case_linux(); kompas_placeholder()
    pcover("IoT и роботы","ESP32, Arduino, Raspberry Pi",["Прошивка и датчики","MQTT и Wi-Fi","Управление реле"],(8,30,28),(14,70,60),"#3DDC97","pcover-iot.png")
    pcover("Android-приложение","Мобильная разработка",["Kotlin и Java","API и база","Сборка APK"],(18,18,40),(45,35,90),"#C4B5FF","pcover-android.png")
    pcover("Linux-автоматизация","Bash и systemd",["Резервные копии","Деплой","Мониторинг"],(8,18,32),(20,40,70),"#6FA8FF","pcover-linux.png")
    pcover("IoT и роботы","Прошивка устройств",["ESP32 и Arduino","Датчики и реле","MQTT и Wi-Fi"],(8,30,28),(14,70,60),"#3DDC97","iot_ru.png")
    pcover("Android-приложение","Разработка под Android",["Экран и логика","API и база","Сборка APK"],(18,18,40),(45,35,90),"#C4B5FF","android_ru.png")
    pcover("Linux-автоматизация","Скрипты и сервисы",["Bash и systemd","Бэкапы и деплой","Мониторинг"],(8,18,32),(20,40,70),"#6FA8FF","linux_ru.png")
    print("ok")
