from PIL import Image, ImageDraw, ImageFont
S=2; W,H=1200,800
INK=(40,40,40); RED=(200,45,35); GRAY=(150,150,150); PAPER=(255,255,255); PANEL=(247,243,236); MEAT=(215,85,85); WOOD=(170,120,75); SKIN=(255,224,196)
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(s): return ImageFont.truetype(F,s*S,index=3)
class C:
    def __init__(s):
        s.im=Image.new('RGB',(W*S,H*S),PAPER); s.d=ImageDraw.Draw(s.im)
    def p(s,v): return [x*S for x in v]
    def line(s,pts,c=INK,w=7):
        q=[(x*S,y*S) for x,y in pts]; s.d.line(q,fill=c,width=w*S,joint='curve')
        r=w*S/2
        for x,y in (q[0],q[-1]): s.d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    def rect(s,b,fill=None,outline=INK,w=5,r=12): s.d.rounded_rectangle(s.p(b),radius=r*S,fill=fill,outline=outline,width=w*S)
    def oval(s,b,fill=None,outline=INK,w=5): s.d.ellipse(s.p(b),fill=fill,outline=outline,width=w*S)
    def text(s,x,y,t,size=32,c=INK,a='mm'): s.d.text((x*S,y*S),t,font=font(size),fill=c,anchor=a)
    def arrow(s,a,b,c=RED,w=9):
        import math
        s.line([a,b],c,w); ang=math.atan2(b[1]-a[1],b[0]-a[0])
        h=[(b[0]-32*math.cos(ang+d),b[1]-32*math.sin(ang+d)) for d in (.5,-.5)]
        s.d.polygon([(x*S,y*S) for x,y in [(b[0]+6*math.cos(ang),b[1]+6*math.sin(ang))]+h],fill=c)
    def face(s,x,y,r=38,mood='smile'):
        s.oval([x-r,y-r,x+r,y+r],fill=SKIN)
        k=r/38
        if mood=='tired':
            for dx in (-13,13): s.line([(x+(dx-6)*k,y-8*k),(x+(dx+6)*k,y-8*k)],w=4)
            s.oval([x-7*k,y+9*k,x+7*k,y+21*k],w=4)
        else:
            s.oval([x-18*k,y-13*k,x-8*k,y-3*k],fill=INK)
            if mood=='wink': s.line([(x+7*k,y-8*k),(x+19*k,y-8*k)],w=4)
            else: s.oval([x+8*k,y-13*k,x+18*k,y-3*k],fill=INK)
            s.d.pieslice(s.p([x-17*k,y-6*k,x+17*k,y+24*k]),15,165,fill=RED,outline=INK,width=3*S)
    def bubble(s,x,y,t,size=30):
        tw=s.d.textlength(t,font=font(size))/S
        s.rect([x-tw/2-18,y-28,x+tw/2+18,y+28],fill=PAPER,outline=RED,w=4,r=24); s.text(x,y-2,t,size,RED)
    def frame(s,title,sub):
        s.text(40,52,title,44,a='lm'); s.text(40,112,sub,28,RED,a='lm')
        s.rect([30,150,740,770],fill=PANEL,outline=None,w=0,r=24); s.text(385,188,'怎麼拍',32)
        s.text(975,188,'手機裡看起來',32)
        s.rect([800,215,1150,775],fill=PANEL,outline=INK,w=10,r=36)
    def save(s,n): s.im.resize((W,H),Image.LANCZOS).save(f'komazawa/shotlist/{n}.png',optimize=True)

def phone(c,x,y,h=92):  # 側面看的手機，直立
    c.rect([x-9,y-h,x+9,y],fill=INK,w=3,r=6); c.oval([x+4,y-h+8,x+16,y-h+20],fill=RED,outline=RED,w=1)
def pot(c,x,y,k=1.0):
    c.d.pieslice(c.p([x-55*k,y-45*k,x+55*k,y+45*k]),0,180,fill=(70,70,70),outline=INK,width=4*S); c.line([(x-68*k,y),(x+68*k,y)],w=8)
def lid(c,x,y,k=1.0):
    c.d.pieslice(c.p([x-58*k,y-34*k,x+58*k,y+34*k]),180,360,fill=WOOD,outline=INK,width=4*S); c.oval([x-10*k,y-48*k,x+10*k,y-30*k],fill=INK)
def cup(c,x,y,k=1.0,col=(240,185,60)):
    c.d.polygon([(a*S,b*S) for a,b in [(x-18*k,y-28*k),(x+18*k,y-28*k),(x+13*k,y+22*k),(x-13*k,y+22*k)]],fill=col,outline=INK)
    c.line([(x-18*k,y-28*k),(x-13*k,y+22*k),(x+13*k,y+22*k),(x+18*k,y-28*k),(x-18*k,y-28*k)],w=4)

