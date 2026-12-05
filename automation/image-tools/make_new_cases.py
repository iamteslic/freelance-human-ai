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
def pill(d,x,y,w,text,color):
    d.rounded_rectangle([x,y,x+w,y+28],radius=8,fill=color); d.text((x+12,y+5),text,font=f(BOLD,14),fill="#06101F")
def case_ai():
    W,H=1200,800; im=grad(W,H,(12,18,40),(40,30,90)); d=ImageDraw.Draw(im)
    frame(d,W,H,"пример-отчёта.рф/ии-видимость","#C4B5FF","Демонстрационный отчёт")
    d.text((80,130),"Видимость в ИИ",font=f(BLACK,34),fill="#FFFFFF")
    d.text((80,180),"ChatGPT • Perplexity • llms.txt • Schema.org",font=f(REG,17),fill="#D9D7FF")
    d.rounded_rectangle([80,220,300,400],radius=16,fill="#171438",outline="#4B43A8")
    d.text((104,238),"Оценка",font=f(BOLD,18),fill="#D9D7FF"); d.text((104,270),"46",font=f(BLACK,76),fill="#FFC65C"); d.text((210,322),"из 100",font=f(REG,18),fill="#B9B7FF"); d.text((104,360),"Оценка D",font=f(BOLD,18),fill="#E9A23B")
    rows=[("robots.txt для ИИ","закрыт GPTBot","Критично","#E5484D"),("llms.txt","нет файла","Критично","#E5484D"),("Schema.org","нет разметки","Важно","#E9A23B"),("FAQ и ответы","нет блока","Важно","#E9A23B"),("Упоминания в ChatGPT","не найдены","Важно","#E9A23B"),("Упоминания в Perplexity","не найдены","Важно","#E9A23B")]
    y=230
    for a,b,c,col in rows:
        d.rounded_rectangle([330,y,1120,y+58],radius=12,fill="#101F3A",outline="#23395C")
        d.text((350,y+8),a,font=f(BOLD,17),fill="#FFFFFF"); d.text((350,y+33),b,font=f(REG,14),fill="#9DB2D4")
        pill(d,960,y+15,130,c,col); y+=70
    d.text((80,735),"Демонстрационный пример. Не гарантия упоминаний в AI-поиске.",font=f(REG,14),fill="#A9A3E8")
    im.save(os.path.join(OUT,"case-ai.png"),quality=95)
def case_security():
    W,H=1200,800; im=grad(W,H,(8,20,38),(20,55,95)); d=ImageDraw.Draw(im)
    frame(d,W,H,"пример-отчёта.рф/безопасность","#5B9DFF","Демонстрационный отчёт")
    d.text((80,130),"Заголовки безопасности",font=f(BLACK,34),fill="#FFFFFF")
    d.text((80,180),"CSP • HSTS • X-Frame-Options • Referrer-Policy",font=f(REG,17),fill="#C9D7F2")
    d.rounded_rectangle([80,220,300,400],radius=16,fill="#132544",outline="#2A3F63")
    d.text((104,238),"Оценка",font=f(BOLD,18),fill="#C9D7F2"); d.text((104,270),"38",font=f(BLACK,76),fill="#FFC65C"); d.text((210,322),"из 100",font=f(REG,18),fill="#8FA9D8"); d.text((104,360),"Оценка E",font=f(BOLD,18),fill="#E5484D")
    rows=[("Content-Security-Policy","не настроен","Критично","#E5484D"),("Strict-Transport-Security","нет","Критично","#E5484D"),("X-Frame-Options","нет","Важно","#E9A23B"),("X-Content-Type-Options","нет","Важно","#E9A23B"),("Referrer-Policy","нет","Важно","#E9A23B"),("Permissions-Policy","нет","Средне","#6FA8FF")]
    y=230
    for a,b,c,col in rows:
        d.rounded_rectangle([330,y,1120,y+58],radius=12,fill="#101F3A",outline="#23395C")
        d.text((350,y+8),a,font=f(BOLD,17),fill="#FFFFFF"); d.text((350,y+33),b,font=f(REG,14),fill="#9DB2D4")
        pill(d,960,y+15,130,c,col); y+=70
    d.text((80,735),"Демонстрационный пример. Конфиги проверяются на тестовом окружении.",font=f(REG,14),fill="#8FA9D8")
    im.save(os.path.join(OUT,"case-security.png"),quality=95)
def case_statement():
    W,H=1200,800; im=grad(W,H,(22,18,50),(67,56,202)); d=ImageDraw.Draw(im)
    d.text((70,70),"ДОКУМЕНТ ДЛЯ САЙТА",font=f(BOLD,22),fill="#D9D7FF")
    d.text((70,110),"Заявление о доступности",font=f(BLACK,48),fill="#FFFFFF")
    d.text((70,175),"WCAG 2.2 AA • European Accessibility Act",font=f(REG,20),fill="#D9D7FF")
    # paper
    d.rounded_rectangle([70,230,760,720],radius=14,fill="#FFFFFF")
    d.text((100,255),"Заявление о доступности",font=f(BLACK,26),fill="#171438")
    d.text((100,295),"Сайт: example.com  •  Дата: 05.12.2026",font=f(REG,13),fill="#6B6B8A")
    sections=[("Статус соответствия","Сайт частично соответствует WCAG 2.2 AA."),("Что уже сделано","Доступность включена в чек-лист дизайна и приёмки."),("Известные ограничения","Часть изображений без alt-текста; не все формы подписаны."),("Обратная связь","accessibility@example.com • ответ за 5 рабочих дней."),("Порядок обжалования","Уполномоченный орган и порядок подачи жалобы.")]
    y=330
    for h,b in sections:
        d.text((100,y),h,font=f(BOLD,15),fill="#171438"); d.text((100,y+20),b,font=f(REG,12),fill="#4A4A66"); y+=68
    d.rounded_rectangle([800,230,1130,720],radius=14,fill="#171438",outline="#4B43A8")
    d.text((825,255),"Что входит",font=f(BOLD,22),fill="#FFFFFF")
    items=["Готовый HTML-документ","Раздел «Обратная связь»","Известные ограничения","Порядок обжалования","Рекомендации по публикации"]
    y=300
    for it in items:
        d.ellipse([825,y+7,837,y+19],fill="#B9A8FF"); d.text((850,y),it,font=f(REG,17),fill="#E7E5FF"); y+=62
    d.text((70,755),"Демонстрационный шаблон. Не является сертификатом соответствия.",font=f(REG,14),fill="#B9B7FF")
    im.save(os.path.join(OUT,"case-statement.png"),quality=95)
