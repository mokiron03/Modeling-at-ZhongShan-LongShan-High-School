"""West court, in metres. Looking from the office, the classrooms are on the right."""
from math import pi, sin, cos, tau, sqrt
from random import Random
import numpy as np
from PIL import Image, ImageDraw
from garden import Shape, V, rgb

GROUP='WestGarden/F1'
X0,X1=-50.,-32.5
DEPTH=30.55
RING=(-41.55,18.25)
# x, y, height to growing tip, crown width scale
PALMS=[(-40.23,6.55,14.1,.86),(-37.69,4.75,15.2,.88),
       (-35.30,7.45,13.65,.77),(-38.56,14.45,13.6,.78),
       (-36.05,18.94,14.35,.92),(-35.31,22.95,12.72,.81),
       (-40.24,23.51,10.35,.99)]
# x, y, horizontal scale, vertical scale, crown type
TREES=[(*RING,.37,.48,0),(-46.58,22.55,.25,.36,0),
       (-46.91,13.96,.23,.33,0),(-38.24,15.56,.33,.49,0),
       (-36.15,14.86,.23,.37,0),(-37.07,20.82,.35,.46,0),
       (-45.82,4.85,.26,.30,1)]
def bezier(a,b,c,d):
    return [tuple((1-t)**3*np.array(a)+3*t*(1-t)**2*np.array(b)+3*t*t*(1-t)*np.array(c)+t**3*np.array(d)) for t in np.linspace(0,1,56)]
TRAILS=[
    bezier((-48.7,8.40),(-45.91,8.95),(-45.78,10.55),(-42.18,10.52)),
    bezier((-42.18,10.52),(-38.17,10.49),(-35.91,8.86),(-33.63,7.80)),
    bezier((-42.21,10.51),(-41.15,12),(-43.1,14.37),(-42.23,16.35)),
    bezier((-41.63,20.18),(-41.28,23.98),(-47.42,23.48),(-48.1,27.7)),
    bezier((-39.53,18.47),(-38.40,18.42),(-35.12,17.36),(-33.30,17.63))]