# 1 全組喊新年快樂
c=C(); c.frame('1. 全組喊新年快樂','2～3 人站一排｜手機拿穩不動｜拍上半身｜拍 2 次')
floor=690
c.line([(60,floor),(710,floor)],GRAY,4)
# 拍的人
c.face(160,360); c.line([(160,400),(160,540),(130,floor)]); c.line([(160,540),(200,floor)]); c.line([(160,440),(205,475),(250,440)])
phone(c,262,470); c.text(175,730,'拿手機的人',28)
# 桌子和鍋
c.line([(360,540),(500,540)],WOOD,14); c.line([(380,545),(380,floor)],WOOD,10); c.line([(480,545),(480,floor)],WOOD,10)
pot(c,430,500); lid(c,430,430)
# 同事（排成一排，重疊畫）
for dx in (60,30,0):
    x=590+dx; col=INK if dx==0 else GRAY
    c.line([(x,370),(x,540),(x-25,floor)],col); c.line([(x,540),(x+25,floor)],col); c.face(x,330)
c.line([(590,420),(540,440),(488,432)])
c.text(600,730,'同事站桌子後面',28)
c.arrow((285,425),(365,425)); c.text(325,385,'對著拍',26,RED)
# 畫面
c.bubble(975,265,'今晚開鍋！'); c.bubble(975,335,'新年快樂！')
for x in (875,975,1075):
    c.face(x,440,36); c.line([(x,480),(x,645)],w=9)
    c.line([(875,515),(918,585)]); c.line([(1075,515),(1032,585)])
lid(c,975,585,1.25); c.arrow((1075,640),(1075,560)) if False else None
c.rect([820,655,1130,690],fill=WOOD,r=6); pot(c,975,645,1.1)
c.arrow((1120,600),(1120,520)); c.text(975,735,'喊的同時掀鍋蓋',28)
c.save('shot1')

# 2 端肉盤衝到鏡頭前
c=C(); c.frame('2. 端肉盤衝到鏡頭前','手機直的立在桌上｜鏡頭平平看出去｜走到鏡頭前停住')
floor=690
c.line([(60,floor),(710,floor)],GRAY,4)
c.line([(80,520),(300,520)],WOOD,14); c.line([(105,526),(105,floor)],WOOD,10); c.line([(275,526),(275,floor)],WOOD,10)
phone(c,230,512); cup(c,195,490,1.0,(150,200,230))
c.text(190,560,'靠著杯子撐住',26)
x=590
c.face(x,340); c.line([(x,380),(x,540),(x-55,floor)]); c.line([(x,540),(x+30,floor)]); c.line([(x,430),(x-55,480),(x-105,455)])
c.line([(x-175,455),(x-70,455)],INK,10)
for i,dx in enumerate((-160,-128,-96)): c.oval([x+dx-18,428,x+dx+22,452],fill=MEAT,w=3)
c.arrow((540,625),(370,625)); c.text(455,660,'走向手機',28,RED)
for a in range(250,400,26): c.line([(a,455),(a+12,455)],RED,4)
c.text(320,420,'鏡頭平看',24,RED)
# 錯誤示範
phone(c,95,330,70); c.line([(55,235),(150,330)],RED,9); c.line([(150,235),(55,330)],RED,9); c.text(175,230,'不要從上往下拍',26,RED,a='lm')
# 畫面
c.face(975,345,70,'wink'); c.line([(975,418),(975,500)],w=11)
c.line([(975,440),(880,480),(860,560)],w=10); c.line([(975,440),(1070,480),(1090,560)],w=10)
c.oval([830,500,1120,650],fill=(235,235,235),w=6)
for bx,by in ((860,530),(945,515),(1030,535),(895,580),(985,585)): c.oval([bx,by,bx+75,by+48],fill=MEAT,w=4)
for dx in (-1,1): c.line([(975+dx*120,290),(975+dx*150,265)],RED,6); c.line([(975+dx*125,350),(975+dx*158,345)],RED,6)
c.text(975,715,'肉盤看起來很大',30)
c.save('shot2')

# 3 收工
c=C(); c.frame('3. 收工','打烊後｜從正面拍｜拍上半身')
floor=690
c.line([(60,floor),(710,floor)],GRAY,4)
c.face(150,360); c.line([(150,400),(150,540),(120,floor)]); c.line([(150,540),(190,floor)]); c.line([(150,440),(195,475),(240,440)])
phone(c,252,470); c.text(165,730,'拿手機的人',28)
c.arrow((275,425),(360,425)); c.text(318,385,'從正面',26,RED)
# 坐著乾杯的人與累癱的人
c.line([(380,560),(690,560)],WOOD,14); c.line([(400,566),(400,floor)],WOOD,10); c.line([(670,566),(670,floor)],WOOD,10)
c.face(440,390); c.line([(440,430),(440,555)]); c.line([(440,460),(490,475),(525,440)]); cup(c,528,425)
c.face(630,390); c.line([(630,430),(630,555)]); c.line([(630,460),(580,475),(545,440)]); cup(c,543,425)
c.text(535,730,'同事坐著或站著都可以',28)
c.bubble(975,265,'收工！',34)
for x,dx in ((870,1),(1080,-1)):
    c.face(x,420,42); c.line([(x,466),(x,640)],w=10); c.line([(x,505),(x+45*dx,520),(x+88*dx,455)],w=9)
cup(c,955,432,1.3); cup(c,995,432,1.3)
for a,b,d,e in ((975,395,975,365),(948,398,930,372),(1002,398,1020,372)): c.line([(a,b),(d,e)],RED,6)
c.face(975,590,40,'tired'); c.rect([830,625,1120,665],fill=WOOD,r=6); c.text(975,715,'累癱趴桌也可以',30)
c.save('shot3')
