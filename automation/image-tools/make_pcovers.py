from PIL import Image, ImageDraw, ImageFont
import os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "portfolio")
BOLD="/usr/share/fonts/truetype/lato/Lato-Bold.ttf"; BLACK="/usr/share/fonts/truetype/lato/Lato-Black.ttf"; REG="/usr/share/fonts/truetype/lato/Lato-Regular.ttf"
def f(p,s):
    try: return ImageFont.truetype(p,s)
    except: return ImageFont.load_default()
def grad(w,h,a,b):
    im=Image.new("RGB",(w,h),a); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/(h-1); d.line([(0,y),(w,y)],fill=tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3)))
    return im
def make(title, sub, bullets, c1, c2, accent, out):
    W,H=1200,800; im=grad(W,H,c1,c2); d=ImageDraw.Draw(im)
    d.rectangle([0,0,14,H],fill=accent)
    d.text((70,80), sub.upper(), font=f(BOLD,24), fill=accent)
    d.text((70,130), title, font=f(BLACK,74), fill="#FFFFFF")
    d.line([(70,250),(300,250)], fill=accent, width=5)
    y=310
    for b in bullets:
        d.ellipse([74,y+8,90,y+24], fill=accent)
        d.text((112,y), b, font=f(REG,30), fill="#E8EEF9")
        y+=78
    d.text((70,720), "Демонстрационный пример работы", font=f(REG,20), fill="#9FB3D1")
    im.save(os.path.join(OUT,out), quality=95)
make("Аудит сайта","Технический отчёт",["104 проверки","Оценка и план исправлений","Отчёт в PDF и HTML"],(8,20,38),(25,58,110),"#5B9DFF","pcover-audit.png")
make("Почта домена","Защита писем",["SPF, DKIM и DMARC","Проверка чёрных списков","Отчёт с готовыми записями"],(6,30,34),(15,90,92),"#3DDC97","pcover-mail.png")
make("Доступность","Стандарт WCAG 2.2 AA",["Аудит страниц сайта","План исправлений","Заявление о доступности"],(22,18,50),(67,56,202),"#C4B5FF","pcover-access.png")
make("Автоматизация","Скрипт под задачу",["Сбор открытых данных","Excel и CSV","Регулярные отчёты"],(10,22,40),(30,60,110),"#FFC65C","pcover-python.png")
print("ok")
