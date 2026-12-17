"""Three schoolboys, metres relative to the courtyard side of the west roof."""
from math import cos,sin,tau,pi
from random import Random
import numpy as np
from garden import Shape, V, rgb, unit

RAIL_X=-22
DECK=11.76
GROUP='West/Roof4/Students'
SPOTS=[17.65,16.32,14.96]
WHITE='f6f8fc'; SHADE='f1f5ff'; BLUE='7ca7dc'; NAVY='93aaca'; JACKET='1256ab'
SHOE='e7e7db';SOLE='c8c7ba'

def sweep(s,points,color,n=12,guide=(0,1,0)):
    # Cross sections perpendicular to each limb. Continuously transport the side axis.
    path=[np.array(row[:3],dtype=float) for row in points]
    side=V(*guide)
    for i,p in enumerate(path):
        axis=unit(path[min(len(path)-1,i+1)]-path[max(0,i-1)])
        if abs(np.dot(side,axis))>.998:side=V(1,0,0) if abs(axis[0])<.9 else V(0,0,1)
        side=unit(side-axis*np.dot(side,axis));front=np.cross(side,axis)
        r=points[i][3];w=points[i][4] if len(points[i])>4 else r
        start=len(s.p)
        for j in range(n):
            a=tau*j/n
            s.vert(p+front*(r*cos(a))+side*(w*sin(a)),color)
        for j in range(n):
            a=start+j;b=start+(j+1)%n
            if i:s.quad(a-n,b-n,b,a)
        for j in range(1,n-1):
            if i==0:s.f.append((start,start+j+1,start+j))
            elif i==len(path)-1:s.f.append((start,start+j,start+j+1))

def turn(s,angle,origin=(0,0,0),pitch=0):
    co,si=cos(angle),sin(angle);c,t=cos(pitch),sin(pitch)
    for i,(x,z,yn) in enumerate(s.p):
        u=c*x+t*z
        s.p[i]=[float(origin[0]+co*u+si*yn),float(origin[2]+c*z-t*x),float(-origin[1]-si*u+co*yn)]

def join(s,q):
    k=len(s.p)
    s.p.extend(q.p);s.col.extend(q.col)
    s.f.extend((a+k,b+k,c+k) for a,b,c in q.f)

def head(s,base,pitch,yaw,style,skin):
    # Local pivot at the base of the neck, facing +X.
    q=Shape();hair=['27242a','211c21','221f20'][style]
    face=[(.033,0,.053,.039,.044),(.025,0,.069,.066,.063),
          (.013,0,.108,.085,.078),(.007,0,.143,.089,.082),
          (.003,0,.186,.092,.082),(-.005,0,.219,.078,.073),(-.014,0,.25,.046,.043)]
    q.loft(face,skin,24)
    for k in (-1,1):
        q.ball((-.007,k*.079,.121),(.021,.013,.031),skin)
        q.ball((-.002,k*.089,.122),(.011,.004,.016),'be805f')
        q.ball((.088,k*.034,.137),(.005,.007,.007),hair,8)
        q.tube((.092,k*.021,.151),(.082,k*.05,.155),.0035,.0026,hair,6)
        if style==2:
            for i in range(16):
                def rim(a):return (.099-k*.007*cos(a),k*.035+.028*cos(a),.138+.021*sin(a))
                q.tube(rim(i*pi/8),rim((i+1)*pi/8),.0019,.0019,'36353a',5)
            q.tube((.09,k*.063,.145),(-.02,k*.085,.139),.0021,.0021,'36353a')
    if style==2:q.tube((.106,-.01,.14),(.106,.01,.14),.0018,.0018,hair)
    q.loft([(.092,0,.112,.011,.011),(.097,0,.119,.012,.009),(.091,0,.145,.005,.005)],skin,9)
    q.tube((.093,-.013,.094),(.093,.013,.094),.0019,.002,'99574b')
    # Contoured hairline around ears, short crops with different fringes.
    rng=Random(103+style);n=36
    bangs=[rng.uniform(-.014,.014) for i in range(n)]
    for j in range(10):
        start=len(q.p);f=j/9
        for i in range(n):
            a=tau*i/n
            fringe=max(0,cos(a))
            edge=.104+.071*fringe-.045*max(0,-cos(a))+bangs[i]
            if style==1:edge+=.021+.011*fringe+.009*sin(a*3)
            z=edge+(.275-edge)*f
            r=max(0,1-((z-.157)/.119)**2)**.5
            r*=1+.032*sin(8*a+f*3)+.025*cos(17*a+f*2)
            q.vert((-.007+.111*r*cos(a),.096*r*sin(a),z),rgb(hair)*(.85+.33*f+.065*sin(a*11)))
        if j:
            for i in range(n):
                a=start+i;b=start+(i+1)%n;q.quad(a-n,b-n,b,a)
    for i in range(1,n-1):q.f.append((start,start+i,start+i+1))
    if style==1:
        # Short tapered sides and a brushed-up forelock.
        for i in range(13):
            a=(i-6)*.14
            sweep(q,[(.073*cos(a),.079*sin(a),.204,.017),
                     (.080*cos(a),.081*sin(a)+.008,.233,.014),
                     (.059*cos(a),.08*sin(a)+.022,.263+bangs[i],.001)],hair,8)
    else:
        for i in range(11):
            a=(i-5)*.166
            sweep(q,[(.045*cos(a),.078*sin(a),.229,.023),
                     (.083*cos(a),.088*sin(a),.20,.018),
                     (.102*cos(a),.092*sin(a)-.009,.167+bangs[i],.001)],hair,7)
    turn(q,yaw,base,pitch)
    join(s,q)

