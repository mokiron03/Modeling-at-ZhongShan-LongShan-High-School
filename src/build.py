"""Longshan / facade study. Run from project folder: python src/build.py
Model axes in metres: +X east wing, +Y toward playground, +Z up.
Geometry is defined as independent, reusable closed components for Sculta.
"""
from pathlib import Path
from collections import defaultdict
from contextlib import contextmanager
from math import *
import json, os, subprocess, shutil, base64
from PIL import ImageFont
ROOT=Path(__file__).resolve().parent.parent
os.chdir(ROOT)
S=Path("src")
SC=shutil.which("sculta") or str(Path(os.environ["LOCALAPPDATA"])/"Programs/Sculta/sculta.exe")
# Main facade: fixed 44 m between wings. 3 classrooms with intervening stairs.
C=2.48                 # corridor clear zone (adjust before regenerating)
H=3.60                 # typical floor-to-floor
Z=.96                  # raised first floor
MC=12.0                # central bay width
EAST_END=22.0           # upper main block stops at the courtyard face of East
EAST_BACK=43.5          # rear wall shared by the lower main block and East
PLATFORM_SIDE=10.68     # F2 side returns of the main entrance platform
SW=4.4                 # main stairs outside the three arches
MID=MC/2
IA,IB,IV=1.50,5.60,38.75  # internal stair in the rear east corner of room 4
AW=.10                 # stair enclosure wall thickness
WX=-32.5               # western edge of the former first window bay
J=WX+(-24.55-WX)/2     # eastern edge. The stair tower is exactly one bay wide
WX0=(WX+J)/2
WBREAK=[4.4,13.6,22.8,32]  # from academy to main
LAB_N=6
OFF_N=LAB_N
E=-24.55  # second window bay at the junction
ELBOW=WX-2.25
RETURN=1.45
PAL=dict(academywall='b6ac9f',roofgray="a69e9a",rooftone="736f70",cream="eddfc6",ivory="fff4de",pale="f6eddd",rim="d4c1a6",sand="c2b499",
    rose="d9957c",pink="e5b49f",tile="e79943",tile2="f1ae50",ridge="bb6029",
    darktile="a84b29",slab="beb7a9",floor="dbd4c6",inside="e8d4b3",hall="d2d1c6",bath="b2c5c9",crown="aea193",
    gray="958e81",ash="807e75",paver="c5c2ba",path="b5afa4",joint="ada79d",line="ded6c6",
    stone="c0aa8c",lightstone="e4cba2",brick="817b70",red="95382a",ruby="ae3320",
    wood="6a3728",gold="f4c978",black="352c26",metal="6e7979",steel="a9b8b7",
    jade="529974",alloy="abb5ae",recess="354642",sill="e3ddc4",chrome="c2caca",tray="707976",pipe="e4e0cd",diffuser="fff8de",ceramic="e4dbc1",pillar="f2e7c9",railface="e7dcc3",glass="92c9cb",sky="628495",shade="2a4048",door="455653",screen="49282b",
    wc1="628e9b",wc2="be796f",shadow="645e54",asphalt="858889")
parts=defaultdict(list)
labels=[]
stairs=[]
rooms=[]
offices=[]
def setup(g,n=1,x=0,y=0,a=0,roof=False):
    global group,ox,oy,ang,co,si
    group=g+'/'+('Roof' if roof else 'F')+str(n)
    ox,oy,ang=x,y,a
    co,si=round(cos(radians(a)),9),round(sin(radians(a)),9)
def xy(x,y):return ox+co*x-si*y,oy+si*x+co*y
def add(shape,m,x,y,z,scale=(1,1,1),a=0):
    assert min(scale)>0,(group,scale)
    parts[group,m,shape].append(((*xy(x,y),z),(0,0,a+ang),scale))
def b(x,y,z,w,d,h,m='cream',a=0): # bottom z, XY center
    if min(w,d,h)>.0001:add('box(1,1,1)',m,x,y,z+h/2,(w,d,h),a)
def rect(x1,y1,x2,y2,z,h,m):b((x1+x2)/2,(y1+y2)/2,z,x2-x1,y2-y1,h,m)
def cyl(x,y,z,r,h,m):add('cyl(1,1,segs=12)',m,x,y,z+h/2,(r,r,h))
def fmt(k):
    if isinstance(k,(int,float)):return str(round(k,5)) if abs(k)>.000005 else '0'
    return ('[' if isinstance(k,list) else '(')+','.join(fmt(q) for q in k)+(']' if isinstance(k,list) else ')')
def profile(x,y,z,pts,depth,m,along=False):
    # Extrude a vertical XZ or YZ polygon, centered on the depth axis
    add('extrude2d('+fmt(pts)+','+fmt(-depth/2)+','+fmt(depth/2)+')|rot(90,0,0)',m,x,y,z,a=90 if along else 0)
def ramp(x,y,z,w,run,rise,t,m):
    profile(x,y,z,[(0,0),(run,rise),(run,rise+t),(0,t)],w,m,True)
def zf(n):return Z+H*(n-1)
def mark(name,x,y,n=1,kind='room'):
    labels.append([name,*[round(v,3) for v in xy(x,y)],n,kind])
def slab(a,c,v,d,z,m='floor',t=.22):rect(a,v,c,d,z-t,t,m)
def base(x1,x2,y1,y2):
    rect(x1,y1,x2,y2,0,Z-.21,'gray')
    rect(x1-.03,y1-.03,x2+.03,y2+.03,.17,.18,'ash')
# A fixed seed keeps each room consistent in the walkthrough and the GLB.
from random import Random
from hashlib import sha256
CURTAIN_RATE=.32
CURTAIN_SEED=104
glazing=[]
def drape(x,y,z,w,h,side,fraction):
    # Pleated fabric on the room side of the wall, in two leaves.
    width=(w+.055)*fraction/2
    track=y-side*.165
    for sign in (-1,1):
        centre=x+sign*((w+.055)-width)/2
        folds=max(4,round(width/.128))
        strip=[(i/(folds*4)-.5,.033*sin(i*pi/2)) for i in range(folds*4+1)]
        outline=strip+[(xx,yy+.009) for xx,yy in reversed(strip)]
        add('extrude2d('+fmt(outline)+',0,1)','jade',centre,track,z-.075,(width,1,h+.155))
    b(x,track,z+h+.073,w+.15,.046,.032,'alloy')

def window(x,y,z,w,h,side=-1,curtain=False):
    # Closed, clear glazing. A fixed transom above sliding sashes in two tracks.
    k=max(2,min(6,round(w/.63)))
    split=h*.685
    b(x,y,z,w,.012,h,'glass')
    for j in range(k+1):
        xx=x+w*(j/k-.5)
        b(xx,y,z,.043,.102,h,'alloy')
        if 0<j<k:
            b(xx+.024,y+side*.042,z+.035,.024,.041,split-.038,'recess')
    for level,thick in [(.024,.048),(split,.068),(h-.024,.048)]:
        b(x,y,z+level-thick/2,w+.034,.117,thick,'alloy')
    for sg in (-1,1):
        b(x,y+sg*.038,z+.048,w,.011,.015,'recess')
        b(x+sg*(w/k-.012),y+side*.057,z+split*.46,.021,.016,.108,'recess')
    b(x,y,z-.045,w+.058,.263,.045,'sill')
    fraction=0
    if curtain:
        seed=sha256(str((CURTAIN_SEED,group,tuple(round(q,3) for q in xy(x,y)))).encode()).digest()
        rng=Random(seed)
        if group=='West/F2' and WBREAK[1]<x<WBREAK[2]:
            fraction=.42 if x<17.0 else (.31 if x<20 else .48)
            drape(x,y,z,w,h,side,fraction)
        elif rng.random()<CURTAIN_RATE:
            fraction=rng.choice([1,1,1,.86,.67])
            drape(x,y,z,w,h,side,fraction)
    glazing.append([group,*xy(x,y),z,w,h,fraction])
def windows(a,c,y,z,h=H,side=-1,count=3,ratio=.76,mat='cream',curtain=False):
    bay=(c-a)/count
    b((a+c)/2,y,z,c-a,.18,.88,mat)
    b((a+c)/2,y,z+2.68,c-a,.18,h-2.68,mat)
    for j in range(count):
        x=a+bay*(j+.5)
        for sign in (-1,1):b(x+sign*bay*(1+ratio)/4,y,z+.88,bay*(1-ratio)/2,.18,1.8,mat)
        window(x,y,z+.88,bay*ratio,1.8,side,curtain=curtain)

def fixed_opening(x,y,z,w,d,h,apron,win_h,win_w,along=False):
    # Service and stair windows previously placed against an uninterrupted wall.
    def piece(u,v,dz,l,t,ht,mat):
        if along:b(x+v,y+u,z+dz,t,l,ht,mat)
        else:b(x+u,y+v,z+dz,l,t,ht,mat)
    piece(0,0,0,w,d,apron,'cream')
    piece(0,0,apron+win_h,w,d,h-apron-win_h,'cream')
    for s in (-1,1):
        piece(s*(w+win_w)/4,0,apron,(w-win_w)/2,d,win_h,'cream')
    piece(0,0,apron,win_w,.012,win_h,'glass')
    for i in range(4):piece(win_w*(i/3-.5),0,apron,.045,.1,win_h,'alloy')
    for dh in [0,win_h*.69,win_h]:piece(0,0,apron+dh-.025,win_w,.115,.05,'alloy')
