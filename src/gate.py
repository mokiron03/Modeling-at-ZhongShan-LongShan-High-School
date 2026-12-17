"""Street entrance, metres. Looking north from the street, west is on the left."""
from math import sin, cos, pi, tau, ceil
from random import Random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from garden import Shape, V, rgb

WALL_Y=-20.35
FRONT=-23.9
GATE_Y=-23.52
RIGHT=4.95
GAP=9.30
FOLD=1.64
SIGN=(-12.53,-22.69,.39)
SIGN_SCALE=.72
GROUP='Entrance/F1'
TILES=['b45129','c36738','b4552d','b45931','a6502d','d47742']
def face(s,pts,col,tex=False):
    s.quad(*(s.vert(p,col) for p in pts))
    if tex:s.uv.extend([(0,1),(1,1),(1,0),(0,0)])

def inscription():
    # 4:1 recessed stone face. The two lines share the centre line of the frame.
    rng=np.random.default_rng(806)
    coarse=Image.fromarray(rng.normal(128,6,(56,224)).astype('uint8')).resize((2400,600),Image.Resampling.BICUBIC)
    noise=rng.normal(0,21,(600,2400))+np.asarray(coarse).astype(float)-128
    panel=Image.fromarray(np.clip(noise[:,:,None]+[182,171,157],0,255).astype('uint8'))
    d=ImageDraw.Draw(panel)
    for w in range(17):
        shade=round(95+w*4)
        d.line([(w,599),(w,w),(2399,w)],fill=(shade,shade-10,shade-16))
    for line,size,font,spacing,y in [('龍山中學',366,'simkai.ttf',503,235),
                    ('ZHONGSHAN CITY LONGSHAN HIGH SCHOOL',84,'timesbd.ttf',0,518)]:
        ft=ImageFont.truetype('C:/Windows/Fonts/'+font,size)
        for i,word in enumerate(line if spacing else [line]):
            a,b,c,h=ft.getbbox(word)
            x=1200+(i-(len(line)-1)/2)*spacing-(a+c)/2
            top=y-(b+h)/2
            for dx,dy,col in [(-6,8,'#715449'),(-3,5,'#631421'),(0,-2,'#e06e63'),(0,0,'#b41c34')]:
                d.text((x+dx*(1 if spacing else .42),top+dy*(1 if spacing else .42)),word,font=ft,fill=col,stroke_width=5 if spacing else 1)
    return panel.resize((1920,480),Image.Resampling.LANCZOS)