def case_hreflang():
    W,H=1200,800; im=grad(W,H,(9,20,36),(22,45,80)); d=ImageDraw.Draw(im)
    frame(d,W,H,"пример-отчёта.рф/hreflang","#FFC65C","Демонстрационный отчёт")
    d.text((80,130),"Проверка hreflang",font=f(BLACK,34),fill="#FFFFFF")
    d.text((80,180),"RU • EN • DE  •  взаимные ссылки  •  x-default",font=f(REG,17),fill="#C9D7F2")
    d.rounded_rectangle([80,220,300,400],radius=16,fill="#132544",outline="#2A3F63")
    d.text((104,238),"Оценка",font=f(BOLD,18),fill="#C9D7F2"); d.text((104,270),"52",font=f(BLACK,76),fill="#FFC65C"); d.text((210,322),"из 100",font=f(REG,18),fill="#8FA9D8"); d.text((104,360),"Оценка D",font=f(BOLD,18),fill="#E9A23B")
    # matrix
    d.rounded_rectangle([330,220,1120,520],radius=14,fill="#101E36",outline="#2A3F63")
    d.text((350,240),"Матрица языковых версий",font=f(BOLD,18),fill="#FFFFFF")
    cols=["RU","EN","DE"]; x0=560
    for i,c in enumerate(cols): d.text((x0+i*170,280),c,font=f(BOLD,18),fill="#FFC65C")
    rows=[("RU",["—","✓","✓"]),("EN",["✓","—","✓"]),("DE",["✗","✓","—"])]
    y=320
    for name,vals in rows:
        d.text((360,y+6),name,font=f(BOLD,18),fill="#FFFFFF")
        for i,v in enumerate(vals):
            col="#0FA36B" if v=="✓" else ("#E5484D" if v=="✗" else "#8FA9D8")
            d.text((x0+i*170,y+2),v,font=f(BLACK,24),fill=col)
        y+=60
    # findings
    items=[("DE не ссылается на RU","Критично"),("Нет x-default","Важно"),("canonical конфликтует","Важно")]
    y=540
    for a,b in items:
        d.rounded_rectangle([80,y,1120,y+48],radius=10,fill="#101F3A",outline="#23395C")
        d.text((100,y+13),a,font=f(BOLD,16),fill="#FFFFFF"); d.text((950,y+14),b,font=f(BOLD,14),fill="#E9A23B"); y+=58
    d.text((80,735),"Демонстрационный пример. Проверка без Google Search Console.",font=f(REG,14),fill="#8FA9D8")
    im.save(os.path.join(OUT,"case-hreflang.png"),quality=95)
def pcover(title,sub,bullets,c1,c2,accent,out):
    W,H=1200,800; im=grad(W,H,c1,c2); d=ImageDraw.Draw(im)
    d.rectangle([0,0,14,H],fill=accent); d.text((70,80),sub.upper(),font=f(BOLD,24),fill=accent); d.text((70,130),title,font=f(BLACK,64),fill="#FFFFFF"); d.line([(70,250),(300,250)],fill=accent,width=5)
    y=310
    for b in bullets:
        d.ellipse([74,y+8,90,y+24],fill=accent); d.text((112,y),b,font=f(REG,30),fill="#E8EEF9"); y+=78
    d.text((70,720),"Демонстрационный пример работы",font=f(REG,20),fill="#9FB3D1")
    im.save(os.path.join(OUT,out),quality=95)
if __name__=="__main__":
    case_ai(); case_security(); case_statement(); case_hreflang()
    pcover("Видимость в ИИ","Подготовка сайта",["llms.txt и robots.txt","Schema.org и FAQ","ChatGPT и Perplexity"],(12,18,40),(40,30,90),"#C4B5FF","pcover-ai.png")
    pcover("Безопасность сайта","Заголовки безопасности",["CSP и HSTS","9 заголовков","Конфиги Nginx и Apache"],(8,20,38),(20,55,95),"#5B9DFF","pcover-security.png")
    pcover("Доступность","Заявление по WCAG 2.2 AA",["Готовый HTML-документ","Раздел обратной связи","Порядок обжалования"],(22,18,50),(67,56,202),"#C4B5FF","pcover-statement.png")
    pcover("Мультиязычный SEO","Проверка hreflang",["Языковые версии","Взаимные ссылки","План исправлений"],(9,20,36),(22,45,80),"#FFC65C","pcover-hreflang.png")
    print("ok")