def leg(s,hip,knee,foot,k,style):
    shoe=Shape()
    shoe.loft([(.045,0,.005,.134,.049),(.045,0,.024,.135,.05),(.045,0,.03,.134,.05)],SOLE,16)
    shoe.loft([(.045,0,.025,.131,.048),(.042,0,.058,.126,.047),
               (.018,0,.081,.096,.045),(-.008,0,.097,.065,.043)],SHOE if style!=2 else '4c5669',16)
    for j in range(3):
        x=.053+.014*j
        shoe.tube((x,-.027,.087-.004*j),(x+.003,.027,.087-.004*j),.003,.003,'fcf8ef',5)
    for a in [-1,1]:shoe.tube((-.044,.042*a,.064),(.044,.047*a,.042),.006,.004,BLUE,6)
    turn(shoe,k*.14+(pi if style==1 else 0),foot);join(s,shoe)
    ankle=foot+V(0,0,.09)
    path=[(*ankle,.051,.046),(*(ankle+.09*(knee-ankle)),.065,.059),
          (*(ankle+.15*(knee-ankle)),.058,.055),(*(ankle+.54*(knee-ankle)),.068,.062),
          (*knee,.067,.066),(*(knee+.11*(hip-knee)),.073,.071),
          (*(knee+.74*(hip-knee)),.098,.081),(*hip,.102,.082)]
    sweep(s,path,NAVY)
    for a,b in zip(path,path[1:]):
        for dx in (-.017,-.008,.001,.010):
            s.tube((a[0]+dx,a[1]+k*a[4],a[2]),(b[0]+dx,b[1]+k*b[4],b[2]),.005,.005,SHADE,5)

def arm(s,shoulder,elbow,wrist,k,skin,rest,jacket):
    d=elbow-shoulder
    sleeve=shoulder+d*.68
    s.ball(shoulder,(.07,.066,.054),WHITE)
    if jacket:
        mid=elbow+.83*(wrist-elbow)
        sweep(s,[(*shoulder,.073),(*sleeve,.068),(*elbow,.067),(*(elbow+.45*(wrist-elbow)),.059),(*mid,.056),(*wrist,.034)],WHITE)
        sweep(s,[(*mid,.052),(*wrist,.038)],JACKET)
    else:
        sweep(s,[(*shoulder,.064),(*(shoulder+.24*d),.077),(*sleeve,.066)],WHITE)
        sweep(s,[(*(shoulder+.59*d),.069),(*(shoulder+.69*d),.066)],BLUE)
        sweep(s,[(*(shoulder+.67*d),.054),(*elbow,.044),(*(elbow+.2*(wrist-elbow)),.046),(*wrist,.028)],skin)
    if rest:
        # Palm rests on the rail at 1.17 m, fingers curve around the far edge.
        tip=V(.025,wrist[1],1.185)
        sweep(s,[(*wrist,.027,.03),(*tip,.019,.039),(.051,tip[1],1.165,.016,.036)],skin,10)
        for j in range(4):
            yy=tip[1]+(j-1.5)*.017
            s.tube((.047,yy,1.169),(.048,yy,1.119+.006*abs(j-1)),.009,.007,skin,7)
        s.ball((-.004,tip[1]-k*.033,1.172),(.027,.011,.014),skin,8)
    else:
        s.ball(wrist+V(.013,0,-.043),(.039,.024,.068),skin,10)

