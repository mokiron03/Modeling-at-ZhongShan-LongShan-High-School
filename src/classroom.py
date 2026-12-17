"""West, second floor, middle classroom only. Local +Y towards the teacher."""
from math import sin, cos, pi, tau
from random import Random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from garden import Shape, V, rgb

# The door wall is on the right when looking at the front.
X,Y,Z=-28.445,13.75,4.574
W,L,H=7.75,8.90,3.366
GROUP='WestClassroom/F2'
DAYS=6
COLS=(-2.95,-2.35,-1.21,-.61,.61,1.21,2.35,2.95)
ROWS=[1.77+.99*i for i in range(6)]
LECTERN_Y=ROWS[-1]+.215+.026+.025+.385  # desk depth/2, row jitter, clearance and lectern depth/2
STEEL='d2d6cd'
DARK='34363a'
OAK='c58b42'
INK='#f0f0de'

@lru_cache(None)
def font(n,file='msyhbd.ttc'):
    return ImageFont.truetype('C:/Windows/Fonts/'+file,n)
def label(d,x,y,msg,n,c=INK,file='msyhbd.ttc',stroke=0):
    f=font(n,file)
    a,b,r,t=f.getbbox(msg)
    d.text((x-(a+r)/2,y-(t+b)/2),msg,c,f,stroke_width=stroke)