def portal(x,y,z,w=1.16,mat='door'):
    global group
    original=group
    for i in (-1,1):b(x+i*w*.5,y,z,.085,.225,2.45,mat)
    if group.startswith('Office/'):group=group.replace('Office/','OfficeLintel/')
    b(x,y,z+2.36,w+.08,.23,.09,mat)
    b(x,y,z+2.45,w,.014,.34,'glass')
    b(x,y,z+2.45,.047,.08,.34,'alloy')
    b(x,y,z+2.79,w+.12,.20,H-2.79-.22,'ceramic')
    group=original
def paired_front(a,c,v,z):
    # Identical pair of classroom doors and corridor windows in both buildings.
    for x in [a+1.01,c-1.01]:
        portal(x,v,z)
    b(a+.215,v,z,.43,.18,H-.22,'ceramic')
    b(c-.215,v,z,.43,.18,H-.22,'ceramic')
    windows(a+1.59,c-1.59,v,z,H-.22,-1,max(2,round((c-a-3.18)/3)),.84,'ceramic',True)
def classroom(a,c,front,back,z,n,title,doors=2):
    # The classroom clear volume is deliberately empty. Two unfilled doors.
    v=front+C
    w=c-a
    if n!=5:rect(a+.14,v+.085,c-.14,back-.17,z,.014,'inside')
    b(a+.075,(v+back)/2,z,.15,back-v,H-.22,'pale')
    b(c-.075,(v+back)/2,z,.15,back-v,H-.22,'pale')
    windows(a+.15,c-.15,back-.09,z,H-.22,1,3,curtain=True)
    if doors==2:
        paired_front(a,c,v,z)
    else:
        portal(a+1,v,z)
        b(a+.21,v,z,.42,.18,H-.22)
        windows(a+1.58,c,v,z,H-.22,-1,2)
    mark(title,(a+c)/2,(v+back)/2,n)
    rooms.append((group,title,a,c,v,back))
@contextmanager
def rail():
    # Rendered in the same floor group. The walker uses this subgroup for rail landings.
    global group
    saved=group
    group+='/Rails'
    try:yield
    finally:group=saved

def tube(x,y,z,r,length,axis,m):
    if axis=='z':cyl(x,y,z-length/2,r,length,m)
    elif axis=='x':add('cyl(1,1,segs=12)|rot(0,90,0)',m,x,y,z,(length,r,r))
    else:add('cyl(1,1,segs=12)|rot(90,0,0)',m,x,y,z,(r,length,r))

def handrail(x,v,z,w,n,base=.945):
    # Model the socket, collar and round stainless handrail at the original height.
    tube(x,v,z+1.091,.030,w,'x','chrome')
    for i in range(n):
        xx=x+((i+.5)/n-.5)*w
        tube(xx,v,z+(base+1.091)/2,.019,1.091-base,'z','chrome')
        cyl(xx,v,z+base,.042,.014,'chrome')
    for sg in (-1,1):
        tube(x+sg*(w-.026)/2,v,z+1.091,.045,.026,'x','chrome')

def services(a,c,v,z,bays,downpipes=()):
    # Ceiling channel and paired hangers at each bay, rainwater risers by the piers.
    mid=(a+c)/2
    track=v+C-.44
    b(mid,track,z+3.005,c-a,.156,.086,'tray')
    b(mid,track-.078,z+3.068,c-a,.013,.026,'alloy')
    for j in range(bays):
        x=a+(c-a)*(j+.5)/bays
        for sg in (-1,1):b(x,track+sg*.105,z+2.979,.012,.012,.4,'recess')
        b(x,track,z+2.979,.047,.262,.026,'alloy')
        if j%2==0:
            b(x,v+C*.5,z+3.337,.88,.168,.040,'sill')
            b(x,v+C*.5,z+3.321,.827,.14,.017,'diffuser')
    for x in downpipes:
        y=v+C-.174
        cyl(x,y,z,.058,3.226,'pipe')
        for dh in (.07,2.71,3.12):
            cyl(x,y,z+dh,.068,.049,'pipe')
            b(x,y+.066,z+dh,.084,.063,.034,'alloy')
        tube(x,(v+.24+y)/2,z+3.224,.057,y-v-.24,'y','pipe')
        cyl(x,v+.24,z+3.194,.058,.189,'pipe')

@rail()
def panel(u,v,z,w,j=0,lab=False):
    b(u,v,z,w,.185,.87,'railface')
    b(u,v-.101,z+.105,w-.21,.032,.62,'pale' if not lab else 'rose')
    if j%3==1 and not lab:
        add("box(1,1,1)|rot(0,45,0)",'sand',u,v-.128,z+.42,(.25,.04,.25))
    b(u,v,z+.86,w+.015,.25,.085,'ivory')
    handrail(u,v,z,w,max(1,round(w/1.1)))
def gallery(a,c,v,z,n,count,lab=False,platform=False):
    w=(c-a)/count
    b((a+c)/2,v+.12,z+H-.40,c-a,.43,.39,'cream')
    b((a+c)/2,v-.11,z+H-.38,c-a,.06,.09,'rim')
    if lab:
        # Continuous cantilevered gallery: horizontal rails only above the fascia.
        if n>1:
            with rail():
                b((a+c)/2,v,z,c-a,.187,.87,'railface')
                b((a+c)/2,v,z+.86,c-a,.25,.085,'ivory')
                handrail((a+c)/2,v,z,c-a,2*count)
                for j in range(count):
                    mid=a+w*(j+.5)
                    wide=w*.73
                    b(mid,v-.105,z+.13,wide,.038,.57,'rose')
                    for sg in (-1,1):
                        b(mid+sg*(wide*.5+.075),v-.106,z+.23,.15,.036,.37,'rose')

        return
    for j in range(count+1):
        x=a+w*j
        b(x,v,z,.32,.39,H-.02,'pillar')
        if n<=1 or j==count:continue
        start,end=x+.16,x+w-.16
        # Stop the last panel at the side parapet. Keep every structural post.
        if platform:
            if c<=0:end=min(end,-PLATFORM_SIDE)
            else:start=max(start,PLATFORM_SIDE)
        if end>start:panel((start+end)/2,v,z,end-start,j,lab)
def arch(a,c,v,z,h=H,wpost=.45,platform=False):
    w=(c-a)/3
    for i in range(4):
        b(a+w*i,v,z,wpost,.61,h,'cream')
    for j in range(3):
        x=a+w*(j+.5)
        r=(w-wpost)/2+.01
        pts=[(-r,h)]+[(r*t,h-.90+.53*(1-t*t)) for t in [i/10 for i in range(-10,11)]]+[(r,h)]
        profile(x,v,z,pts,.54,'cream')
        if platform:continue
        with rail():
            b(x,v,z,w-wpost,.27,.82,'cream')
            b(x,v,z+.82,w-wpost,.31,.075,'ivory')
            handrail(x,v,z,w-wpost,3,.895)
def surround(x1,x2,y1,y2,z,h=.62,m='cream',skip=''):
    for sx,v in [('f',y1),('b',y2)]:
        if sx not in skip:
            b((x1+x2)/2,v,z,x2-x1,.18,h,m)
            b((x1+x2)/2,v,z+h,x2-x1+.055,.24,.069,'rim')
    for sy,u in [('l',x1),('r',x2)]:
        if sy not in skip:
            b(u,(y1+y2)/2,z,.18,y2-y1,h,m)
            b(u,(y1+y2)/2,z+h,.24,y2-y1+.04,.069,'rim')
# Collect in world space so joins across rotated wings share one hip or valley.
eaves=[]
def skirt(a,c,v,z,side=-1,rise=.56):
    if group.startswith('Academy'):
        straight_skirt(a,c,v,z,side,rise)
        return
    p,q=xy(a,v),xy(c,v)
    axis=int(abs(si)>.5)
    eaves.append((axis,*sorted([p[axis],q[axis]]),p[1-axis],z,side*(co-si),rise,group))

def straight_skirt(a,c,v,z,side=-1,rise=.56):
    w=c-a
    b((a+c)/2,v+.09*side,z-.14,w,.7,.19,'ivory')
    b((a+c)/2,v,z+.045,w,.25,rise-.015,'cream')
    shape=[(.125*side,rise+.05),(.125*side,rise+.13),(.59*side,.11),(.59*side,.02)]
    if side<0:shape.reverse()
    profile((a+c)/2,v,z,shape,w,'tile',True)
    b((a+c)/2,v+.116*side,z+rise+.056,w,.18,.107,'ridge')
    b((a+c)/2,v+.56*side,z+.018,w,.12,.108,'tile2')
    # A repeating tiled eave
    for j in range(ceil(w/.32)):
        profile(a+(j+.5)*w/ceil(w/.32),v,z+.032,shape,.048,'tile2',True)