def sign(e):
    x,y,a=SIGN
    k=SIGN_SCALE;size=(k,k,k)
    s=Shape()
    # Dark splayed stone plinth with four sloping faces.
    rings=[]
    for z,w,b in [(.065,3.02,.46),(1.18,1.96,.32)]:
        rings.append([s.vert((i*w,j*b,z),'313a45') for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    for i in range(4):s.quad(rings[0][i-1],rings[0][i],rings[1][i],rings[1][i-1])
    s.box(0,0,1.10,6.24,.39,2.05,'d2d0c9')
    # Mitred white stone surround with two stepped courses.
    for w,b,t,y0,color in [(3.13,1.03,.20,-.34,'faf9f4'),(2.93,.83,.16,-.283,'ecebe5')]:
        for side in [-1,1]:
            for u,v in [(V(1,0,0),V(0,0,side)),(V(0,0,1),V(side,0,0))]:
                l,h=(w,b) if u[0] else (b,w)
                origin=V(0,y0,2.125)
                outer=[origin+v*h+u*i*l for i in [-1,1]]
                inner=[origin+v*(h-t)+u*i*(l-t) for i in [-1,1]]
                face(s,[outer[0],outer[1],inner[1],inner[0]],color)
                for edge in [outer,inner]:
                    p,q=edge
                    face(s,[p,q,q+V(0,-.175-y0,0),p+V(0,-.175-y0,0)],'d4d0c7')
                s.tube(outer[0],inner[0],.006,.006,'9f9e95',5)
            for i in range(-2,3):
                s.box(i*1.23+(.53 if t<.2 else 0),y0-.002,2.125+side*(b-t/2)-t/2,.007,.008,t,'b5b4af')
    e.put(e.mesh('校牌 · 石框与基座',s),(x,y,.025),a,size,group=GROUP)
    e.material('SchoolName',inscription())
    board=Shape()
    face(board,[(-2.78,-.207,1.45),(2.78,-.207,1.45),(2.78,-.207,2.80),(-2.78,-.207,2.80)],'ffffff',True)
    e.put(e.mesh('龍山中學 · Zhongshan City Longshan High School',board,'SchoolName'),(x,y,.025),a,size,group=GROUP)
    for u in np.linspace(-2.91*k,2.91*k,19):e.block(x+u*cos(a),y+u*sin(a),0,.48*k,.93*k,.025+3.15*k)

def roof(s,x,y,z,w,d,rng):
    # A ring of rolled clay tiles over a flat centre, with raised hips.
    s.box(x,y,z-.12,w+.33,d+.33,.16,'eee1cd')
    s.box(x,y,z,w-.18,d-.18,.28,'887e73')
    for i in range(4):
        a=i*pi/2; u=V(cos(a),sin(a),0);v=V(sin(a),-cos(a),0)
        l,h=(w/2,d/2) if i%2==0 else (d/2,w/2)
        def point(b,t):
            return V(x,y,z)+u*b*(l-.14+t*.64)+v*(h-.14+t*.64)+V(0,0,.48-.45*t+.15*abs(b)**9)
        for j in range(16):
            a0=j/8-1;a1=(j+1)/8-1
            face(s,[point(a0,0),point(a1,0),point(a1,1),point(a0,1)],'9f4729')
        s.tube(point(-1,0),point(1,0),.099,.099,'a54a28',10)
        count=round((2*l+1)/.215)
        for j in range(count):
            b=-1+2*j/count
            p=point(b,0);q=point(b,1);c=rng.choice(TILES)
            s.tube(p,q,.073,.083,c,9)
            s.ball(q,(.077,.077,.08),c,8)
            if j==0:
                mid=point(b,.74)+V(0,0,.07)
                s.tube(p,mid,.105,.106,'bd5e31')
                s.tube(mid,q+v*.09+V(0,0,.2),.106,.048,'d0703b')
                s.tube(p,p+V(0,0,.18),.09,.075,'b64825')
        s.tube(point(-1,0)-V(0,0,.17),point(1,0)-V(0,0,.17),.19,.19,'85462f',8)

def hut(e,s,side,rng):
    x=side*7.2;y=FRONT+1.87;w=4.5;d=3.74
    s.box(x,y,0,w,d,3.30,'e7dbc6')
    s.box(x,y,0,w+.07,d+.07,.39,'afa499')
    e.block(x,y,0,w,d,3.88)
    for m in [-1,1]:
        s.box(x+m*2.11,FRONT,.36,.26,.21,2.98,'f5ecd9')
        s.box(x+m*2.11,FRONT,0,.31,.26,.36,'c0b39d')
    if side<0:
        for j in range(1,23):
            z=.38+.131*j
            s.box(x,FRONT-.003,z,3.99,.009,.006,'b9ae9d')
            for k in range(-5,5):s.box(x+k*.36+.18*(j%2),FRONT-.004,z-.13,.005,.009,.13,'b9ae9d')
        for i,wid in enumerate((2.06,1.68,1.32)):
            s.box(x,FRONT-.021,1.37+i*.145,wid,.04,1.12-i*.29,'302e2d')
        for i in [-1,0,1]:
            s.box(x+i*.55,FRONT-.05,1.43,.038,.055,.97,'9b9386')
            s.box(x,FRONT-.053,1.93+i*.28,1.94,.06,.03,'aaa397')
        s.box(x,FRONT-.08,1.30,2.23,.23,.074,'cdbfab')
        for i in [-1,1]:
            s.box(x+i*2.26,y,1.19,.04,2.14,1.36,'485553')
            for t in [-1,-.33,.33,1]:s.box(x+i*2.29,y+1.07*t,1.16,.065,.048,1.47,'e1dccc')
            for h in [1.17,2.18,2.57]:s.box(x+i*2.29,y,h,.063,2.24,.053,'e1dccc')
    else:
        s.box(x,FRONT-.055,.21,3.92,.18,2.92,'27272a')
        s.box(x,FRONT-.15,.30,3.72,.027,2.73,'444144')
        s.box(x,FRONT-.10,.06,4.01,.36,.17,'d9ccb3')
    roof(s,x,y,3.33,4.5,d,rng)
    p=V(side*5.34,FRONT+.24,3.94)
    s.tube(p,p+V(0,0,.94),.048,.039,'999488')
    s.ball(p+V(0,0,.97),(.097,.097,.095),'fff9e7')
    # Rear and inward door panels.
    s.box(x,y+1.88,.04,1.09,.04,2.41,'574337')
    s.box(x,y+1.91,.97,.85,.033,1.23,'53635d')
    s.box(x+.38,y+1.94,.94,.14,.048,.04,'e1d4b9')

def walls(e):
    rng=Random(198);s=Shape()
    for side,edge in [(-1,61.5),(1,32.5)]:
        hut(e,s,side,rng)
        length=edge-9.45;mid=side*(9.45+length/2);y=WALL_Y
        s.box(mid,y,.01,length,.32,2.54,'ad9384')
        e.block(mid,y,0,length,.42,2.96)
        s.box(mid,y,.01,length,.43,.28,'908377')
        s.box(mid,y,2.34,length,.47,.11,'f0e5cd')
        s.box(mid,y,2.45,length,.59,.13,'ddd0b9')
        n=round(length/4.65);space=length/n
        for i in range(n+1):
            x=side*(9.45+i*space)
            s.box(x,y,0,.26,.455,2.48,'e3d5c2')
            if i==n:continue
            m=x+side*space/2
            s.box(m,y-.17,.42,space-.58,.04,1.49,'c9b2a1')
            for k in (-1,1):
                s.box(m+k*(space/2-.33),y-.203,.34,.078,.081,1.34,'efe6d6')
                s.box(m,y-.207,1.88,space-.99,.088,.075,'efe6d6')
                s.box(m+k*(space/2-.43),y-.21,1.64,.27,.085,.075,'efe6d6')
                s.box(m+k*(space/2-.51),y-.21,1.66,.08,.085,.25,'efe6d6')
        s.box(mid,y,2.78,length+.12,.17,.32,'984324')
        for side_y in [-1,1]:
            def p(x,t):return (x,y+side_y*(.035+.5*t),2.95-.36*t)
            a,b=mid-length/2,mid+length/2
            face(s,[p(a,0),p(b,0),p(b,1),p(a,1)],'a94925')
            count=ceil(length/.224)
            for j in range(count):
                x=a+(j+.5)*length/count;c=rng.choice(TILES)
                s.tube(p(x,0),p(x,1),.068,.073,c,8)
                s.ball(p(x,1),(.071,.071,.071),c,6)
        s.box(mid,y,2.94,length+.21,.19,.12,'c46237')
    e.put(e.mesh('门房与琉璃瓦围墙',s),group=GROUP)

def accordion(e):
    # Full extension in GLB. The viewer folds the lattice against the right pier for walking.
    steel='b5bbc1';dark='484b51'
    idx=e.material('GateSteel')
    e.g['materials'][idx]['pbrMetallicRoughness'].update(metallicFactor=.35,roughnessFactor=.32)
    s=Shape();n=25;pitch=GAP/n
    for i in range(n+1):
        x=-pitch*i
        for sign in [-1,1]:
            y=sign*.146
            s.box(x,y,.145,.042,.056,1.71,steel)
            s.box(x,y,1.76,.055,.067,.071,'545860')
            s.ball((x,y,1.864),(.034,.038,.049),'d6dadf',8)
            s.box(x,y,.168,.073,.084,.135,'68696d')
            if i%2==0:
                s.ball((x,y,.113),(.108,.048,.11),'353535',8)
                s.ball((x,y*1.26,.113),(.061,.022,.061),steel,8)
            for j in [.42,1.07]:
                if i<n:
                    for step in [0,1]:
                        a=V(x,sign*(.173+.014*step),j+.64*step)
                        b=V(x-pitch,a[1],j+.64*(1-step))
                        s.tube(a,b,.021,.021,'8a8e91' if step else 'c2c6c8',6)
                    s.ball((x-pitch/2,sign*.197,j+.32),(.034,.015,.034),dark,6)
        s.box(x,0,1.82,.043,.298,.049,steel)
        s.box(x,0,.25,.048,.31,.038,dark)
    e.put(e.mesh('伸缩门 · 交叉栅格',s,'GateSteel'),(RIGHT,GATE_Y,0),group='Entrance/F1/Lattice')
    s=Shape()
    s.box(-.29,0,.09,.55,.47,1.75,steel)
    s.box(-.29,0,.13,.57,.51,.22,'545962')
    s.box(-.29,-.244,.48,.42,.026,1.05,'3e4346')
    for j in range(9):s.box(-.29,-.26,.6+.061*j,.34,.023,.019,'91999c')
    for j in [-.16,.16]:s.ball((j-.29,0,.117),(.117,.22,.117),dark)
    s.box(-.29,0,1.78,.59,.51,.088,'737a80')
    s.ball((-.29,0,1.88),(.074,.074,.099),'b63225')
    e.put(e.mesh('伸缩门 · 机头',s,'GateSteel'),(RIGHT-GAP,GATE_Y,0),group='Entrance/F1/Drive')
    e.block(RIGHT-(FOLD+.56)/2,GATE_Y,0,FOLD+.56,.51,1.93)
    e.g['extras']['gateTravel']=[RIGHT,GAP,FOLD]

def planting(e,light,dark,bush,palm):
    rng=Random(872)
    U=rng.uniform
    def put(i,x,y,z,a=0,k=1,h=1):
        e.put(i,(x,y,z),a,(k,k,h),group=GROUP)
    land=Shape()
    # Central walkway and a paved apron between the two gatehouses.
    land.box(0,-18.01,.001,9.85,11.42,.016,'c8beaf')
    for k in range(-4,5):land.box(k*1.08,-18.01,.017,.012,11.42,.003,'a89f93')
    for k in range(12):land.box(0,-12.4-k,.017,9.85,.012,.003,'afa797')
    for side in [-1,1]:
        x=side*8.22
        land.box(x,-24.1,0,2.04,.32,.19,'c4b69f')
        land.box(x,-24.1,.193,1.94,.29,.03,'6c5034')
        for j in range(-3,4):put(bush,x+.276*j,-24.11,.219,U(0,tau),.47,U(.65,.89))
    # Lawn strips on the street and behind the wall. Narrow cast stone edging.
    for side,extent in [(-1,61.5),(1,32.5)]:
        w=extent-9.45;x=side*(extent+9.45)/2
        for y,d in [(-23.34,5.54),(-17.05,5.06)]:
            land.box(x,y,.001,w,d,.086,'64833c' if side<0 else '627b35')
            for edge in (-1,1):
                land.box(x,y+edge*d/2,.006,w,.098,.118,'c3bcab')
                land.box(x+edge*w/2,y,.005,.096,d,.125,'d0c9b6')
            e.block(x,y,0,w,d,.1)
            for i in range(round(w*27)):
                p=V(U(x-w*.5,x+w*.5),U(y-d*.5,y+d*.5),.087)
                for k in [-1,1]:
                    col=rng.choice(['708737','839846','577339','7d963e','466336'])
                    q=p+V(U(-.073,.073),.027*k,U(.04,.14))
                    face(land,[p-V(.012,0,0),p+V(.012,0,0),q+V(.002,0,0),q],col)
    for side in [-1,1]:
        for i in range(2):
            xx=side*(5.95+i*2.1)
            land.loft([(xx,-13.38,.025,.66,.66),(xx,-13.38,.125,.61,.61)],'cbc3ad',24)
            land.loft([(xx,-13.38,.122,.54,.54),(xx,-13.38,.135,.54,.54)],'655042',24)
            for mesh in light:put(mesh,xx,-13.38,.13,side+i,.226,.324+.023*i)
            e.block(xx,-13.38,0,.27,.27,2.6)
        for i in range(8):
            x=side*(6.5+.85*i)
            put(bush,x,-10.75,.06,U(0,tau),1.59,U(1.78,2.83))
            e.block(x,-10.75,0,.82,.72,1.02)
    e.put(e.mesh('校门草坪与树池',land),group=GROUP)
    for x,y,w,h in [(-16.3,-16.28,.89,1.1),(-22.2,-17.4,.93,1.29),(-31,-17.8,.93,1.24),
                    (18.44,-16.2,.87,1.08),(24,-17,.94,1.29),(31,-17.45,.85,1.17)]:
        a=U(0,tau)
        for mesh in light:put(mesh,x,y,.087,a,w,h)
        e.block(x,y,0,.64,.64,5)
    for x,y,k,h in [(11.4,-21.81,.64,.50),(13.69,-22.68,.63,.43),(12.3,-23.56,.58,.35),
                    (15.9,-21.55,.78,.57),(16.74,-23.8,.6,.38),(19.56,-22.77,.73,.45),
                    (10.33,-16.53,.69,.46),(13.18,-17.02,.72,.40),(11.79,-18.4,.62,.52)]:
        put(palm,x,y,.088,U(0,tau),k,h)
        e.block(x,y,0,.32,.32,h*11)
    for x,y,n in [(10.4,-25.25,13),(10.7,-24.45,11),(17.7,-21.61,10),(-22.7,-22.21,6)]:
        for i in range(n):
            xx=x+i*.88;yy=y+U(-.22,.22)
            put(bush,xx,yy,.083,U(0,tau),U(1.45,2.10),U(1.57,2.85))
            e.block(xx,yy,0,.72,.69,.74)
    # Cloud-pruned tree beyond the school name. Broad horizontal tiers remain clear of the letters.
    s=Shape()
    trunk=[(0,0,0),(-.15,0,1.13),(.08,.05,2.27),(-.11,.16,3.36),(.23,.12,4.31),(.04,.11,4.8)]
    for i in range(5):s.tube(trunk[i],trunk[i+1],.155-.024*i,.131-.024*i,'574433')
    for i in range(16):
        a=2.4*i;r=1.45-.08*i;z=1.92+.19*i
        tip=V(cos(a)*r,sin(a)*r*.69,z)
        s.tube((0,.07,z-.54),tip,.061,.022,'544531')
        for j in range(6):
            pt=tip+V(U(-.49,.49),U(-.35,.35),U(-.09,.11))
            s.asset('bush',0,(1.33,1.03,.93),pt,rng.choice(['354f31','385931','2a452c','49703d']),a+j)
    put(e.mesh('校牌旁 · 造型树',s),-15.42,-22.51,.085,0,1.03,.82)
    e.block(-15.42,-22.51,0,.37,.37,3.91)
    s=Shape()
    s.tube((0,0,0),(0,0,.96),.072,.041,'574435')
    for j in range(24):
        a=j*2.4;h=1-2*(j+.5)/24;r=.48*(1-h*h)**.5
        s.asset('bush',0,(.99,.99,1.18),(r*cos(a),r*sin(a),.99+h*.49),rng.choice(['583833','4f493a','453431','55473c']),a)
    put(e.mesh('校牌旁 · 红叶球',s),-9.94,-22.58,.088,0,.84,.83)
    e.block(-9.94,-22.58,0,.66,.66,1.44)

def install(e,light,dark,bush,palm):
    walls(e)
    sign(e)
    accordion(e)
    planting(e,light,dark,bush,palm)