def chalk(back):
    # A lightly erased board and individual chalk notes in varying hands.
    w,h=(2600,700) if back else (2250,640)
    g=np.random.default_rng(43)
    grain=g.normal(0,5,(h,w))
    for k in [6,35,110]:
        t=Image.fromarray(g.normal(0,3.3,(h//k,w//k)).astype('f')).resize((w,h),Image.Resampling.BICUBIC)
        grain+=np.asarray(t)
    arr=np.clip(grain[:,:,None]+[33,62,55],0,255).astype('uint8')
    board=Image.fromarray(arr)
    d=ImageDraw.Draw(board)
    rng=Random(31)
    def note(x,y,msg,n,angle,c=INK):
        paper=Image.new('RGBA',((len(msg)+1)*n,n*2))
        for i,ch in enumerate(msg):
            im=Image.new('RGBA',(n+12,n+12))
            label(ImageDraw.Draw(im),n/2+6,n/2+6,ch,n,c,'simkai.ttf',rng.choice([0,0,1]))
            paper.alpha_composite(im.rotate(rng.uniform(-9,9),Image.Resampling.BICUBIC),(int((i+.42)*n),int(n/2-6+rng.uniform(-.09,.09)*n)))
        paper=paper.rotate(angle,Image.Resampling.BICUBIC,expand=True)
        board.paste(paper,(int(x-paper.width/2),int(y-paper.height/2)),paper)
    def heart(x,y,r,c):
        d.line([(x+r*sin(t)**3,y-r*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/16) for t in np.linspace(0,tau,65)],c,4)
    if back:
        colors=['#f4eade','#fdf3cc','#b2dadd','#c7e0d5','#efafaf','#eed877','#efeddf']
        words='一战成名 /我要上岸！/冲鸭/阿铭/小林/奔赴山海/小许/心之所向/一定行/上岸见/不留遗憾/星星/高考必胜/子涵/南方见！/要争气呀/阿杰/好好睡觉/追光/金榜题名/大力出奇迹/小周/鹏程万里/写满青春/青春无悔/我的大学/加油啊！/一鸣/来日方长/梦想成真/未来可期/超常发挥/拼到最后/去看海！/夏天见/再坚持一下/明天会更好/小陈/小黄/热爱不息/小郭/顶峰相见/出发！/向阳生长/落笔生花/小王/小张/我能行/熬夜冠军/小梁/一研/陈同学/小吴/小何/小马/小蔡/小杨/阿文/不负韶华/致青春/梦想起飞/小李/再见啦/小林同学/广州等我/小赵/等我！/前程似锦/不负自己/小苏/好久不见/小余/小邓/小谢'.split('/')
        rng.shuffle(words)
        for j in range(7):
            for i in range(10):
                if j in [2,3,4] and 3<=i<=6:continue
                x=137+i*257+rng.randint(-25,24);y=61+j*96+rng.randint(-18,18)
                msg=words.pop()
                n=rng.randint(43,68) if len(msg)<4 else rng.randint(36,49)
                col=rng.choice(colors)
                note(x,y,msg,n,rng.randrange(-16,18),col)
                if rng.random()<.31:d.arc((x-91,y+12,x+101,y+41),2,178,col,3)
                if rng.random()<.29:heart(x+96,y-14,14,col)
        note(1280,288,'高考必胜！',132,3,'#ffe586')
        note(1305,423,'我们，顶峰相见',79,-3,'#f3eee7')
        d.arc((895,402,1670,491),6,176,'#ceb17c',5)
        heart(890,316,55,'#f9afba');heart(1716,350,51,'#e0b8bd')
    else:
        note(286,86,'最后一课',68,2,'#ffe5a1')
        note(275,209,'沉着  冷静',50,-4)
        note(288,320,'细心  规范',49,4)
        note(270,503,'相信自己！',69,6,'#f8c2af')
        note(1972,110,'高考加油',76,-3,'#fde689')
        note(1972,297,'愿你落笔生花',55,5)
        note(1970,421,'圆梦今夏',62,-5,'#f3b2ad')
        heart(1980,540,39,'#f3b2ad')
        d.arc((1770,101,2190,200),0,178,INK,4)
    a=np.asarray(board).copy()
    erased=g.random((h,w))<.12
    a[erased]=arr[erased]
    return Image.fromarray(a).quantize(96,dither=Image.Dither.NONE)

def countdown():
    p=Image.new('RGB',(1000,520),'#c59948');d=ImageDraw.Draw(p)
    d.rectangle((17,17,982,502),'#222529','#fae3a0',5)
    label(d,492,105,'距 离 高 考 还 有',82,'#ffdc86')
    label(d,159,290,'决胜',94,'white','simkai.ttf',2)
    label(d,159,398,'高考',94,'white','simkai.ttf',2)
    for j,ch in enumerate(f'{DAYS:03d}'):
        x=387+179*j
        d.rounded_rectangle((x-83,204,x+82,463),10,'#fffdeb')
        label(d,x,337,ch,222,'#b1181a','arialbd.ttf')
    label(d,901,353,'天',103,'#fff4be')
    return p

def lesson():
    # Original final-revision slide, laid out for a 16:9 classroom display.
    p=Image.new('RGB',(1280,720),'#163e75');d=ImageDraw.Draw(p)
    for i in range(720):d.line((0,i,1280,i),(24+i//45,59+i//21,109+i//16))
    d.rounded_rectangle((40,126,1238,656),18,'#f4f8ff')
    d.text((55,29),'高三数学  /  考前回顾',font=font(48),fill='white')
    d.text((1001,51),'解析几何',font=font(33),fill='#a8e3ff')
    d.line((625,166,625,610),'#cbd9eb',3)
    label(d,315,219,'抛物线的定义',55,'#214673')
    for i,msg in enumerate(['平面内到一个定点和一条定直线','距离相等的点的轨迹。','定点称为焦点，定直线称为准线。']):
        label(d,330,315+57*i,msg,30,'#273f58','msyh.ttc')
    d.rounded_rectangle((115,495,555,596),20,'#dfebfa')
    label(d,335,542,'y² = 2px   (p > 0)',50,'#15559e','timesbd.ttf')
    d.line((671,395,1190,395),'#2a425a',4);d.line((846,160,846,628),'#2a425a',4)
    d.line((776,166,776,615),'#bc5361',4)
    d.line([(846+t*t/280,395-t) for t in range(-220,221)],'#2566bb',6)
    d.line((776,255,916,255,916,395),'#dc8434',5)
    for x,y,t in [(776,255,'H'),(916,255,'P'),(916,395,'F'),(846,395,'O')]:
        d.ellipse((x-7,y-7,x+7,y+7),'#202f4b')
        label(d,x+24,y+20,t,32,'#1f364d','timesbd.ttf')
    label(d,1080,298,'|PF| = |PH|',31,'#9a4225','timesbd.ttf')
    return p

def strip(words):
    p=Image.new('RGB',(2450,158),'#fbf9ef');d=ImageDraw.Draw(p)
    for k in range(3):
        d.line([(x,142+k*4+5*sin(x/68+k)) for x in range(2450)],['#afbbbd','#9caba9','#d1d1c2'][k],3)
    for i,ch in enumerate(words):
        label(d,1225+(i-(len(words)-1)/2)*min(117,2250/len(words)),72,ch,112,'#95252a','simkai.ttf',2)
    return p

def poster(title,color):
    p=Image.new('RGB',(330,500),'#fffaf1');d=ImageDraw.Draw(p)
    d.rectangle((0,0,330,83),color);label(d,165,42,title,41,'white')
    for j in range(10):
        for i in range(6):
            d.rectangle((14+50*i,100+j*38,64+50*i,138+j*38),outline='#a8a8a0')
            label(d,40+i*50,118+j*38,'语数英物化生体自习'[(7*i+j*2)%9],21,'#394650','simkai.ttf')
    return p

def clock():
    p=Image.new('RGB',(320,320),'#f5f4e8');d=ImageDraw.Draw(p)
    for i in range(60):
        a=tau*i/60
        def at(r):return (160+r*sin(a),160-r*cos(a))
        d.line([at(150),at(137 if i%5 else 130)],'#313a34',3)
        if i%5==0:label(d,*at(110),str(i//5 or 12),31,'#343634','arialbd.ttf')
    for a,l,t in [(10.15,76,10),(2,108,6)]:
        d.line((160,160,160+sin(a*pi/6)*l,160-cos(a*pi/6)*l),'#242720',t)
    d.line((160,160,119,271),'#c11a1b',3)
    return p

def quad(s,points,uv=((0,1),(1,1),(1,0),(0,0)),col='ffffff'):
    s.quad(*(s.vert(pt,col) for pt in points))
    s.uv.extend(uv)

class Interior:
    def __init__(self,e):
        self.e=e
    def mesh(self,name,s,mat='RoomPaint',img=None):
        if img is not None:self.e.material(mat,img)
        return self.e.mesh(name,s,mat)
    def place(self,idx,x=0,y=0,z=0,a=0):
        self.e.put(idx,(X+x,Y+y,Z+z),a,group=GROUP)
    def block(self,x,y,w,d,h,z=0):
        self.e.block(X+x,Y+y,Z+z,w,d,h)
    def wall(self,name,img,x,z,w,h,b=0,depth=.074):
        # The back wall is viewed looking south; reverse its horizontal axis.
        s=Shape();y=depth if b else L-depth;k=-1 if b else 1
        quad(s,[(x+i*w*k/2,y,z+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        self.place(self.mesh(name,s,'Room_'+name,img))

def boards(room,s):
    for back in [0,1]:
        def at(t):return t if back else L-t
        w=5.56 if back else 5.27;h=1.48;z=1.725
        s.box(0,at(.046),z-h/2-.068,w+.14,.09,h+.136,'5e5041')
        for a in [-1,1]:
            s.box(a*(w/2+.029),at(.083),z-h/2-.055,.062,.043,h+.11,'ac925e')
            s.box(0,at(.084),z+a*(h/2+.027)-.028,w+.14,.045,.056,'ad9464')
        s.box(0,at(.121),z-h/2-.086,w+.14,.17,.036,'afa791')
        room.wall('毕业留言板' if back else '教学黑板',chalk(back),0,z,w,h,back,.096)
        for j,c in enumerate(['efedd9','ecd58a','e6afba','eeeeee']):
            s.box(.53+j*.11,at(.148),.935,.076,.016,.016,c)
        s.box(-1.71,at(.151),.935,.153,.066,.054,'574337')
        words='入室即静，就坐即学，矢志不移，拼吧！' if back else '拼一个秋冬春夏，梦十载花落吾家。'
        room.wall('后墙标语' if back else '考前寄语',strip(words),0,2.766,6.46,.382,back,.032)
        for sign in [-1,1]:
            if not back and sign<0:continue
            x=sign*3.23
            room.wall(('后墙' if back else '讲台')+('左' if sign<0 else '右')+'公告',
                      poster('课程表' if sign>0 else '值日表','#ab4441' if sign>0 else '#317e89'),x,1.67,.696,1.05,back,.037)
    # Front display and its metal sliding tracks.
    s.box(0,L-.124,.982,2.63,.06,1.48,'202529')
    room.wall('多媒体',lesson(),0,1.738,2.49,1.40,depth=.158)
    s.box(0,L-.16,.977,2.66,.045,.062,'6a7176')
    s.box(1.20,L-.185,1,.019,.01,.015,'93ff97')
    s.box(-3.23,L-.042,1.49,1.024,.082,.55,'91612b')
    room.wall('高考倒计时',countdown(),-3.23,1.765,1.012,.534,depth=.085)
    room.wall('冲刺',strip('全力以赴'),-3.23,2.19,.975,.146,depth=.027)
    # Clock, speaker boxes and conduit.
    s.tube((0,L-.01,3.155),(0,L-.097,3.155),.176,.177,'8a887c',36)
    clockface=Shape();clockface.vert((0,L-.098,3.155),'ffffff');clockface.uv.append((.5,.5))
    for j in range(40):
        a=tau*j/40
        clockface.vert((.169*cos(a),L-.098,3.155+.169*sin(a)),'ffffff')
        clockface.uv.append((.5+.5*cos(a),.5-.5*sin(a)))
        clockface.f.append((0,j+1,1+(j+1)%40))
    room.place(room.mesh('挂钟',clockface,'Room_clock',clock()))
    for side in [-1,1]:
        x=side*3.51
        s.box(x,L-.123,2.24,.303,.226,.592,'cbc5b0')
        for zz,r in [(2.42,.109),(2.67,.061)]:
            s.ball((x,L-.234,zz),(r,.028,r),'323331')
            s.ball((x,L-.25,zz),(r*.47,.026,r*.47),'545658')
        s.box(x,L-.053,2.83,.023,.027,.52,'afa99a')
    # Lectern and teacher's monitor.
    s.box(0,LECTERN_Y,0,1.52,.66,.074,'656561')
    s.box(0,LECTERN_Y,.074,1.43,.602,.89,'b1b7b4')
    s.box(0,LECTERN_Y-.31,.144,1.31,.034,.74,'dadcd5')
    for i in range(6):s.box(.39,LECTERN_Y-.332,.3+.039*i,.34,.015,.017,'747777')
    s.box(0,LECTERN_Y,.958,1.64,.77,.076,'87563b')
    # Flush lectern control surface keeps the presentation visible.
    s.box(-.39,LECTERN_Y-.05,1.034,.506,.32,.026,'33383a')
    s.box(-.39,LECTERN_Y-.05,1.060,.462,.274,.003,'2a445a')
    for i in range(4):s.box(-.60,LECTERN_Y-.14+i*.049,1.063,.016,.021,.003,'74afca')
    s.box(.235,LECTERN_Y,1.034,.343,.24,.024,'f3edd8')
    s.box(.243,LECTERN_Y+.04,1.058,.343,.16,.009,'fdeedc')
    room.block(0,LECTERN_Y,1.64,.77,1.04)

def flooring():
    w=1240;h=1424
    u=np.arange(w)[None,:]/160-W/2;v=L-np.arange(h)[:,None]/160
    tone=1.-.12*np.exp(-np.minimum(W/2-abs(u),np.minimum(v,L-v))/.16)
    for x in COLS:
        for y in ROWS:
            i,j=round((x+W/2)*160),round((L-y)*160)
            dx=slice(max(0,i-105),i+105);dy=slice(j-95,j+170)
            tone[dy,dx]-=.26*np.exp(-((u[:,dx]-x)/.331)**2-((v[dy]-y+.18)/.476)**2)
            for k in [-1,1]:
                for yy,xx in [(y,.241),(y-.43,.155)]:
                    tone[dy,dx]-=.28*np.exp(-((u[:,dx]-x-k*xx)/.064)**2-((v[dy]-yy)/.208)**6)
    tone-=.24*np.exp(-(u/.88)**4-((v-LECTERN_Y)/.442)**4)
    tile=np.random.default_rng(114).uniform(.965,1.025,(16,15))
    tone*=tile[np.floor(v/.6).astype(int),np.floor((u+4.2)/.6).astype(int)]
    tone*=np.where((v%.6<.009)|((u+4.2)%.6<.009),.72,1.)
    return Image.fromarray(np.clip(tone[:,:,None]*[222,212,201],0,255).astype('uint8'))

def walls(room,s):
    fl=Shape()
    quad(fl,[(-W/2,0,.005),(W/2,0,.005),(W/2,L,.005),(-W/2,L,.005)])
    room.place(room.mesh('浅色方砖',fl,'Room_tiles',flooring()))
    for k in (-1,1):
        y=.007 if k<0 else L-.007
        s.box(0,y,0,W,.014,H,'fffef8')
        s.box(0,y-k*.014,0,W,.019,1.12,'e7e9e3')
        s.box(0,y-k*.024,1.12,W,.029,.025,'c5c7c1')
        s.box(0,y-k*.024,0,W,.026,.083,'a09e91')
        for i in range(-6,7):s.box(.6*i,y-k*.024,.08,.005,.003,1.04,'c2c1bb')
        for i in range(1,4):s.box(0,y-k*.024,.28*i,W,.004,.005,'bec0b8')
        x=k*(W/2-.007)
        # Side window walls leave the existing glazing and both doorways clear.
        a,b=(0,L) if k<0 else (1.445,L-1.445)
        s.box(x,L/2,2.684,.014,L,H-2.685,'fffffa')
        s.box(x,L/2,2.916,.083,L,.45,'fafbf7')
        s.box(x,L/2,0,.016,b-a,.811,'ecefe8')
        s.box(x-k*.01,L/2,0,.028,b-a,.088,'aba798')
        for i in (1,2):s.box(x-k*.009,L/2,.27*i,.004,b-a,.006,'c3c4bd')
        for i in range(int((b-a)/.6)+1):s.box(x-k*.009,a+i*.6,.09,.004,.006,.72,'c5c6c0')
        n,ratio=(3,.76) if k<0 else (2,.84)
        bay=(b-a)/n
        for j in range(n+1):
            pos=a+j*bay
            width=bay*(1-ratio)
            if j==0 or j==n:
                width/=2
                pos+=width*.5*(1 if j==0 else -1)
            s.box(x,pos,.811,.016,width,1.88,'fcfcf4')
        s.box(x-k*.119,L/2,2.781,.033,b-a,.033,'d1cec2')
    s.box(0,L/2,H-.016,W,L,.014,'fafbf6')

def fixtures(room,s):
    for y in [2.71,5.92]:s.box(0,y,H-.226,W,.202,.213,'fbfaf4')
    lamps=Shape()
    for y in (1.37,4.29,7.31):
        for x in (-2.57,0,2.57):
            s.box(x,y,3.171,.19,1.366,.068,'b4b9b7')
            for yy in [y-.55,y+.55]:s.box(x,yy,3.23,.034,.034,.128,'d1d1c9')
            for k in (-1,1):lamps.box(x+k*.051,y,3.138,.059,1.32,.034,'fffef1')
    room.place(room.mesh('日光灯',lamps,'RoomLight'))
    fan=Shape()
    fan.tube((0,0,.026),(0,0,.43),.025,.025,'a2a7a2')
    fan.ball((0,0,.056),(.085,.085,.111),'828786')
    for i in range(3):
        a=tau*i/3
        pts=[(.035,-.02),(.201,-.069),(.232,.027),(.063,.032)]
        fan.quad(*(fan.vert((u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),-.014+v*.29),'40474a') for u,v in pts))
    for i in range(24):
        a=i*tau/24
        def pt(j,r,z):return (.01+r*cos(j),r*sin(j),z)
        fan.tube(pt(a,.262,.015),pt(a+tau/24,.262,.015),.009,.009,'6f7773',5)
        fan.tube(pt(a,.262,.015),pt(a,.044,-.081),.003,.003,'9da6a4',4)
    fan.ball((0,0,-.078),(.058,.058,.02),'747b7b')
    fid=room.mesh('吊扇',fan)
    for y in [1.66,4.31,7.33]:
        for x in [-1.32,1.32]:room.place(fid,x,y,2.93,y)
    s.box(.63,6.49,2.89,.058,.066,.47,'373936')
    s.box(.63,6.49,2.793,.43,.329,.146,'cbcdcb')
    s.box(.63,6.32,2.814,.387,.02,.096,'242625')
    s.ball((.751,6.66,2.85),(.047,.04,.047),'203339')
    s.box(3.52,6.06,2.66,.614,1.204,.393,'c5c5bc')
    s.box(3.204,6.06,2.73,.021,1.10,.233,'444946')
    for j in range(24):s.box(3.18,5.54+j*.045,2.74,.026,.013,.209,'a1acac')
    for y in (5.58,6.54):s.box(3.48,y,3.04,.022,.026,.321,'818884')
    room.block(3.52,6.06,.62,1.2,.41,2.66)
    room.block(.63,6.49,.43,.33,.16,2.79)

def rounded(s,x,y,z,w,d,h,r,c):
    ring=[]
    for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for m in range(4):
            a=(k+m/3)*pi/2
            ring.append((x+i*(w/2-r)+r*cos(a),y+j*(d/2-r)+r*sin(a)))
    n=len(ring);base=len(s.p)
    for depth in (z,z+h):
        for u,v in ring:s.vert((u,v,depth),c)
    for i in range(n):
        a=base+i;b=base+(i+1)%n
        s.quad(a,b,b+n,a+n)
        if 0<i<n-1:
            s.f.extend([(base,b,a),(base+n,a+n,b+n)])

def furniture(room):
    desk=Shape();chair=Shape()
    rounded(desk,0,0,.728,.59,.427,.031,.021,'956332')
    rounded(desk,0,0,.742,.592,.43,.019,.021,'dfa757')
    desk.box(0,0,.572,.514,.353,.018,'c3ccc8')
    desk.box(0,.17,.588,.507,.018,.141,'b7c0bc')
    desk.box(0,-.173,.557,.512,.023,.023,'d5d8cb')
    for side in [-1,1]:
        desk.box(.252*side,0,.587,.019,.348,.14,'cbd1c9')
        for s,x,length,r,top in [(desk,.236,.43,.018,.723),(chair,.152,.377,.015,.424)]:
            u=side*x
            s.box(u,0,.012,r*2.25,length,.043,STEEL)
            s.box(u,.022,.045,r*2.08,.039,top-.045,STEEL)
            for k in [-1,1]:
                s.box(u,k*(length/2-.02),.005,r*2.6,.039,.058,DARK)
            for i in range(7):
                def pt(t):
                    return (u,(-.126+(.31 if s==desk else -.08)*sin(t*pi)+.145*t) if s==desk else .106-.151*sin(t*pi)-.09*t,.047+(top-.12)*t)
                s.tube(pt(i/7),pt((i+1)/7),r*.83,r*.83,STEEL,6)
        u=side*.149
        for p,q in [((u,.12,.413),(u,-.16,.413)),((u,-.16,.413),(u,-.209,.457)),((u,-.209,.457),(u,-.244,.824))]:
            chair.tube(p,q,.016,.016,STEEL,8)
        for t in [-.117,.13]:chair.ball((u,t,.454),(.006,.006,.003),'abaea9',6)
    desk.box(0,.04,.131,.48,.028,.035,STEEL)
    chair.box(0,.015,.15,.307,.025,.026,STEEL)
    rounded(chair,0,0,.422,.392,.357,.031,.038,'d59b4c')
    chair.box(0,-.222,.653,.393,.027,.174,'b77835')
    chair.box(0,-.219,.814,.38,.026,.012,'e8b769')
    for x in [-.151,.151]:
        for z in [.688,.781]:chair.ball((x,-.203,z),(.006,.006,.006),'8a8981',6)
    return room.mesh('木面钢架课桌',desk),room.mesh('木背椅',chair)

def stationery():
    # Shared atlas for textbooks, revision booklets and exam sheets.
    sheet=Image.new('RGB',(1280,1728),'#fffdf4')
    rng=Random(772)
    colors=['#2b7d82','#365d90','#b05c46','#ba842e','#457857','#814e6c']
    for i in range(12):
        page=Image.new('RGB',(320,432),'#fffef6')
        d=ImageDraw.Draw(page)
        if i<6:
            col=colors[i]
            d.rectangle((0,0,320,38),col)
            label(d,160,20,'普通高中  ·  高三总复习',16,'white')
            label(d,160,111,['语文','数学','英语','物理','生物','化学'][i],63,col)
            label(d,160,177,'专题突破    精讲精练',19,'#464341')
            d.polygon([(0,283),(320,201),(320,432),(0,432)],col)
            for j in range(9):d.arc((76+j*11,247,371+j*18,493),125,314,'#efebce',3)
            label(d,88,383,'高考 · 冲刺',21,'white','simkai.ttf')
        else:
            col='#373a42'
            label(d,160,27,['数学模拟试卷','语文综合测试','英语限时训练','物理复习提纲','考前易错题','答 题 卡'][i-6],18,col)
            label(d,160,53,'班级 ______   姓名 ______   学号 ____',11,col)
            for j in range(19):
                y=73+18*j
                for k in range(2):
                    x=21+k*147
                    for seg in range(rng.randint(4,9)):
                        a=x+seg*15
                        for sub in range(3):
                            d.line((a,y+sub*3,a+rng.randint(6,14),y+sub*3),rng.choice(['#747677','#555659','#a6aaa9']))
                if j%4==0:d.line((21,y+11,292,y+11),'#a7b0b7')
                if i>8 and rng.random()<.4:d.line((x,y,x+5,y+7,x+20,y-9),'#b42f2a',2)
        sheet.paste(page,(i%4*320,i//4*432))
    return sheet

def objects(room):
    rng=Random(668);u=rng.uniform;detail=Random(488)
    desk,chair=furniture(room)
    stacks=Shape();printed=Shape()
    colors=['518da1','e1d4b7','bc6744','a8c9ca','efca77','6c9f89','b6b3ce','e4e1d3','e7c8be','739bbf']
    def book(x,y,z,w,d,h,a,cover,index=None):
        def loc(i,j,k):return (x+i*cos(a)-j*sin(a),y+i*sin(a)+j*cos(a),z+k)
        def layer(t):return [loc(i*w/2,j*d/2,t) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        p=layer(0);q=layer(h)
        edge=rng.choice(['e9e2d3','f3ead6','d9d5cc','eee8da','fffdf1'])
        for i in range(4):
            for bottom,top,tint in ([(0,h,cover)] if i==0 or h<.005 else [(0,h-.002,edge),(h-.002,h,cover)]):
                corners=[layer(bottom)[i-1],layer(bottom)[i],layer(top)[i],layer(top)[i-1]]
                stacks.quad(*(stacks.vert(v,tint) for v in corners))
        stacks.quad(*(stacks.vert(pt,cover) for pt in reversed(p)))
        if index is None:stacks.quad(*(stacks.vert(pt,cover) for pt in q))
        else:
            left=index%4/4;top=index//4/3
            quad(printed,q,[(left+.002,top+.331),(left+.248,top+.331),(left+.248,top+.002),(left+.002,top+.002)])
        return z+h
    def spread(x,y,z,a):
        # Two gently curved leaves, with a dipped binding and curled outer corners.
        def pt(side,t,k):
            i=side*t*.142;j=k*.101
            return (x+i*cos(a)-j*sin(a),y+i*sin(a)+j*cos(a),z+.009+.016*sin(pi*t)+.006*t*t*(1+k))
        for side in [-1,1]:
            idx=rng.randint(6,10);tx=idx%4/4;ty=idx//4/3
            for j in range(8):
                a0=j/8;a1=(j+1)/8
                corners=[(a0,-1),(a1,-1),(a1,1),(a0,1)]
                if side<0:corners.reverse()
                quad(printed,[pt(side,t,k) for t,k in corners],[(tx+(.002+.246*(t if side>0 else 1-t)),ty+(.002 if k>0 else .331)) for t,k in corners])
                for k in [-1,1]:
                    p,q=pt(side,a0,k),pt(side,a1,k)
                    stacks.quad(*(stacks.vert(v,'e5dbca') for v in [p,q,(*q[:2],z),(*p[:2],z)]))
            p,q=pt(side,1,-1),pt(side,1,1)
            stacks.quad(*(stacks.vert(v,'d6cfbb') for v in [p,q,(*q[:2],z),(*p[:2],z)]))
    heights=[]
    for row,base in enumerate(ROWS):
        for col,x in enumerate(COLS):
            y=base+detail.uniform(-.026,.026)
            room.place(desk,x,y)
            cy=y-u(.398,.452)
            room.place(chair,x+u(-.024,.024),cy,0,u(-.134,.134))
            room.block(x,y,.588,.424,.761)
            room.block(x,cy-.025,.397,.453,.82)
            for j in range(rng.randint(0,3)):
                book(x-.082,y-.006,.592+.031*j,.245,.313,.031,u(-.09,.09),rng.choice(colors))
            sign=rng.choice([-1,1])
            n=rng.choice([3,4,6,7,9,10,12,14,16,18,21])
            z=.761
            for j in range(n):
                side=rng.random()<.15
                w,d=(.273,.206) if side else (.209,.284)
                a=u(-.225,.225)+rng.choice([0,0,0,pi])
                z=book(x+sign*.152+u(-.018,.018),y+.041+u(-.022,.022),z,w*u(.94,1.03),d*u(.92,1.03),u(.012,.032),a,rng.choice(colors),rng.randrange(9) if j==n-1 else None)
            if (row+col)%4==1:
                z=book(x+sign*.15,y+.04,z,.213,.297,.003,u(-.28,.28),'fff7ec',rng.randint(6,11))
            room.block(x+sign*.152,y+.041,.226,.286,z-.761,.761)
            heights.append(round(z-.761,3))
            # Loose papers, askew, always facing the seated reader.
            z=.7614
            for j in range(rng.randrange(2,6)):
                z=book(x-sign*.122+u(-.012,.012),y-.044+u(-.011,.011),z,.21,.295,.0017,u(-.188,.188),'faf6ed',rng.randrange(6,12))
            if (row*3+col)%6==0:
                spread(x-sign*.132,y-.06,z,detail.uniform(-.19,.18))
            elif rng.random()<.77:
                a=x-sign*.118
                offset=detail.uniform(-.11,.093)
                angle=detail.uniform(-1.17,1.38);ca=cos(angle);sa=sin(angle)
                def pen(t):return (a+t*ca,y-.05+offset+t*sa,z+.006)
                stacks.tube(pen(-.07),pen(.06),.005,.006,rng.choice(['243751','202429','ab2a26']),6)
                stacks.tube(pen(.06),pen(.077),.006,.001,'aeaca0',6)
            if rng.random()<.41:
                a=x-sign*.184;b=y+.159
                c=rng.choice(['4c615d','e4cfb7','414852','cc6c4d','8baead'])
                stacks.loft([(a,b,.761,.036,.036),(a,b,.955,.036,.036),(a,b,.967,.031,.031)],c,10)
                stacks.loft([(a,b,.967,.034,.034),(a,b,.994,.034,.034)],'373937',10)
            elif rng.random()<.55:
                rounded(stacks,x-sign*.14,y+.155,.761,.214,.065,.041,.02,rng.choice(['b1b6ae','c59487','415375']))
    room.place(room.mesh('教材与试卷堆',stacks))
    room.place(room.mesh('封面与试题',printed,'Room_paper',stationery()))
    return heights

def install(e):
    room=Interior(e)
    s=Shape()
    walls(room,s);boards(room,s);fixtures(room,s)
    room.place(room.mesh('西二中间教室 · 装修与讲台',s))
    heights=objects(room)
    e.g['extras']['classroom']={'group':GROUP,'countdown':DAYS,'rows':len(ROWS),'columns':len(COLS),'bookHeights':heights}