def finish_eaves():
    global group
    joins={}
    for i,(axis,a,c,v,z,sg,h,g) in enumerate(eaves):
        for j,(other,l,r,u,t,ds,k,_) in enumerate(eaves[:i]):
            if axis==other or abs(t-z)>.001:continue
            for m,end in enumerate((a,c)):
                for n,end2 in enumerate((l,r)):
                    if abs(end-u)>.56 or abs(end2-v)>.56:continue
                    convex=(2*m-1)*ds
                    if convex!=(2*n-1)*sg:continue
                    assert abs(h-k)<.001,(g,h,k)
                    joins[i,m]=(u,ds)
                    joins[j,n]=(v,sg)
                    x,y=(v,u) if axis else (u,v)
                    setup('Eave')
                    group=g
                    if convex>0:
                        sx,sy=(sg,ds) if axis else (ds,sg)
                        hip(x,y,z,sx,sy,h)
                        b(x+.215*sx,y+.215*sy,z-.14,.43,.43,.153,'ivory')
                        joins[i,m]=(u,0)
                        joins[j,n]=(v,0)
                        continue
                    angle=degrees(atan2(ds,sg) if axis else atan2(sg,ds))
                    add('extrude2d('+fmt([(.12,h+.06),(.86,.058),(.91,.161),(.13,h+.202)])+',-.057,.057)|rot(90,0,0)','tile2',x,y,z,a=angle)
    print(len(joins)//2,'mitred roof corners')
    for i,(axis,a,c,v,z,sg,h,g) in enumerate(eaves):
        l,dl=joins.get((i,0),(a,0));r,dr=joins.get((i,1),(c,0))
        setup('Eave',1,*((v,l) if axis else (l,v)),90*axis)
        group=g
        side=sg*(-1 if axis else 1)
        w=r-l
        if not dl and not dr:
            straight_skirt(0,w,0,z,side,h)
            continue
        def section(t,depth):
            # Parallel horizontal sections taper to the exact shared diagonal.
            return [(dl*u,side*u) for u in (t,t-depth)]+[(w+dr*u,side*u) for u in (t-depth,t)] if side>0 else [(dl*u,side*u) for u in (t-depth,t)]+[(w+dr*u,side*u) for u in (t,t-depth)]
        def band(base,top,t1,t2,depth,mat):
            add('loft('+fmt([(base,section(t1,depth)),(top,section(t2,depth))])+')',mat,0,0,z)
        band(-.14,.048,.59,.59,.84,'ivory')
        band(.018,.12,.62,.62,.115,'tile2')
        band(.048,h+.13,.59,.16,.105,'tile')
        band(h+.055,h+.22,.218,.218,.2,'ridge')
        b(w/2,0,z+.04,w,.24,h+.04,'cream')
        start=max(dl*.61,0);end=w+min(dr*.61,0)
        count=max(1,ceil((end-start)/.32))
        shape=[(.159*side,h+.084),(.159*side,h+.164),(.594*side,.087),(.594*side,.022)]
        if side<0:shape.reverse()
        for j in range(count):
            profile(start+(j+.5)*(end-start)/count,0,z,shape,.048,'tile2',True)

def side_skirt(x,y1,y2,z,side,rise=.56):
    global ox,oy,co,si,ang
    old=ox,oy,co,si,ang
    ox,oy=xy(x,y1); co,si=-si,co;ang+=90
    skirt(0,y2-y1,0,z,-side,rise)
    ox,oy,co,si,ang=old

def stair(a,c,v,end,z,n,up,code,deck=False):
    # U-turn flights. Clear floor opening between v and v+4.35.
    w=c-a; mid=(a+c)/2
    # A wall closes the unused rear bay, so no projecting floor crosses a turn.
    if end-v>4.55:
        slab(a,c,v+4.46,end,z)
        b(mid,v+4.405,z,w,.11,H,'pale')
    flip=-1 if code=='6' else 1
    for x in [a+AW/2,c-AW/2]:
        if code=='4' and x>mid:
            fixed_opening(x,5,z,2*(5-v),AW,H-.22,.68,1.4,1.4,True)
            b(x,(end+10-v)/2,z,AW,end-(10-v),H-.22,'pale')
        else:b(x,(end+v)/2,z,AW,end-v,H-.22,'pale')
    windows(a+.15,c-.15,end-.09,z,H-.22,1,1,.76)
    if n==1:slab(a,c,v,v+4.35,z)
    flights(a,c,v,z,n,up,code)
def flights(a,c,v,z,n,up,code):
    mid=(a+c)/2;w=c-a;flip=-1 if code=='6' else 1
    if up:
        t=(w-2*AW-.12)/2
        for i in range(10):
            h=H/20
            b(mid-flip*(.06+t/2),v+.30*(i+.5),z+h*i,t,.30,h,'slab')
            b(mid+flip*(.06+t/2),v+.30*(9.5-i),z+H/2+h*i,t,.30,h,'slab')
        b(mid,v+3.675,z+H/2-.18,w-2*AW,1.35,.18,'slab')
        with rail():
            for s in [-1,1]:

                ramp(mid+flip*s*.046,v,z+.81+(H/2 if s==1 else 0)+(H/2 if s==1 else 0),.065,3,-s*H/2,.07,'metal')
                for j in range(5):
                    k=.6*j+.15
                    b(mid+flip*s*.046,v+k,z+(0 if s<0 else H)-s*k*H/6,.04,.04,.84,'metal')
        stairs.append([code,n,xy(mid,v)])
    else:
        with rail():
            b(mid-flip*.25*w,v,z,w*.50,.10,.88,'cream')
    mark('内梯' if code=='7' else '梯'+code,mid,v+2.4,n,'stair')
def steps(x,y,z,w,num=6):
    for i in range(num):
        b(x,y-(num-i-.5)*.365,0,w,.364,z*(i+1)/num,'slab')
        b(x,y-(num-i)*.365,z*(i+1)/num-.055,w+.02,.055,.055,'line')
def wings():
    for west in (True,False):
        name='West' if west else 'East'
        off=(-22,0,90) if west else (22,32,-90)
        def span(a,c):return (a,c) if west else (32-c,32-a)
        a,c=span(0,WBREAK[0]); u,t=span(WBREAK[0],32)
        for n in range(1,4):
            setup(name,n,*off);z=zf(n)
            if n==1:base(0,32,0,10.5)
            slab(0,32,0,C,z,'hall')
            slab(u,t,C,10.5,z)
            stair(a,c,C,10.5,z,n,west or n<3,'2' if west else '4')
            for j in range(3):
                l,r=span(WBREAK[j],WBREAK[j+1])
                classroom(l,r,0,10.5,z,n,('西' if west else '东')+str(j+1))
            services(u,t,0,z,12,[u+(t-u)*i/3 for i in (1,2)])
            for j in range(1,6):
                b(u+j*(t-u)/6,C*.5,z+3.12,.25,C,.26,'ivory')
            gallery(u,t,0,z,n,12)
            gallery(a,c,0,z,n,1)
            if not west:
                b(32-.1,C/2,z,.2,C,H-.2)
                # Close the slab edge and finish the gallery end beyond the tiled porch.
                b(32+.008,10.5/2,z-.22,.024,10.5,.22,'cream')
                b(32+.004,C/2,z,.012,C,H-.22,'cream')

                b(32+.045,5,z+2.1,.2,1.6,.09,'rim')
                b(32.075,5,z+.68,.07,.06,1.42,'steel')
                b(32.055,5,z+.60,.24,1.64,.09,'rim')
            if n==1:
                for j in range(3):
                    x=u+(j+.5)*(t-u)/3
                    b(x,-.41,0,5.4,.085,1.02,'gray')
                    b(x,-.41,1,5.5,.165,.082,'ivory')
                    for dx in [-2.5,2.5]:b(x+dx,-.41,0,.094,.14,1.12,'metal')
                    if j!=1:b(x,-.41,1.10,5.1,.085,.66,'steel')
                for pos in [u+.27*(t-u),u+.71*(t-u)]:
                    for j in range(6):b(pos,-(5.5-j)*.30,0,2.30,.30,Z*(j+1)/6,'slab')
        # At the west roof level the stairwell and a clear strip connect the two ends.
        setup(name,4,*off,roof=True);z=zf(4)
        if west:
            # One terrace, terminating directly against the office and Link.
            terrace=[(0,0),(32,0),(32,10.5),(0,10.5),(0,C+4.35),(c,C+4.35),(c,C),(0,C)]
            add('extrude2d('+fmt(terrace)+',-.22,0)','floor',0,0,z)
            # Enclose stair 2 against the office wall, opening onto the clear strip.
            end=C+4.65
            b(c-.08,(end+C)/2,z,.16,end-C,H-.22)
            b(c/2,end-.08,z,c,.16,H-.22)
            b(.9,C,z,1.8,.16,H-.22)
            b(c-.28,C,z,.56,.16,H-.22)
            b(c/2,C,z+2.35,c,.20,H-2.57)
            setup('West',5,*off,roof=True)
            slab(0,c+.08,C-.09,end+.06,z+H,'slab')
            skirt(0,c+.08,C,z+H)
            side_skirt(c,C-.1,end+.1,z+H,1)
            setup(name,4,*off,roof=True)
            mark('梯2',c/2,C+2.35,4,'stair')
            with rail():
                surround(0,32,0,10.5,z,.76,skip='lr')
                for y in (0,10.5):b(16,y,z+1.10,32,.055,.07,'metal')
                # No rail across either end of the terrace.
                for y in (0,10.5):
                    for j in range(16):b(1+2*j,y,z+.82,.05,.05,.28,'metal')
                mark('西翼四楼天台',19,5.2,4,'roof')
                skirt(0,32,0,z-.46)
                skirt(0,32,10.5,z-.46,1)
        else:
            # Local +X points south. Cover stair 3 with a single uninterrupted slab.
            rear=32-EAST_BACK
            slab(rear,32,0,10.5,z,'roofgray')
            with rail():
                # No cross-parapet at the old junction. The main end wall closes
                # the first 11.5 m of the inner edge, so tile only the exposed run.
                surround(rear,32,0,10.5,z,.37,skip='f')
                b(16,0,z,32,.18,.37,'cream')
                b(16,0,z+.37,32.055,.24,.069,'rim')
                skirt(0,32.24,0,z)
                skirt(rear-.24,32.24,10.5,z,1)
                side_skirt(32,-.24,10.74,z,1)
                side_skirt(rear,0,10.74,z,-1)
def main_deck(z):
    # Only the interior rear flight opens into F5.
    l,r=-MC/2,MC/2
    outline=[(E,32),(l,32),(l,29.45),(r,29.45),(r,32),(EAST_END,32),(EAST_END,EAST_BACK),(E,43.5)]
    holes=[[(IA+AW,IV),(IA+AW,IV+4.35),(IB-AW,IV+4.35),(IB-AW,IV)]]
    add('extrude2d('+fmt(outline)+',-.22,0,holes='+fmt(holes)+')','floor',0,0,z)

def playground_passage(z):
    x=(J-22)/2
    width=-22-J-.36
    for i in (-1,1):
        b(x+i*(width+.18)/2,38.99,z,.18,9.02,H-.22,'ceramic')
        b(x+i*(width-.025)/2,38.99,z,.025,9.02,.15,'ash')
        b(x+i*(width-.03)/2,38.99,z+1.1,.03,9.02,.058,'sill')
        for y in (34.65,43.32):b(x+i*(width-.16)/2,y,z,.32,.36,H-.22,'pillar')
    for y in (34.65,43.32):
        b(x,y,z+3.03,width,.36,.35,'pale')
    for y in (36.6,39,41.4):
        b(x,y,z+3.30,1.26,.21,.08,'alloy')
        b(x,y,z+3.271,1.21,.174,.029,'diffuser')
    b(x,34.475,z+2.76,2.11,.06,.54,'door')
    mark('操场通道',x,39,1,'passage')
    # Turn the stair helper around so its top riser meets the rear corridor.
    setup('Main',1,x,43.5,180)
    steps(0,0,z,width)
    setup('Main',1)

def main():
    left,right=-MC/2,MC/2
    for n in range(1,6):
        setup('Main',n);z=zf(n)
        if n==1:
            base(J,32.5,32,43.5);base(left,right,29.45,32)
        if n==5:
            main_deck(z)
        else:
            slab(J,left,32,32+C,z,'hall')
            slab(right,EAST_END if n==4 else 32.5,32,32+C,z,'hall')
            slab(left,right,29.45,32+C,z,'hall')
            slab(-MID,MID,32+C,43.5,z)
        classroom(-MID,MID,32,43.5,z,n,'主中')
        services(-MID,MID,32,z,5)
        if n in (4,5):
            # One enclosed return stair, reached entirely from the classroom.
            for x in (IA+AW/2,IB-AW/2):
                b(x,(IV+43.32)/2,z,AW,43.32-IV,H-.22 if n==5 else H,'pale')
            b((IA+IB)/2,IV+4.41,z,IB-IA,.12,H-.22 if n==5 else H,'pale')
            flights(IA,IB,IV,z,n,n==4,'7')
        for s in (-1,1):
            a,c=(-22,left) if s<0 else (right,22)
            if n<5:
                l,r=(left-SW,left) if s<0 else (right,right+SW)
                stair(l,r,32+C,43.5,z,n,n<4,'5' if s<0 else '6')
                a,c=(-22,l) if s<0 else (r,22)
                slab(a,c,32+C,43.5,z)
                classroom(a,c,32,43.5,z,n,'主西' if s==-1 else '主东')
                services(a,c,32,z,6,[(a+c)/2])
                gallery(-22 if s<0 else right,left if s<0 else 22,32,z,n,5,platform=(n==2))
            else:
                # Guard the courtyard edge, keeping the junctions unobstructed.
                with rail():
                    b((a+c)/2,43.5,z,c-a,.20,.97)
                    b((a+c)/2,43.5,z+.96,c-a,.27,.09,'rim')
                    b((s*22+s*MC/2)/2,32,z,22-MC/2,.2,.99,'cream')
                    b((s*22+s*MC/2)/2,32,z+.97,22-MC/2,.31,.13,'rim')
                    skirt(min(s*22,s*MC/2),max(s*22,s*MC/2),32,z+.32)
                    skirt(a,c,43.5,z+.32,1)
                mark('主楼西天台' if s<0 else '主楼东天台',(a+c)/2,38,5,'roof')
        if n==1:
            for x in [-10,-6,-2,2,6,10]:
                b(x,26.64,z,.44,.46,H,'cream')
                b(x,26.64,z,.54,.54,.37,'sand')
            for x in [-6,-2,2,6]:b(x,29.45,z,.45,.45,H)
            b(0,27.9,0,21.4,3.12,Z,'slab')
            steps(0,26.34,Z,21.45)
            setup('Main',2)
            b(0,29.25,z+H-.36,21.65,6.15,.35,'pale')
            b(0,26.16,z+H-.25,21.74,.24,.2,'rim')
            with rail():
                b(0,26.15,z+H-.05,21.54,.27,1.08,'cream')
                b(0,25.97,z+H+.035,21.32,.14,.88,'screen')
                b(0,25.895,z+H+.12,21.15,.02,.065,'ruby')
                for x in [-PLATFORM_SIDE,PLATFORM_SIDE]:
                    b(x,29.12,z+H,.2,5.89,1.02)
                    b(x,29.12,z+H+1.03,.12,5.91,.07,'metal')
            setup('Main',1)
        elif n<5:
            arch(left,right,29.45,z,platform=(n==2))
            for x in [left,right]:b(x,30.72,z,.37,2.56,H)
        else:
            # The former upper window row now encloses the front of the fifth floor.
            windows(left,right,29.45,z,H-.22,-1,3,.77)
            for i in range(4):b(left+i*MC/3,29.43,z,.45,.58,H-.22)
            for x in (left,right):
                fixed_opening(x,30.72,z,2.56,.33,H-.22,1.02,1.25,1.62,True)
                # Separate side door from the enclosed landing to each terrace.
                for y in (32.24,34.00):b(x,y,z,.24,.50,H-.22,'cream')
                b(x,33.12,z+2.40,.24,1.30,H-2.62,'cream')
                for y in (32.50,33.74):b(x,y,z,.28,.065,2.4,'door')
                b(x,33.12,z+2.34,.28,1.30,.07,'door')
            # No raised kerbs between the classroom and the terraces.
        # West junction: the former stair 1 now belongs to the Link.
        # Restrooms remain above the open passage.
        if n<5:
            slab(J,-22,32+C,43.5,z,'hall' if n==1 else 'floor')
            if n==1:
                playground_passage(z)
            else:
                width=(-22-J)/2
                for k in range(2):
                    ax=J+k*width
                    b(ax+.09,(32+C+43.5)/2,z,.18,43.5-32-C,H-.22)
                    x=ax+width/2
                    portal(x,32+C,z)
                    w=(width-1.16)/2
                    for sign in [-1,1]:b(x+sign*(.58+w/2),32+C,z,w,.19,H-.22)
                    b(x,32+C-.13,z+2.46,.9,.08,.35,'wc1' if k==0 else 'wc2')
                    fixed_opening(x,43.4,z,width,.2,H-.22,1.92,.84,1.83)
                    rect(ax+.15,32+C+.1,ax+width-.15,43.3,z,.014,'bath')
                    mark(['男厕','女厕'][k],x,38,n,'wc')
                b(-22.08,(32+C+43.5)/2,z,.16,43.5-32-C,H-.22)
            if n==4:
                windows(J,-24.55,32.08,z,H-.22,-1,1)
                b(-23.28,32.08,z+H-.52,2.55,.19,.32)
                # East classroom has its own end wall. Close only the corridor.
                b(EAST_END-.09,32+C/2,z,.18,C,H-.22,'ceramic')
            else:
                # Stair 3 ends on the third-floor landing under the East roof.
                stair(EAST_END,26.5,32+C,EAST_BACK,z,n,n<3,'3')
                slab(26.5,32.5,32+C,EAST_BACK,z)
                for yy,ll in [(33.875,3.75),(37.5,3.5),(41.375,4.25)]:
                    fixed_opening(32.4,yy,z,ll,.2,H-.22,.94,1.72,2.10,True)
                windows(26.5,32.5,43.4,z,H-.22,1,2)

        else:
            with rail():
                a,c=E,-22
                for y,sg in [(32,-1),(43.5,1)]:
                    b((a+c)/2,y,z,c-a,.20,.97)
                    b((a+c)/2,y,z+.96,c-a,.27,.09,'rim')
                    skirt(a,c,y,z+.32,sg)
                b(EAST_END,(32+EAST_BACK)/2,z,.2,EAST_BACK-32,1)
                b(EAST_END,(32+EAST_BACK)/2,z+.97,.27,EAST_BACK-32,.09,'rim')
                side_skirt(EAST_END,31.75,EAST_BACK+.15,z+.32,1)
    # Roof cap only, excluded from the five-floor cutaway.
    setup('Main',6,roof=True);z=zf(5)
    b(0,36.47,z+H-.22,MC+.68,14.67,.22,'slab')
    for y,s in [(29.45,-1),(43.5,1)]:skirt(left-.55,right+.55,y,z+H,s,.76)
    for x,s in [(left,-1),(right,1)]:side_skirt(x,28.95,44,z+H,s,.76)
    skirt(left,right,43.5,z,1,.7)
def link_stair(n):
    # Align the tower face with the existing F4 window, not the adjacent gallery.
    z=zf(n)
    if n==1:base(WX,J,32,43.5)
    slab(WX,J,32,32+C,z,'hall')
    stair(WX,J,32+C,43.5,z,n,True,'1')
    if n>=4:
        windows(WX,J,32.08,z,H-.22,-1,1,.76)
    if n>4:
        # Recessed end bay above the second F4 window. Closed to the main roof.
        slab(J,E,32,43.5,z)
        windows(J,E,32.08,z,H-.22,-1,1,.67)
        windows(J,E,43.41,z,H-.22,1,1,.53)
        setup('Link',n,E-.09,32,90)
        windows(0,11.5,0,z,H-.22,-1,2,.42)
        setup('Link',n)
        for x in [WX+.10,E-.10]:
            b(x,31.97,z,.2,.16,H-.22,'pale')
    if n<4:
        b(WX0,32.08,z+H-.41,J-WX,.25,.18)
    if n==LAB_N:
        # Stairhead at the roof. The door opens west to the roof of Link.
        setup('Link',LAB_N+1)
        z=zf(LAB_N+1)
        slab(WX,J,32,32+C,z,'hall')
        slab(WX,J,32+C+4.35,43.5,z,'slab')
        slab(J,E,32,43.5,z,'roofgray')
        with rail():
            for y,sg in [(32,-1),(43.5,1)]:
                b((J+E)/2,y,z,E-J,.18,.48)
                skirt(WX,E+.18,y,z,sg)
            b(E,37.75,z,.18,11.5,.48)
            side_skirt(E,31.82,43.65,z,1)
        v=32+C
        for x in (WX+.075,J-.075):b(x,v+2.175,z,.15,4.35,2.86)
        b(J-.075,32+C/2,z,.15,C,2.86)
        b(WX0,v+4.35,z,J-WX,.16,2.86)
        fixed_opening(WX0,32.08,z,J-WX,.18,2.86,.85,1.18,2.45)
        for y in (32.26,34.20):b(WX+.075,y,z,.15,.53,2.86)
        b(WX+.075,33.23,z+2.32,.15,1.5,.54)
        with rail():
            b(WX0-(J-WX)*.25,v,z,(J-WX)*.5,.1,.88)
        mark('梯1',WX0,v+2.4,LAB_N+1,'stair')
        mark('连接段屋面',-43,38.8,LAB_N+1,'roof')
        with rail():
            surround(WX,J,v+4.35,43.5,z,.48,skip='lrf')
        setup('Link',LAB_N+2,roof=True)
        b(WX0,(32+v+4.35)/2,z+2.86,J-WX+.26,v+4.35-32+.3,.18,'slab')
        skirt(WX-.19,J+.19,32,z+3.02)
        skirt(WX-.19,J+.19,v+4.35,z+3.02,1)
        for x,sg in [(WX,-1),(J,1)]:side_skirt(x,31.8,v+4.55,z+3.02,sg)

def supporting():
    # Western laboratory bar and the return to the Main block.
    # No speculative interior partitions in these two blocks.
    for n in range(1,LAB_N+1):
        z=zf(n)
        setup('Lab',n,-50,3,90)
        if n==1:base(0,29,0,13.5)
        slab(0,29,0,C,z,'hall');slab(0,29,C,13.5,z)
        services(0,29,0,z,12)
        gallery(0,29-RETURN,0,z,n,9,True)
        windows(0,29,13.4,z,H-.22,1,7,.70,curtain=True)
        for j in range(3):
            l=j*29/3
            portal(l+1,C,z)
            b(l+.21,C,z,.42,.16,H-.22,'ceramic')
            windows(l+1.58,l+29/3,C,z,H-.22,-1,3,.79,'ceramic',True)
        # Office return meets the clear side gallery at the laboratory end.
        d=LAB_EDGE-OW
        for start,end in [(d,8.3),(8.3,13.5)]:
            fixed_opening(.09,(start+end)/2,z,end-start,.18,H-.22,.87,1.75,2.7,True)
        b(.10,d/2,z+2.73,.20,d,H-2.95)
        b(.09,(C+d)/2,z,.18,d-C,2.73)

        b(28.9,(13.5+C)/2,z,.20,13.5-C,H-.22)
        setup('Link',n)
        if n==1:base(-63.5,-32.5,32,43.5)
        slab(-63.5,-32.5,32,32+C,z,'hall');slab(-63.5,-32.5,32+C,43.5,z)
        # Step the gallery around the western stair before it meets the terrace.
        if n==1:base(-50,ELBOW,32-RETURN,32)
        slab(-50,ELBOW,32-RETURN,32,z,'hall')
        services(-63.5,-32.5,32,z,13)
        gallery(-50,ELBOW,32-RETURN,z,n,4,True)
        setup('Link',n,ELBOW,32-RETURN,90)
        gallery(0,RETURN,0,z,n,1,True)
        setup('Link',n)
        gallery(ELBOW,WX,32,z,n,1,True)
        b(-63.4,37.75,z,.2,11.5,H-.22)
        windows(-63.5,-32.5,43.4,z,H-.22,1,8,.73,curtain=True)
        # The end wall of Lab already terminates at its gallery.
        b(LAB_EDGE-C/2,32.1,z+2.75,C,.18,H-.22-2.75)
        for x in [-59.6,-54.6,-49.2,-41.6]:
            portal(x,32+C,z)
        for a,c in [(-63.5,-60.18),(-59.02,-55.18),(-54.02,-49.78),(-48.62,-42.18),(-41.02,-32.5)]:
            windows(a,c,32+C,z,H-.22,-1,max(1,round((c-a)/3)),.76,'ceramic',True)
        link_stair(n)
        setup('Link',n)
        mark('实验楼',-56.7,15,n,'block');mark('连接段',-43,38.8,n,'block')
    for name,x,y,a,w,d,skip in [('Lab',-50,3,90,29,13.5,'r'),('Link',-63.5,32,0,31,11.5,'r')]:
        setup(name,LAB_N+1,x,y,a,True);z=zf(LAB_N+1)
        slab(0,w,0,d,z,'roofgray')
        if name=='Lab':
            # Open roof at both joints with Link and Office.
            with rail():
                for u,v,t in [(0,0,w-RETURN),(d,0,w)]:
                    b((v+t)/2,u,z,t-v,.18,.48)
                    b((v+t)/2,u,z+.48,t-v,.24,.069,'rim')
                    skirt(v,t,u,z,1 if u else -1)
                q=LAB_EDGE-OW
                b(0,(q+d)/2,z,.18,d-q,.48)
                side_skirt(0,q,d,z,-1)
        else:
            setup('Link',LAB_N+1,roof=True)
            slab(-50,ELBOW,32-RETURN,32,z,'roofgray')
            with rail():
                for a,c,y,sg in [(-63.5,WX,43.5,1),(-50,ELBOW,32-RETURN,-1),(ELBOW,WX,32,-1)]:
                    b((a+c)/2,y,z,c-a,.18,.48)
                    b((a+c)/2,y,z+.48,c-a,.24,.069,'rim')
                    skirt(a-.12,c+.12,y,z,sg)
                for xx,y,u,sg in [(-63.5,32,43.5,-1),(ELBOW,32-RETURN,32,1)]:
                    b(xx,(y+u)/2,z,.18,u-y,.48)
                    side_skirt(xx,y-.12,u+.12,z,sg)
            setup('Link',LAB_N+1,-63.5,32,roof=True)
        # Roof huts sit behind the corresponding galleries.
        for xx in ([3.4] if name=='Lab' else [10.8]):
            yy=d/2
            fixed_opening(xx,yy-1.76,z,4.4,.18,2.42,.85,1.12,2.52)
            b(xx,yy+1.76,z,4.4,.18,2.42,'cream')
            for sign in (-1,1):b(xx+sign*2.11,yy,z,.18,3.34,2.42,'cream')
            b(xx,yy,z+2.42,4.8,4.1,.19,'slab')
            for xx1 in [xx-2.2,xx+2.2]:side_skirt(xx1,yy-2.2,yy+2.2,z+2.6,1 if xx1>xx else -1)
            skirt(xx-2.5,xx+2.5,yy-1.85,z+2.6)
            skirt(xx-2.5,xx+2.5,yy+1.85,z+2.6,1)
    office()

# Office footprint read from the front oblique view. X grows towards the academy.
# Each pair (west edge, southern edge) describes one offset in plan.
OE=-20.5
BAY=WBREAK[1]-WBREAK[0]
PAIRS=3
OF_LEFT=round(OE-PAIRS*BAY,4)
OF_REAR=-11.4
OF_FRONT=round(OF_REAR+10.5-C,4)
# Maintain two offsets at the lab end and align the straight elevation to 3 full bays.
BANDS=[(OF_LEFT,OF_REAR),((OF_LEFT-53.75)/2,-7.65),(-53.75,-4.0)]
OW=BANDS[-1][0]
LAB_EDGE=-50.
LAB_START=3.
def office_plan(n,z):
    # Local positive Y points from the courtyard gallery to the street.
    setup('Office',n)
    rect(LAB_EDGE+.01,OF_FRONT,OE-.18,-.10,z,.015,'hall')
    rect(OW+.18,-3.82,LAB_EDGE+.01,LAB_START,z,.015,'hall')
    rect(BANDS[1][0]+.18,-7.47,LAB_EDGE+.01,-3.82,z,.014,'hall')
    rect(LAB_EDGE+.01,-7.47,OF_LEFT,OF_FRONT,z,.014,'hall')
    mark('内侧走廊',-36.7,OF_FRONT/2,n,'hall')
    # Open return between the laboratory and office galleries, no second row.
    for k in range(PAIRS):
        a=OF_LEFT+k*BAY
        c=a+BAY
        mid=(a+c)/2
        setup('Office',n,mid,OF_FRONT,180)
        paired_front(-BAY/2,BAY/2,0,z)
        services(-BAY/2,BAY/2,-C,z,4,[-BAY/2])
        setup('Office',n)
        for j,door in enumerate((a+1.01,c-1.01)):
            left=a+j*BAY/2
            right=left+BAY/2
            rect(left+.14,OF_REAR+.18,right-.14,OF_FRONT-.10,z,.014,'inside')
            idx=2*k+j+1
            mark('办'+str(idx),(left+right)/2,(OF_FRONT+OF_REAR)/2,n,'office')
            offices.append(dict(floor=n,number=idx,limits=[left,OF_REAR,right,OF_FRONT],door=[door,OF_FRONT]))
        # Clear doorways flank one continuous central partition.
        b(mid,(OF_FRONT+OF_REAR)/2,z,.15,OF_FRONT-OF_REAR-.16,H-.22,'pale')
        if k>0:b(a,(OF_FRONT+OF_REAR)/2,z,.20,OF_FRONT-OF_REAR-.16,H-.22,'pale')
    # Complete the wall above the western setback, but keep its landing open.
    b(OF_LEFT+.09,(-7.65+OF_FRONT)/2,z,.18,OF_FRONT+7.65,H-.22,'pale')
    # The return and courtyard-facing side share the laboratory's column-free rail.
    setup('Office',n,LAB_EDGE,0,90)
    gallery(0,LAB_START,0,z,n,1,True)
    setup('Office',n,0,0,180)
    gallery(-WX if n<=4 else -OE,-LAB_EDGE,0,z,n,5 if n<=4 else 8,True)
    setup('Office',n)
    if n<=4:
        b((WX-24.48)/2,-.09,z,-24.48-WX,.18,H-.22)
        for x in [-24.46,-22.04]:b(x,-.08,z,.08,.22,2.65,'door')
        setup('OfficeLintel',n)
        b(-23.25,-.09,z+2.65,2.5,.22,H-2.87,'cream')
        setup('Office',n,0,0,180)
        gallery(-OE,22,0,z,n,1,True)
        setup('Office',n)

def office():
    # Single outline includes the short return meeting the laboratory gallery.
    outline=[(BANDS[0][0],BANDS[0][1]),(OE,BANDS[0][1]),(OE,0),
             (LAB_EDGE,0),(LAB_EDGE,LAB_START),(OW,LAB_START),(OW,BANDS[2][1]),
             (BANDS[1][0],BANDS[2][1]),(BANDS[1][0],BANDS[1][1]),(BANDS[0][0],BANDS[1][1])]
    def plate(z,t,m):
        add('extrude2d('+fmt(outline)+','+fmt(-t)+',0)',m,0,0,z)
    def edge(a,c,y,z,sg=1):
        b((a+c)/2,y,z,c-a,.18,.48)
        b((a+c)/2,y,z+.48,c-a,.24,.069,'rim')
        skirt(a-.12,c+.12,y,z,sg)
    def flank(x,a,c,z,sg=1):
        b(x,(a+c)/2,z,.18,c-a,.48)
        b(x,(a+c)/2,z+.48,.24,c-a,.069,'rim')
        side_skirt(x,a-.12,c+.12,z,sg)
    for n in range(1,OFF_N+1):
        z=zf(n)
        setup('Office',n)
        if n==1:plate(z-.22,z-.22,'gray')
        plate(z,.22,'floor')
        for j,(x,y) in enumerate(BANDS):
            xx=BANDS[j-1][0] if j else OE
            y2=BANDS[j+1][1] if j<2 else LAB_START
            if j==0:
                windows(x,xx,y+.09,z,H-.22,-1,PAIRS*2,.74,curtain=True)
                b((x+xx)/2,y-.03,z+H-.52,xx-x,.20,.20,'pink')
                b((x+xx)/2,y-.045,z+H-.245,xx-x,.23,.09,'rim')
            else:
                b((x+xx)/2,y+.09,z,xx-x,.18,H-.22)
                b((x+xx)/2,y-.01,z+H-.28,xx-x,.13,.14,'rim')
            # West returns, with one small opening recessed in each return.
            setup('Office',n,x+.09,y,90)
            windows(0,y2-y,0,z,H-.22,1,1 if j<2 else 2,.43)
            b((y2-y)/2,.08,z+H-.28,y2-y,.22,.14,'rim')
            setup('Office',n)
        office_plan(n,z)
        setup('Office',n,OE-.09,-11.4,90)
        for mid,width in [(2.775,5.55),(8.475,5.85)]:
            fixed_opening(mid,0,z,width,.18,H-.22,.92,1.55,2.35)
        setup('Office',n)
        mark('高三办公楼',-34,-6,n,'block')
    z=zf(OFF_N+1)
    setup('Office',OFF_N+1,roof=True)
    plate(z,.22,'roofgray')
    with rail():
        for j,(x,y) in enumerate(BANDS):
            xx=BANDS[j-1][0] if j else OE
            y2=BANDS[j+1][1] if j<2 else LAB_START
            edge(x,xx,y,z,-1)
            flank(x,y,y2,z,-1)
        edge(LAB_EDGE,OE,0,z)
        flank(OE,-11.4,0,z)
        flank(LAB_EDGE,0,LAB_START,z)
    # Rectangular joints visible on the office roof, kept short of the passage.
    for j,(x,y) in enumerate(BANDS):
        y2=BANDS[j+1][1] if j<2 else 0
        for k in range(1,12):
            xx=OE-2.92*k
            if xx>x+.22:b(xx,(y+y2)/2,z,.048,y2-y,.013,'rooftone')
        for k in range(2):
            b((x+OE)/2,y+(k+.03)*(y2-y)/2,z,OE-x-.24,.054,.014,'rooftone')
    b(-51.88,-.44,z,.89,1.65,.52,'pale')
    b(-51.88,-.44,z+.52,.95,1.71,.12,'rim')
    for y in [-.84,-.04]:
        cyl(-51.88,y,z+.64,.30,.045,'steel')
    mark('办公楼屋面',-34,-6,OFF_N+1,'roof')

def glyphs(word,x,y,z,size):
    # Built-in Windows calligraphy font sampled to a simple raised facade sign
    f=ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',54)
    for idx,ch in enumerate(word):
        mask=f.getmask(ch,mode='L'); w,h=mask.size
        for j in range(h):
            start=None
            for i in range(w+1):
                on=i<w and mask[i+j*w]>102
                if on and start is None:start=i
                if not on and start is not None:
                    s=size/54
                    b(x+(idx-(len(word)-1)/2)*size*1.15+((i+start-w)/2)*s,y,z+(h/2-j)*s,(i-start)*s,.032,s*1.01,'black')
                    start=None
# Academy side rooms and the two low roofs visible at the base of the wings.
SIDE_END=16.10
HALL_Z=.63
PORT_IN=18.32
PORT_END=3.64
PASS_FRONT=-3.55
def hip(x,y,z,sx,sy,rise):
    # Small hipped corners close the two adjacent tiled slopes.
    def section(t):
        pts=[(-.04,-.04),(t,-.04),(t,t),(-.04,t)]
        p=[(a*sx,c*sy) for a,c in pts]
        return p if sx*sy>0 else p[::-1]
    add('loft('+fmt([(.016,section(.61)),(.103,section(.61)),(rise+.138,section(.132))])+')','tile',x,y,z)
    angle=degrees(atan2(sy,sx))
    add('extrude2d('+fmt([(.13,rise+.08),(.86,.07),(.9,.19),(.13,rise+.225)])+',-.064,.064)|rot(90,0,0)','tile2',x,y,z,a=angle)

def academy_link(s):
    name='AcademyWest' if s<0 else 'AcademyEast'
    setup(name,1)
    z=HALL_Z
    outside=abs(OE) if s<0 else 22.
    def strip(a,c,y1,y2,z0,z1,m):
        b(s*(a+c)/2,(y1+y2)/2,z0,c-a,y2-y1,z1-z0,m)
    def pier(x,y,h0,h1,w):
        b(s*x,y,h0,w,w,h1-h0,'pale')
        for dz,dh,dw,m in [(0,.16,.115,'gray'),(.16,.26,.062,'stone'),(.42,.055,.08,'rim'),
                          (h1-h0-.21,.11,.075,'rim'),(h1-h0-.10,.10,.155,'ivory')]:
            b(s*x,y,h0+dz,w+dw,w+dw,dh,m)
    # At the southern entrance the arcade meets the side room floor.
    # Two short risers join it to the higher teaching gallery.
    strip(SIDE_END,outside,PASS_FRONT,-.98,0,z,'slab')
    strip(SIDE_END,PORT_IN,-.98,-.54,0,z,'slab')
    strip(PORT_IN,outside,-.98,-.65,0,(Z+z)/2,'slab')
    strip(PORT_IN,outside,-.65,0,0,Z,'slab')
    strip(PORT_IN,22,0,PORT_END,0,Z,'slab')
    for a,stop,dir_y,elev,count in [(SIDE_END+.38,PASS_FRONT,-1,z,4),(PORT_IN+.23,PORT_END,1,Z,6)]:
        end=outside-.38 if dir_y<0 else 21.77
        for i in range(count):
            y=stop+dir_y*(i+.5)*.32
            h=elev*(count-i)/count
            b(s*(a+end)/2,y,0,end-a,.32,h,'slab')
            b(s*(a+end)/2,y+dir_y*.143,h-.044,end-a,.040,.046,'line')
    for x in [SIDE_END+.28,outside-.27]:
        pier(x,PASS_FRONT+.25,z,3.46,.27)
    pier(PORT_IN+.20,.23,Z,4.04,.32)
    pier(PORT_IN+.20,PORT_END-.19,Z,4.04,.32)
    pier(21.84,PORT_END-.19,Z,4.04,.31)
    strip(SIDE_END,outside,PASS_FRONT+.10,PASS_FRONT+.39,3.25,3.5,'cream')
    strip(SIDE_END,PORT_IN+.36,-.49,-.22,3.25,3.50,'cream')
    strip(SIDE_END,PORT_IN,-.62,-.50,z,1.24,'brick')
    strip(SIDE_END,PORT_IN,-.65,-.47,1.24,1.32,'stone')
    for y in [.22,PORT_END-.19]:
        strip(PORT_IN,22,y-.15,y+.15,3.79,4.08,'cream')
        strip(PORT_IN,22,y-.16,y+.16,3.77,3.82,'rim')
    strip(PORT_IN+.06,PORT_IN+.34,0,PORT_END,3.79,4.06,'cream')
    # Paving joints at each landing and shallow stone sills.
    for y in (1.23,2.4):
        strip(PORT_IN,21.98,y,y+.018,Z,Z+.003,'joint')
    mark('书院西廊' if s<0 else '书院东廊',s*(PORT_IN+22)/2,1.35,1,'block')

    setup(name,2,roof=True)
    # The low leg ends against the office in the west and turns freely in the east.
    a,c=sorted((s*SIDE_END,s*outside))
    b((a+c)/2,(PASS_FRONT+.05)/2,3.44,c-a,.05-PASS_FRONT,.16,'slab')
    skirt(a,c,PASS_FRONT+.05,3.55,-1,.36)
    skirt(a,c,-.06,3.55,1,.30)
    if s>0:
        side_skirt(outside-.05,PASS_FRONT,.01,3.55,s)
        hip(outside-.05,PASS_FRONT+.05,3.55,s,-1,.36)
        hip(outside-.05,-.06,3.55,s,1,.30)
    for x in [SIDE_END+.17,outside-.15]:
        strip(x-.06,x+.06,PASS_FRONT+.16,-.17,3.59,3.72,'rim')
    # Higher open pavilion with a dark flat inset framed by orange tile skirts.
    a,c=sorted((s*PORT_IN,s*22))
    b((a+c)/2,PORT_END/2,4.01,c-a,PORT_END,.19,'ash')
    b((a+c)/2,PORT_END/2,4.20,c-a-.26,PORT_END-.20,.028,'shadow')
    for y,sg in ((.12,-1),(PORT_END-.07,1)):
        skirt(a,c,y,4.15,sg,.44)
        b((a+c)/2,y-sg*.15,4.21,c-a,.12,.31,'brick')
    side_skirt(s*(PORT_IN+.09),.02,PORT_END-.01,4.10,s*-1)
    for x in (PORT_IN+.26,21.89):
        b(s*x,PORT_END/2,4.21,.13,PORT_END-.12,.32,'brick')
    # Narrow ridge caps at the open corners.
    for y,sg in ((.12,-1),(PORT_END-.07,1)):
        hip(s*(PORT_IN+.09),y,4.15,-s,sg,.44)

SIDE_START=8.14
ANNEX_FRONT=-8.55
def inner_link(s):
    # Short recessed infill on both sides of the taller academy gate.
    setup('Academy',1)
    v=HALL_Z
    start=6.50
    gap=SIDE_START-start
    mid=s*(start+gap/2)
    b(mid,-4.65,0,gap,8.25,v,'stone')
    for y in [-8.39,-1.02]:
        for x in (start+.115,SIDE_START-.115):
            b(s*x,y,v,.23,.28,2.76,'brick')
            b(s*x,y,v,.28,.34,.28,'stone')
        for q in [-1,1]:b(mid+q*(gap/2-.25),y,v,.085,.28,2.36,'wood')
        b(mid,y,v+2.33,gap,.29,.42,'brick')
        b(mid,y-.014,v+2.30,gap-.39,.32,.10,'wood')
    for j in range(4):
        b(mid,-8.775-(j+.5)*.30,0,gap-.05,.30,v*(4-j)/4,'slab')
        b(mid,-.525+(j+.5)*.30,0,gap-.05,.30,v*(4-j)/4,'slab')
    setup('Academy',2,roof=True)
    b(mid,-4.7,3.32,gap,7.65,.18,'shadow')
    for y,sg in [(-8.48,-1),(-.92,1)]:skirt(mid-gap/2,mid+gap/2,y,3.42,sg,.42)
    for x in [start+.08,SIDE_START-.08]:b(s*x,-4.7,3.49,.15,7.44,.16,'brick')

def academy():
    setup('Academy',1)
    z=HALL_Z
    b(0,-5.65,0,13,10.25,z,'stone')
    steps(0,-10.775,z,4.92,4)
    # Segmented wide front steps, aligned with the three entrance bays.
    for s in [-1,1]:
        steps(s*4.46,-10.775,z,3.98,4)
        for q in (2.44,6.42):
            for j in range(4):
                b(s*q,-10.775-(j+.5)*.365,0,.105,.365,z*(4-j)/4+.022,'stone')
    for j in range(4):b(0,-.52+(j+.5)*.34,0,4.4,.34,z*(4-j)/4,'slab')
    for s in (-1,1):
        inner_link(s)
        setup('Academy',1)
        x=s*(SIDE_START+SIDE_END)/2
        w=SIDE_END-SIDE_START
        yf=ANNEX_FRONT
        yr=-1.15
        cy=(yf+yr)/2
        depth=yr-yf
        b(x,(yf-.90)/2,0,w,-yf-.15,z,'stone')
        for y,sg in [(yf,-1),(yr,1)]:
            b(x,y,z,w,.39,3.6,'academywall')
            b(x,y,z,w,.46,.61,'stone')
            b(x,y,z+3.22,w,.58,.28,'wood')
            for k in [-1,0,1]:
                xx=x+k*w*.294
                b(xx,y,z+2.21,1.62,.49,.68,'wood')
                for i in range(6):b(xx+(i-2.5)*.23,y,z+2.29,.148,.52,.50,'shade')
                b(xx,y+sg*.20,z+2.15,1.76,.22,.08,'lightstone')
                if k!=0:
                    b(xx,y+sg*.20,z+.78,1.32,.12,.90,'wood')
                    for i in range(4):b(xx+(i-1.5)*.275,y+sg*.26,z+.855,.20,.065,.74,'shade')
        # Pass through the side rooms and then under the lower porticos.
        for xwall in (s*(SIDE_START+.15),s*(SIDE_END-.15)):
            for y1,y2 in [(yf-.20,-3.04),(-1.79,-.95)]:
                b(xwall,(y1+y2)/2,z,.30,y2-y1,3.55,'academywall')
            b(xwall,-2.415,z+2.39,.30,1.25,1.16,'academywall')
            for y in [-3.04,-1.79]:b(xwall,y,z,.35,.085,2.39,'wood')
            b(xwall,-2.415,z+2.34,.35,1.36,.12,'wood')
        for dw,l,h,m in [(.025,4.36,1.89,'stone'),(.066,4.16,1.72,'metal'),(.094,4.01,1.56,'bath')]:
            b(s*(SIDE_END+dw),-6.01,z+1.39-h/2,.05,l,h,m)
        for xx in [s*(SIDE_START+.12),s*(SIDE_END-.12)]:
            for y in [yf-.14,-1]:
                b(xx,y,z,.36,.42,3.70,'stone')
        setup('Academy',2,roof=True)
        b(x,cy,z+3.51,w+.05,depth+.78,.19,'slab')
        edges=[(yf-.12,-1),(yr+.12,1)]
        for y,sg in edges:
            skirt(x-w/2-.05,x+w/2+.05,y,z+3.55,sg,.68)
            b(x,y-sg*.19,z+3.70,w,.15,.49,'brick')
        for x0,ds in [(SIDE_END,s),(SIDE_START,-s)]:
            side_skirt(s*x0,yf-.12,yr+.12,z+3.55,ds)
            for y,sg in edges:hip(s*x0,y,z+3.55,ds,sg,.68)
            b(s*x0-ds*.22,cy,z+3.70,.17,depth-.09,.51,'brick')
        for j in range(1,7):
            b(x,yf+depth*j/7,z+3.70,w-.62,.018,.012,'joint')
        academy_link(s)
        setup('Academy',1)
    for y in [-8.37,-2.2]:
        for s in (-1,1):
            b(s*4.02,y,z,4.8,.35,4.53,'brick')
            b(s*4.02,y,z,4.8,.44,.67,'stone')
            b(s*1.72,y,z,.30,.54,3.43,'red')
            b(s*2.1,y,z,.40,.5,3.45,'wood')
            b(s*1.72,y,z,.53,.59,.29,'lightstone')
        b(0,y,z+3.39,4.5,.46,.23,'wood')
        b(0,y,z+3.6,4.91,.41,.91,'stone')
        b(0,y,z+4.48,12.82,.42,.28,'brick')
    for s in [-1,1]:
        # Door linking the hall with each of the recessed side passages.
        for y0,y1 in [(-10.325,-5.98),(-4.62,-.675)]:b(s*6.32,(y0+y1)/2,z,.39,y1-y0,4.97,'stone')
        b(s*6.32,-5.30,z+2.42,.39,1.36,2.55,'stone')
        for y0 in (-5.98,-4.62):b(s*6.32,y0,z,.43,.09,2.42,'wood')
        b(s*6.32,-5.30,z+2.37,.43,1.45,.10,'wood')
        profile(s*6.32,-5.5,z, [(-4.83,4.8),(4.83,4.8),(4.83,5.12),(4.02,5.30),(2.68,5.77),(1.34,6.37),(0,7.05),(-1.34,6.37),(-2.68,5.77),(-4.02,5.30),(-4.83,5.12)],.37,'pale',True)
        b(s*4.32,-9.45,z,3.92,1.95,.37,'lightstone')
        for y in [-10.22,-.95]:
            for x in [s*2.43,s*6.18]:
                b(x,y,z,.37,.41,4.90,'lightstone')
                for zz,w,h in [(0,.63,.21),(.21,.51,.23),(3.17,.58,.19),(4.28,.53,.29)]:
                    b(x,y,z+zz,w,w,h,'stone')
            b(4.31*s,y,z+3.29,3.67,.40,.19,'lightstone')
            for sg in [-1,1]:
                profile(4.31*s+sg*1.63,y,z+3.31,[(0,0),(-.57*sg,0),(-.43*sg,-.06),(-.19*sg,-.24),(0,-.58)][::sg],.37,'lightstone')
            for i in [-1,1]:
                b(4.31*s+i*1.48,y,z+3.05,.54,.39,.25,'lightstone')
            b(4.31*s,y,z+3.47,.27,.34,1.07,'lightstone')
            for k,(ww,hh) in enumerate([(.42,.09),(.59,.08),(.74,.08),(.98,.08),(1.06,.095)]):
                b(s*4.31,y,z+3.83+.079*k,ww,.40,hh,'lightstone')
            for sig in (-1,1):
                b(s*4.31+sig*.39,y,z+4.18,.23,.43,.21,'lightstone')
                b(s*4.31+sig*.32,y,z+4.02,.18,.44,.085,'stone')
            cyl(s*4.31,y,z+2.42,.37,.65,'ruby')
            cyl(s*4.31,y,z+2.36,.25,.065,'gold')
            cyl(s*4.31,y,z+3.07,.25,.10,'gold')
            cyl(s*4.31,y,z+2.12,.032,.24,'gold')
    b(0,-8.63,z+3.6,4.14,.12,.9,'lightstone')
    glyphs('院書山龍',0,-8.71,z+4.04,.78)
    mark('龙山书院',0,-5.3,1,'block')
    setup('Academy',2,roof=True)
    # Cross-section: shallow concave tile courses, uplift at gable ends.
    for s in [-1,1]:
        b(0,-5.5+s*4.8,z+4.57,12.88,.23,.27,'wood')
        b(0,-5.5+s*4.8,z+4.84,13.12,.48,.16,'stone')
        for j in range(4):
            v=j*1.34
            rise=[0,.28,.75,1.35,2.03]
            slope=rise[j+1]-rise[j]
            y=-5.5-s*(5.36-v)
            ramp(0,y if s>0 else y-1.34,z+4.99+rise[j]+(0 if s>0 else slope),13.24,1.34,s*slope,.15,'tile')
            for i in range(-31,32):
                ramp(i*.208,y if s>0 else y-1.34,z+5.132+rise[j]+(0 if s>0 else slope),.083,1.34,s*slope,.082,'tile2')
            for xx in [-6.52,6.52]:
                ramp(xx,y if s>0 else y-1.34,z+5.10+rise[j]+(0 if s>0 else slope),.27,1.34,s*slope,.24,'ridge')
        for i in range(-31,32):
            add('cyl(.088,.21,segs=10)|rot(90,0,0)','ridge',i*.208,-5.5+s*5.33,z+5.10)
        for x in [-6.48,6.48]:
            profile(x,-5.5+s*5.20,z+5.1,[(-.31,.15),(.37,.11),(.54,.75),(.27,.52),(-.31,.35)],.24,'ridge',True)
    b(0,-5.50,z+7.12,13.38,.34,.25,'darktile')
    b(0,-5.50,z+7.35,13.5,.41,.12,'ridge')
    for side in (-1,1):
        profile(0,-5.5,z+7.2,[(side*5.4,.08),(side*6.8,.11),(side*7.02,.86),(side*6.75,.61),(side*6.33,.39)],.32,'darktile')
def site():
    setup('Court')
    b(-14,7,-.55,109,88,.52,'asphalt')
    b(-14,10,-.23,104,78,.23,'path')
    from garden import TREES
    # Split paving at the tree wells; soil is flush with the surrounding tiles.
    y0=0
    for x,y,k,_ in sorted(TREES,key=lambda p:p[1]):
        r=.72*k
        rect(-22,y0,22,y-r,0,.019,'paver')
        rect(-22,y-r,x-r,y+r,0,.019,'paver')
        rect(x+r,y-r,22,y+r,0,.019,'paver')
        y0=y+r
    rect(-22,y0,22,32,0,.019,'paver')
    # Garden beds and courtyard ornaments are appended by garden.py.
    b(-41.25,16,-.03,17.37,31.9,.047,'ash')
    setup('GardenSteps',1)
    steps(-48.75,30.55,Z,1.96)
    setup('GardenSteps',1,-48.75,0,180)
    steps(0,0,Z,1.96)
    setup('Court')
    b(-14,45.5,0,103,.19,.016,'line')
    b(-14,-28.99,-.05,104,.18,.064,'stone')
    for i in range(-10,7):b(6*i,-33,-.032,3.1,.14,.01,'line')
    for i in [-1,1]:b(i*6.44,-26.31,0,.095,4.87,.01,'line')
def emit():
    finish_eaves()
    lines=['# Longshan School V20  /  Z up, metres / generate: python src/build.py','units("m")']
    cache={}
    count=0
    for (g,m,shape),arr in parts.items():
        if (m,shape) not in cache:
            proto='_p'+str(len(cache))
            cache[m,shape]=proto
            rgb=tuple(int(PAL[m][i:i+2],16)/255 for i in (0,2,4))
            lines.append(f'{proto}={shape}|mat("{m}",color={fmt(rgb)},roughness=0.76)')
        proto=cache[m,shape]
        for j in range(0,len(arr),100):
            loc,rot,scale=zip(*arr[j:j+100]);count+=1
            lines.append(f'inst({proto},at={fmt(list(loc))},rot={fmt(list(rot))},scale={fmt(list(scale))},group="{g}",name="{m}_{count}")')
    sc=S/'Longshan.sculta'
    sc.write_text('\n'.join(lines),encoding='utf-8')
    print(len(rooms),'classrooms',len(offices),'offices',sum(map(len,parts.values())),'pieces',len(cache),'prototypes')
    assert len(offices)==2*PAIRS*OFF_N
    assert len(rooms)==31 and set(s[0] for s in stairs)==set('1234567')
    (S/'layout.json').write_text(json.dumps(dict(labels=labels,stairs=stairs,rooms=rooms,offices=offices,glazing=glazing),ensure_ascii=False,indent=1),encoding='utf8')
    run=subprocess.run([SC,'eval','--strict','--scene','--out','Longshan.glb',str(sc)],capture_output=True)
    print(run.stdout[:330].decode('utf8','replace'),run.stderr[:600].decode('utf8','replace'))
    run.check_returncode()
    from finish import finish
    finish(Path("Longshan.glb"))
    print("Window groups:",len(glazing),"with curtains:",sum(bool(a[-1]) for a in glazing))
    package_viewer()

def package_viewer():
    if (S/'viewer.tpl').exists():
        labels=json.loads((S/'layout.json').read_text(encoding='utf8'))['labels']
        tpl=(S/'viewer.tpl').read_text(encoding='utf8')
        for key,file in [('/*WALK_CSS*/','walk.css'),('<!--WALK_UI-->','walk.html'),('/*TREE_JS*/','christmas.js'),('/*WALK_JS*/','walk.js'),('/*LIGHTING_JS*/','lighting.js')]:
            tpl=tpl.replace(key,(S/file).read_text(encoding='utf8'))
        result=tpl.replace('/*THREE*/',(S/'package/build/three.min.js').read_text(encoding='utf8')).replace('GLB_DATA',base64.b64encode(Path('Longshan.glb').read_bytes()).decode()).replace('LABELS_DATA',json.dumps(labels,ensure_ascii=False))
        Path('Longshan.html').write_text(result,encoding='utf8')
if __name__=='__main__':
    site();main();wings();supporting();academy();emit()