def student(i):
    s=Shape();skin=['eab993','e0ac88','d9a782'][i]
    # ankle, knee and hip offsets, then shoulder and neck: each is a distinct stance.
    hip=[V(-.249,0,.904),V(-.242,0,.877),V(-.469,0,.934)][i]
    shoulder=[V(-.184,0,1.437),V(-.118,0,1.392),V(-.215,0,1.416)][i]
    depth=shoulder-hip
    for k in [-1,1]:
        foot=[V(-.276+.032*k,k*.123,0),V(-.55+.116*k,k*.152,0),V(-.512+k*.099,k*.147,0)][i]
        knee=[V(-.214+.019*k,k*.107,.501),V(-.435+.081*k,k*.119,.46),V(-.421+.075*k,.129*k,.514)][i]
        leg(s,hip+V(0,k*.077,0),knee,foot,k,i)
    s.loft([(hip[0],0,hip[2]-.079,.098,.135),(hip[0],0,hip[2]+.025,.092,.138)],NAVY)
    # Loose white polo with striped side panels, sleeve cuffs and a folded collar.
    rows=[(-.106,.148,.181),(-.078,.147,.18),(.04,.132,.171),(.23,.11,.146),(.40,.115,.148),
          (.71,.128,.166),(.91,.112,.19),(.993,.084,.179),(1.053,.071,.09)]
    for j,(t,r,w) in enumerate(rows):
        pos=hip+t*depth;start=len(s.p);n=40
        if i==1:
            w+=.014+.012*max(0,sin(pi*t))
            r+=.012*max(0,sin(pi*t))
            pos[0]-=.025*max(0,1-t*6)
        for a in range(n):
            ang=tau*a/n
            crinkle=.005*cos(7*ang+3*t)+.003*sin(11*ang-2*t)
            s.vert(pos+V((r+crinkle)*cos(ang),(w+crinkle)*sin(ang),.007*sin(ang*3)*(1-t)),WHITE)
        if j:
            for a in range(n):
                b=start+a;c=start+(a+1)%n;s.quad(b-n,c-n,c,b)
    for k in [-1,1]:
        for (t,r,w),(u,d,h) in zip(rows[:6],rows[1:7]):
            p=hip+t*depth+V(0,k*(w+.005),0);q=hip+u*depth+V(0,k*(h+.005),0)
            if i==0:s.tube(p,q,.012,.012,JACKET,6)
        sh=shoulder+V(0,k*(.194 if i==1 else .176),-.031)
        if i==0:
            el=V(-.307 if k==1 else -.252,k*.204,1.14)
            wr=V(-.169 if k==1 else -.223,k*.166,.931 if k==1 else .879)
        elif i==1:
            el=V(-.016,k*.375,1.216)
            wr=V(-.26,k*.20,1.063) if k>0 else V(-.045,-.594,1.194)
        else:
            el=V(-.335,k*.244,1.184)
            wr=V(-.065,k*.279,1.193)
        arm(s,sh,el,wr,k,skin,i==2 or (i==1 and k<0),i==0)
    if i==0:
        # The jacket has a white shoulder yoke, blue hem and an open front.
        for k in [-1,1]:
            for j in range(24):
                def outer(t,r,w,a):
                    return hip+t*depth+V((r+.014)*cos(a),(w+.014)*sin(a),.005*sin(7*a))
                for (t,r,w),(v,d,h) in zip(rows[:7],rows[1:8]):
                    a=k*(.39+(pi-.39)*j/24);b=k*(.39+(pi-.39)*(j+1)/24)
                    col=('104084' if j==0 or t<-.03 else JACKET) if t<.71 else WHITE
                    s.quad(*(s.vert(pt,col) for pt in [outer(t,r,w,a),outer(t,r,w,b),outer(v,d,h,b),outer(v,d,h,a)]))
    direction=-1 if i==1 else 1
    collar=shoulder+V(.012*direction,0,.031)
    neck=collar+V([.023,-.027,.070][i],0,.037)
    s.tube(collar-V(0,0,.05),neck+V(0,0,.096),.059,.051,skin,16)
    s.loft([(*collar,.091,.099),(*(collar+V(0,0,.028)),.076,.082)],BLUE,24)
    for k in (-1,1):
        s.quad(*(s.vert(collar+V(x*direction,k*y,z),BLUE) for x,y,z in [(.068,.005,.02),(.003,.101,.007),(.089,.069,-.062),(.093,.009,-.023)]))
    for j in range(2):
        s.ball(shoulder+V(.111*direction,0,-.031-j*.039),(.006,.005,.006),'b7c4cf',8)
    logo=shoulder+V(direction*(.127 if i==0 else .116),.074*direction,-.079)
    s.ball(logo,(.011,.026,.027),'3198c9',10)
    s.ball(logo+V(.006*direction,0,0),(.007,.020,.020),WHITE,10)
    s.ball(logo+V(.013*direction,0,0),(.004,.016,.006),'c73943',10)
    head(s,neck,[-.069,.04,.306][i],[.14,pi+.57,-.18][i],i,skin)
    return s

def install(e):
    for i,name in enumerate(['临栏远望','斜倚栏杆','双手撑栏']):
        e.put(e.mesh(name,student(i)),(RAIL_X,SPOTS[i],DECK),group=GROUP)
        x=[-.257,-.356,-.401][i]
        e.block(RAIL_X+x,SPOTS[i],DECK,[.34,.56,.57][i],.48,[1.78,1.73,1.75][i])
