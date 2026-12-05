from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),"portfolio")
BOLD="/usr/share/fonts/truetype/lato/Lato-Bold.ttf"; BLACK="/usr/share/fonts/truetype/lato/Lato-Black.ttf"; REG="/usr/share/fonts/truetype/lato/Lato-Regular.ttf"
def f(p,s):
    try:return ImageFont.truetype(p,s)
    except:return ImageFont.load_default()
W,H=1200,800
im=Image.new("RGB",(W,H),(10,16,32)); d=ImageDraw.Draw(im)
for y in range(H):
    t=y/(H-1); d.line([(0,y),(W,y)],fill=(int(10+18*t),int(16+22*t),int(32+46*t)))
d.rectangle([0,0,14,H],fill="#8B5CF6")
d.text((70,70),"ГЕНЕРАЦИЯ ЛЕНДИНГА",font=f(BOLD,22),fill="#C4B5FD")
d.text((70,112),"Сайт, который",font=f(BLACK,58),fill="#FFFFFF")
d.text((70,176),"продаёт",font=f(BLACK,58),fill="#FFFFFF")
d.text((70,260),"Дизайн, структура и текст под ваш бизнес",font=f(REG,22),fill="#C9D7F2")
items=["Современный дизайн","Текст под задачу","Адаптивность","Запуск за 2 дня"]
y=330
for it in items:
    d.ellipse([74,y+8,90,y+24],fill="#8B5CF6")
    d.text((110,y),it,font=f(REG,26),fill="#E8EEF9"); y+=58
# browser mockup
x0,y0,x1,y1=620,130,1130,690
d.rounded_rectangle([x0,y0,x1,y1],radius=16,fill="#0F1B31",outline="#2A3F63",width=2)
d.rounded_rectangle([x0,y0,x1,y0+46],radius=16,fill="#16223A")
d.rectangle([x0,y0+32,x1,y0+46],fill="#16223A")
for i,c in enumerate(("#FF6B6B","#FFC65C","#0FA36B")):
    d.ellipse([x0+18+i*22,y0+17,x0+30+i*22,y0+29],fill=c)
d.rounded_rectangle([x0+110,y0+12,x1-20,y0+34],radius=6,fill="#0B1220")
d.text((x0+124,y0+16),"demo-landing.ru",font=f(REG,13),fill="#8FA9D8")
# landing content
d.rectangle([x0+18,y0+60,x1-18,y0+96],fill="#1B2A47")
d.text((x0+34,y0+66),"НАЗВАНИЕ КОМПАНИИ",font=f(BOLD,12),fill="#FFFFFF")
d.text((x1-170,y0+66),"Услуги   О нас   Контакты",font=f(REG,11),fill="#9DB2D4")
d.rectangle([x0+18,y0+108,x1-18,y0+300],fill="#132544")
d.text((x0+40,y0+130),"Заголовок о вашей услуге",font=f(BLACK,24),fill="#FFFFFF")
d.text((x0+40,y0+166),"Короткое описание, которое объясняет",font=f(REG,14),fill="#C9D7F2")
d.text((x0+40,y0+188),"выгоду и снимает вопросы клиента.",font=f(REG,14),fill="#C9D7F2")
d.rounded_rectangle([x0+40,y0+220,x0+210,y0+256],radius=8,fill="#8B5CF6")
d.text((x0+70,y0+229),"Оставить заявку",font=f(BOLD,13),fill="#FFFFFF")
# cards
for i,(t1,t2) in enumerate([("Услуга 1","Коротко о пользе"),("Услуга 2","Коротко о пользе"),("Услуга 3","Коротко о пользе")]):
    cx=x0+18+i*166
    d.rounded_rectangle([cx,y0+320,cx+150,y0+440],radius=10,fill="#16223A",outline="#2A3F63")
    d.rectangle([cx+14,y0+336,cx+42,y0+364],fill="#8B5CF6")
    d.text((cx+14,y0+378),t1,font=f(BOLD,13),fill="#FFFFFF")
    d.text((cx+14,y0+400),t2,font=f(REG,10),fill="#9DB2D4")
d.text((70,730),"Демонстрационный пример • без контактов и водяных знаков",font=f(REG,17),fill="#8FA9D8")
im.save(os.path.join(OUT,"landing_ru.png"),quality=95)
print("ok")