def paving():
    # One inset texture avoids coplanar seams at the irregular path intersections.
    S=80;W=int((X1-X0)*S);H=int(DEPTH*S)
    rng=Random(882);np_rng=np.random.default_rng(348)
    def xy(x,y):return round((x-X0)*S),round((DEPTH-y)*S)
    turf=Image.new('L',(W,H),0);draw=ImageDraw.Draw(turf)
    draw.rounded_rectangle((*xy(-47.98,28.72),*xy(-33.91,1.36)),radius=47,fill=255)
    for path in TRAILS:
        draw.line([xy(*p) for p in path],fill=100,width=67,joint='curve')
    x,y=xy(*RING)
    draw.ellipse((x-193,y-193,x+193,y+193),fill=100)
    # Stop the stone inlay flush with the perimeter walk.
    draw.rectangle((0,0,xy(-47.98,0)[0],H),fill=0)
    draw.rectangle((xy(-33.91,0)[0],0,W,H),fill=0)
    # A mix of light and dark offcuts over charcoal grout.
    pattern=Image.new('RGB',(W,H),'#494640')
    paint=ImageDraw.Draw(pattern)
    palette=['#c1b9a9','#ede4d4','#9b8b7e','#807674','#a66c52','#9e9b90',
             '#d6cbb6','#d5a986','#686669','#b6afa7','#efe3ce','#79726c']
    grid=17
    corners={(i,j):(i*grid+rng.randrange(-6,7),j*grid+rng.randrange(-6,7))
             for j in range(-2,H//grid+4) for i in range(-2,W//grid+4)}
    for j in range(-1,H//grid+2):
        for i in range(-1,W//grid+2):
            pts=[corners[i,j],corners[i+1,j],corners[i+1,j+1],corners[i,j+1]]
            if rng.random()<.52:
                pts=pts[1:]+pts[:1] if rng.random()<.5 else pts
                cells=[pts[:3],pts[2:]+[pts[0]]]
            else:cells=[pts]
            for cell in cells:
                cx=sum(t[0] for t in cell)/len(cell);cy=sum(t[1] for t in cell)/len(cell)
                paint.polygon([(round(cx*.12+i*.88),round(cy*.12+j*.88)) for i,j in cell],fill=rng.choice(palette))
    # Multiscale tint, worn grass under trees, and joints in the concrete border.
    def noise(n):
        sample=np_rng.standard_normal((round(H/n),round(W/n))).astype('f')
        return np.asarray(Image.fromarray(sample).resize((W,H),Image.Resampling.BICUBIC))
    tint=10*noise(204)+6*noise(44)+6*noise(6)+13*noise(1)
    xx=np.arange(W,dtype='f')[None,:]/S+X0
    yy=DEPTH-np.arange(H,dtype='f')[:,None]/S
    wear=np.clip(.2+.2*noise(100)+.08*noise(6),0,1)
    for x,y,*_ in PALMS+TREES:
        wear+=np.exp(-((xx-x)**2+(yy-y)**2)/1.06)
    walk=np.asarray(turf)
    joints=(((yy*1.15)%1<.016)&((xx<-47.98)|(xx>-33.91)))|(((xx*1.15)%1<.016)&((yy>28.72)|(yy<1.36)))
    result=np.asarray(pattern).copy()
    for k,(grass,dust,stone) in enumerate(zip((112,140,68),(24,-20,-5),(165,160,150))):
        vals=np.where(walk==255,grass+dust*wear+tint,
             np.where(walk==100,result[:,:,k]+.45*tint,stone-29*joints+tint*.56))
        result[:,:,k]=np.clip(vals,0,255).astype('uint8')
    return Image.fromarray(result).quantize(96,dither=Image.Dither.NONE)

def cycad():
    s=Shape()
    s.loft([(0,0,0,.235,.235),(.02,0,.38,.195,.20),(0,0,.74,.22,.21),(0,0,.98,.14,.14)],'59412b',11)
    for i in range(25):
        a=2.4*i;u=V(cos(a),sin(a),0);v=V(-sin(a),cos(a),0)
        h=i/24;length=1.43-.8*h*h
        def pt(t):return u*(length*t)+V(0,0,.85+(1.01+h)*t-1.38*t*t)
        col=rgb(['2f6035','396b43','628644','416f41'][i%4])*(.73+.58*h)
        for j in range(6):s.tube(pt(j/6),pt((j+1)/6),.014,.012,col,4)
        for sign in [-1,1]:
            for j in range(18):
                t=.06+.049*j;p=pt(t)
                delta=(.16*sign*v+.12*u+V(0,0,.08))*sin(pi*t)**.68
                s.quad(*(s.vert(point,col*(.82+.18*(j%3))) for point in [p,pt(t+.048),p+delta+.027*u,p+delta]))
    return s

def install(e,oak,bush):
    condensers(e)
    rng=Random(441); U=rng.uniform
    def place(i,x,y,z=.032,a=0,scale=(1,1,1)):
        e.put(i,(x,y,z),a,scale,group=GROUP)
    surface=Shape()
    for x,y,u,v in [(X0,0,0,1),(X1,0,1,1),(X1,DEPTH,1,0),(X0,DEPTH,0,0)]:
        surface.vert((x,y,.029),'ffffff');surface.uv.append((u,v))
    surface.quad(0,1,2,3)
    e.material('WestCourtPaving',paving())
    place(e.mesh('草坪与碎石小径',surface,'WestCourtPaving'),0,0,0)
    # Tiled round planter and pale coping.
    x,y=RING
    s=Shape()
    for bottom,top,r,mat in [(.02,.088,1.585,'a78574'),(.088,.37,1.56,'ecd7b8'),(.37,.426,1.595,'bd6d59'),(.426,.49,1.625,'f6eee0')]:
        s.loft([(0,0,bottom,r,r),(0,0,top,r,r)],mat,72)
    s.loft([(0,0,.491,1.405,1.405),(0,0,.50,1.405,1.405)],'4f732b',72)
    for i in range(72):
        a=i*tau/72
        s.tube((1.56*cos(a),1.56*sin(a),.09),(1.56*cos(a),1.56*sin(a),.37),.007,.007,'b7947d',4)
    place(e.mesh('中央圆形树池',s),x,y,0)
    for j in range(-8,9):
        half=sqrt(1.62**2-(.19*j)**2)
        e.block(x,y+j*.19,0,2*half,.196,.50)
    # Smaller crown variants of the Kenney trees already loaded by the main courtyard.
    for i,(x,y,k,h,typ) in enumerate(TREES):
        z=.5 if i==0 else .032
        angle=U(0,tau)
        for mesh in oak[typ]:place(mesh,x,y,z,angle,(k,k,h))
        e.block(x,y,z,.82*k,.82*k,h*4.75)
    for a in np.arange(0,tau,.54):
        place(bush,RING[0]+1.04*cos(a),RING[1]+1.04*sin(a),.505,a,(.61,.61,.27))
    place(e.mesh('苏铁',cycad()),-43.95,9.24)
    e.block(-43.95,9.24,0,.58,.58,1.32)
    for x,y in [(-47.1,3.44),(-46.1,3.17),(-46.95,4.15),(-43.45,2.8),(-42.8,2.78),(-37.4,14.90),(-36.84,14.32)]:
        place(bush,x,y,.031,U(0,tau),(1.33,1.25,1.53))
        e.block(x,y,0,.74,.74,.61)
    # Slim ringed trunks specific to this sheltered court.
    p=Shape()
    p.loft([(0,0,0,.26,.26),(0,0,.37,.165,.165),(.03,0,5,.122,.122),(.04,0,10.92,.147,.147),(.04,0,12.28,.13,.13)],'826552',12)
    for i in range(57):
        z=.37+.19*i
        r=.165-.043*(z-.37)/4.63 if z<=5 else .122+.025*(z-5)/5.92
        x=.03*(z-.37)/4.63 if z<=5 else .03+.01*(z-5)/5.92
        p.tube((x,0,z),(x,0,z+.027),r+.005,r+.003,'a89078',12)
    p.tube((.04,0,11.06),(.04,0,12.44),.16,.125,'81914c')
    for i in range(16):
        a=i*2.4;v=V(-sin(a),cos(a),0);u=V(cos(a),sin(a),0)
        reach=U(2.34,3.16);rise=1.55+i*.252
        def pt(t):return V(.04,0,12.15+rise*t-3.56*t*t)+u*reach*t+v*.21*t*t
        col=rgb(rng.choice(['36643b','275435','3d7144','447247','527e43']))
        for j in range(7):p.tube(pt(j/7),pt((j+1)/7),.031-.003*j,.028-.003*j,col,5)
        for sign in (-1,1):
            for j in range(25):
                t=.082+j*.035;base=pt(t)
                q=base+(sign*v+u*.39-V(0,0,.78+.48*t))*(.58*sin(t*pi)**.7)
                tone=col*U(.8,1.34)
                p.quad(*(p.vert(x,tone) for x in [base,pt(t+.032),q+.044*u,q]))
    palm=e.mesh('西院高棕榈',p)
    for x,y,h,k in PALMS:
        place(palm,x,y,.029,U(0,tau),(k,k,h/12.26))
        e.block(x,y,0,.32,.32,h)

def condensers(e):
    """Paired wall mounts on the rear of each west classroom, below the glass."""
    unit=Shape()
    unit.box(0,0,0,.36,.94,.63,'d2d3cf')
    unit.box(-.183,-.306,.09,.012,.22,.45,'c1c2be')
    unit.box(-.195,-.31,.42,.014,.14,.049,'496980')
    # Recessed fan disk, hub and grill on the garden side.
    centre=unit.vert((-.192,.115,.322),'474c50')
    for j in range(32):
        a=tau*j/32
        unit.vert((-.192,.115+.256*cos(a),.322+.256*sin(a)),'545a5d')
        unit.f.append((centre,centre+1+(j+1)%32,centre+1+j))
    for j in range(-6,7):
        d=j*.039
        unit.box(-.2,.115,.313+d,.012,2*sqrt(.256**2-d*d),.011,'a7aaa8')
    unit.tube((-.211,.115,.322),(-.191,.115,.322),.259,.26,'b6bab9',32)
    unit.box(-.212,.115,.281,.012,.082,.082,'babcb9')
    for y in [-.33,.33]:
        unit.box(.03,y,-.046,.46,.043,.046,'515355')
        unit.box(.23,y,-.21,.04,.043,.61,'55565a')
    ac=e.mesh('西翼外机',unit)
    pipe=Shape()
    pipe.tube((0,0,0),(0,0,3.6),.044,.044,'ddd9d0',10)
    for h in [.25,2.97]:pipe.tube((0,0,h),(0,0,h+.044),.052,.052,'a6a099',10)
    drain=e.mesh('冷凝水管',pipe)
    for floor in range(1,4):
        tag='WestGarden/F'+str(floor)
        level=.96+(floor-1)*3.6
        for centre in (9,18.2,27.4):
            for offset in (-3.65,3.65):
                y=centre+offset
                e.put(ac,(-32.75,y,level+.125),group=tag)
                if floor==1:e.block(-32.75,y,level-.085,.43,.94,.84)
            e.put(drain,(-32.58,centre-4.50,level),group=tag)
