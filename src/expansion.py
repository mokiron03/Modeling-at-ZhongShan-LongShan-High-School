"""V19 extension. Layout in campus metres, +Y from academy toward sports hall.
Footprints and bay counts inferred from the aerial references, not surveyed plans.
"""
from math import pi,tau,sin,cos,sqrt,atan2,ceil,hypot
from random import Random
from PIL import Image,ImageDraw,ImageFont
from garden import Shape,rgb

H=3.6
ivory='eee5d6'; white='f5f3eb'; shadow='bfb8ad'; blue='89aac0'; rose='d48b80'
tile='da7632'; ridge='ae5027'; glass='475d63'; ink='293c41'
def quad(s,a,b,c,d,color):
    s.quad(*(s.vert(p,color) for p in (a,b,c,d)))

def sign(e,group,text,x,y,z,w,h,fg,bg=None,vertical=False,angle=0,font='simkai',name=None):
    # Set the inscription on a plane, using the same local fonts as the old campus.
    key='Inscription_'+(name or text)
    sz=144
    W,D=(166,sz*len(text)+40) if vertical else (sz*len(text)+40,166)
    img=Image.new('RGBA',(W,D),('#'+bg) if bg else (0,0,0,0))
    draw=ImageDraw.Draw(img)
    face=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',121)
    for i,t in enumerate(text):
        xy=(W/2,92+i*sz) if vertical else (92+i*sz,D/2)
        draw.text(xy,t,font=face,anchor='mm',fill='#'+fg,stroke_width=1)
    mat=e.material(key,img)
    if not bg:e.g['materials'][mat].update(alphaMode='MASK',alphaCutoff=.4)
    s=Shape()
    quad(s,(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h),'ffffff')
    s.uv=[(0,1),(1,1),(1,0),(0,0)]
    e.put(e.mesh(name or text,s,key),(x,y,z),angle,group=group)

def sports(e):
    # Track and court markings share a ground texture to avoid z-fighting.
    unit=28
    img=Image.new('RGBA',(120*unit,74*unit),(0,0,0,0))
    d=ImageDraw.Draw(img)
    def oval(t,c,fill=False):
        r=round(t*unit)
        d.rounded_rectangle((r,r,120*unit-r-1,74*unit-r-1),37*unit-r,
           fill=c if fill else None,outline=c,width=2)
    oval(0,'#a64c44',True)
    for i in range(7):oval(.2+i*1.08,'#efcfc0')
    oval(6.82,'#b85b50',True)
    for t in (1,67):
        for i in range(6):
            x=(64+i*.48)*unit
            d.line((x,(t-.65)*unit,x,(t+5.75)*unit),'#f5e0d5',3)
            d.text((x+6,(t+5.1-i*1.06)*unit),str(i+1),font=ImageFont.truetype('arial.ttf',14),fill='white',anchor='mm')
    court=Image.new('RGB',(28*unit,15*unit),'#649785')
    pen=ImageDraw.Draw(court)
    def rect(x,y,w,h):return (round(x*unit),round(y*unit),round((x+w)*unit)-1,round((y+h)*unit)-1)
    line='#fbf6d7'
    pen.rectangle(rect(0,0,28,15),outline=line,width=3)
    pen.ellipse(rect(12.2,5.7,3.6,3.6),'#bf7061',line,2)
    pen.line((14*unit,0,14*unit,15*unit),line,2)
    for i in (0,1):
        pen.rectangle(rect(22.2*i,5.05,5.8,4.9),outline=line,width=2)
        pen.ellipse(rect(4+16.4*i,5.7,3.6,3.6),outline=line,width=2)
        cx=1.58+24.84*i
        pen.arc(rect(cx-6.75,.75,13.5,13.5),-78+180*i,78+180*i,line,2)
        for v in (.9,14.1):pen.line((28*i*unit,v*unit,(3+22*i)*unit,v*unit),line,2)
    courts=[(u,v,False) for u in (-22.1,8.1) for v in (80,96,112)]+[(-46.4,96,True)]
    for x,y,turn in courts:
        patch=court.transpose(Image.Transpose.ROTATE_90) if turn else court
        img.paste(patch,(int((x+68)*unit-patch.width/2),int((133-y)*unit-patch.height/2)))
    def surface(name,img,x,y,w,h):
        m=e.material(name,img);e.g['materials'][m].update(alphaMode='MASK',alphaCutoff=.48)
        s=Shape()
        quad(s,(x,y,.035),(x+w,y,.035),(x+w,y+h,.035),(x,y+h,.035),'ffffff')
        s.uv=[(0,1),(1,1),(1,0),(0,0)]
        e.put(e.mesh(name,s,name),group='Track/F1')
    surface('田径场',img,-68,59,120,74)
    surface('后场',court.transpose(Image.Transpose.ROTATE_90),32.5,163,15,28)
    courts.append((40,177,True))
    s=Shape();b=s.box
    steel='427a87'
    b(0,0,.04,1.02,.9,.41,steel);b(0,0,.45,.72,.6,.32,steel)
    for z,dz in ((.51,2.58),(.63,2.94)):
        s.tube((-.45,0,z),(.18,0,dz),.112,.102,steel)
        s.tube((.18,0,dz),(2.12,0,dz+.46),.082,.076,steel)
    b(2.14,0,2.9,.064,1.8,1.06,'b4d8df')
    for w,h,z in [(1.78,1.04,2.91),(.6,.46,3.05)]:
        for i in [-1,1]:
            b(2.186,i*w/2,z,.03,.04,h,white);b(2.186,0,z+(i+1)*h/2,.03,w,.036,white)
    b(2.27,0,3.025,.19,.135,.04,'bb441c')
    for i in range(18):
        a=tau*i/18
        pt=lambda t,r=.23,z=3.05:(2.57+r*cos(t),r*sin(t),z)
        s.tube(pt(a),pt(a+tau/18),.022,.022,'df501b',6)
        for k in [-1,1]:s.tube(pt(a),pt(a+k*.84,.15,2.67),.005,.005,white,4)
    hoop=e.mesh('球架',s)
    for x,y,turn in courts:
        for i in (0,1):
            a=pi*i+turn*pi/2
            p=x-14.55*cos(a);q=y-14.55*sin(a)
            e.put(hoop,(p,q,0),a,group='Track/F1')
            e.block(p,q,0,.88 if turn else 1.02,1.02 if turn else .88,2.55)

# Repeated facade components use a local X axis along the wall and -Y outward.
def edge(e,group,mesh,x,y,z,angle=0):
    e.put(mesh,(x,y,z),angle,group=group)
def panel(s,x,y,z,w,h=1.25):
    b=s.box
    b(x,y,z,w,.21,h,ivory)
    b(x,y-.128,z+h*.19,w*.68,.049,h*.61,rose)
    b(x,y-.129,z+h*.35,w*.82,.052,h*.29,rose)
    b(x,y,z+h-.035,w,.29,.105,blue)
    b(x-w/2+.05,y-.12,z,.13,.16,h+.135,white)
    b(x-w/2+.05,y-.21,z+h-.53,.049,.035,.56,blue)

def facade(e,w,n,kind,cache):
    key=(w,n,kind)
    if key in cache:return cache[key]
    s=Shape();b=s.box;win=Shape();bw=w/n
    for i in range(n):
        x=(i+.5)*bw-w/2
        if kind=='pink':panel(s,x,-.18,0,bw,1.44)
        else:
            b(x,0,0,bw,.28,1.02,ivory)
            b(x,-.14,.95,bw,.15,.075,white)
        low=1.44 if kind=='pink' else 1.02
        high=3.08 if kind!='small' else 2.63
        width=bw*dict(pink=.90,small=.4,plain=.78,inner=.78)[kind]
        b(x,0,high,bw,.28,H-high,ivory)
        for r in [-1,1]:
            b(x+r*(bw+width)/4,0,low,(bw-width)/2,.28,high-low,ivory)
        win.box(x,.028,low,width,.045,high-low,['576c70','33494f','486165','395457'][i%4])
        count=max(2,round(width/.83))
        for k in range(count+1):b(x-width/2+k*width/count,-.04,low,.054,.13,high-low,'dcdcd2')
        b(x,-.045,high-.46,width,.13,.055,'dcdcd2')
        if kind=='plain' and i%2==0:
            b(x+.12,-.35,.23,.86,.5,.55,'d3cec0')
            b(x+.25,-.608,.28,.48,.025,.45,'838e8c')
            for k in range(6):b(x+.25,-.625,.3+.07*k,.49,.035,.021,white)
    cache[key]=e.mesh('窗带_'+kind,s,'Ceramic18'),e.mesh('窗玻璃',win,'Pane18')
    return cache[key]

def side(e,g,x,y,z,w,a,kind,spacing=4.15,solid=True):
    for m in facade(e,w,max(1,round(w/spacing)),kind,e.bays):
        edge(e,g,m,x,y,z,a)
    if solid:e.block(x,y,z,w if abs(cos(a))>.5 else .28,.28 if abs(cos(a))>.5 else w,H)

def roof(e,group,x,y,z,w,d,orange=True,hole=None,outline=None):
    s=Shape();b=s.box
    if hole:
        u,v=hole
        for k in [-1,1]:
            b(0,k*(d+v)/4,-.19,w,(d-v)/2,.19,'a59f98')
            b(k*(w+u)/4,0,-.19,(w-u)/2,v,.19,'a59f98')
            b(k*u/2,0,0,.22,v,.71,white);b(0,k*v/2,0,u,.22,.71,white)
    else:b(0,0,-.19,w,d,.19,'a59f98')
    if outline is None:
        outline=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    # Offset both rings from the same outline, including the re-entrant corner.
    def normal(a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]
        return dy/hypot(dx,dy),-dx/hypot(dx,dy)
    normals=[normal(p,outline[(i+1)%len(outline)]) for i,p in enumerate(outline)]
    def point(i,r,h):
        j=i%len(outline)
        return tuple(outline[j][k]+r*(normals[j-1][k]+normals[j][k]) for k in (0,1))+(h,)
    for i in range(len(outline)):
        def strip(r1,h1,r2,h2,col):
            quad(s,point(i,r1,h1),point(i+1,r1,h1),point(i+1,r2,h2),point(i,r2,h2),col)
        if not orange:
            strip(0,0,0,.56,shadow);strip(0,.56,-.25,.56,white);strip(-.25,.56,-.25,0,shadow)
            continue
        strip(.7,-.15,.7,.06,ivory);strip(-.2,-.15,.7,-.15,ivory)
        strip(.7,.06,-.7,.83,tile);strip(-.7,.83,-.7,0,ivory)
        s.tube(point(i,.72,.08),point(i,-.7,.87),.094,.084,'f9ae59',8)
        s.tube(point(i,-.7,.84),point(i+1,-.7,.84),.08,.08,ridge,8)
        a,b=point(i,.70,.065),point(i+1,.70,.065)
        c,dest=point(i,-.70,.85),point(i+1,-.70,.85)
        count=ceil(hypot(a[0]-b[0],a[1]-b[1])/.34)
        for j in range(1,count):
            def mix(p,q):return tuple(u+(v-u)*j/count for u,v in zip(p,q))
            s.tube(mix(a,b),mix(c,dest),.05,.05,'ee9948',5)
    edge(e,group,e.mesh('屋面',s),x,y,z)

PILOTIS=2*H

def open_storey(e):
    # Same bearing grid as the floors above. Omit the entire 18 m light well.
    g='Teaching/F1'
    frame=Shape()
    def pier(x,y):
        frame.box(x,y,0,.57,.57,PILOTIS-.2,ivory)
        frame.box(x,y,0,.64,.64,.25,'888883')
        frame.box(x,y,PILOTIS-.62,.76,.76,.39,white)
        e.block(x,y,0,.64,.64,PILOTIS-.2)
    for y in (136.6,144.7,152.6,171.4,179.4,187.4):
        for x in (-61.45,-54.8,-47.65,-42.2,-35.8,-30.35,-23.2,-16.55):
            if y in (152.6,171.4) and -49<x<-29:continue
            pier(x,y)
        frame.box(-39,y,PILOTIS-.63,46,.42,.42,white)
    for x in (-61.45,-54.8,-23.2,-16.55):
        pier(x,162)
        frame.box(x,162,PILOTIS-.59,.45,52,.38,white)
        if x>-30:
            for y in (196,204.45):pier(x,y)
    for y in (196,204.45):
        pier(-29.5,y)
        frame.box(-23,y,PILOTIS-.63,14,.42,.42,white)
    for x in (-29.5,-23.2,-16.55):frame.box(x,196.5,PILOTIS-.59,.43,17,.38,white)
    for x in (-42.2,-35.8):
        for y in (144.5,179.5):frame.box(x,y,PILOTIS-.6,.42,17,.39,white)
    e.put(e.mesh('首层架空梁柱',frame,'Ceramic18'),group=g)
    lights=Shape()
    for y in (140.5,148.7,175.5,183.45):
        for x in (-58,-51,-39,-27,-20):lights.box(x,y,PILOTIS-.31,1.3,.17,.085,white)
    e.put(e.mesh('架空层灯带',lights,'RoomLight'),group=g)

def promenade(e,length,n,dorm=False):
    """Local south-facing open bays, with the door wall behind the parapet."""
    s=Shape();b=s.box
    pitch=length/n
    depth=1.72 if dorm else 2.6
    b(0,depth/2,-.2,length,depth+.28,.2,ivory)
    b(0,0,-.18,length,.32,.135,rose if dorm else white)
    for i in range(n):
        x=(i+.5)*pitch-length/2
        if dorm:
            b(x,0,0,pitch,.19,1.05,'ece8e3')
            b(x,0,1.04,pitch,.31,.105,'d98b63')
            b(x-pitch/2+.09,-.1,.13,.24,.18,.94,ivory)
            b(x-pitch/2+.09,-.2,.56,.055,.035,.4,shadow)
        else:
            panel(s,x,0,-.08,pitch,1.24)
        # Recessed doors, transoms and mullioned windows.
        b(x,depth,0,pitch,.2,H,ivory)
        door=x-pitch/2+.76
        b(door,depth-.14,0,1.06,.1,2.82,ink)
        b(door,depth-.2,.05,.9,.04,2.22,'637979')
        b(door,depth-.23,1.18,.68,.035,.9,'98b0b0')
        b(door+.3,depth-.26,.93,.06,.06,.17,white)
        b(door,depth-.21,2.33,1,.06,.055,white)
        w=pitch-1.94
        b(x+.64,depth-.14,.93,w,.105,1.89,'486367')
        for j in range(4):
            b(x+.64+w*(j/3-.5),depth-.22,.93,.055,.09,1.89,white)
        for z in [.91,2.32,2.8]:
            b(x+.64,depth-.22,z,w+.09,.09,.06,white)
        b(x,.5*depth,H-.41,.21,depth,.21,ivory)
    for i in range(n+1):
        x=(i-n/2)*pitch
        if i in (0,n):
            b(x,depth/2,0,.25,depth+.23,H,ivory)
        elif dorm or i%2==0:
            b(x,.13,0,.24,.28,H,white)
    return e.mesh('宿舍阳台' if dorm else '广场外廊',s,'Ceramic18')

def school(e):
    # Four open galleries with continuous corner slabs. No guessed internal stairs.
    s=Shape();lamps=Shape()
    for i in range(4):
        x=4.5*i-6.75
        panel(s,x,0,-.18,4.50,1.28)
        s.box(x,1.23,3.23,4.5,.053,.064,'535858')
        for j in [-1,1]:
            s.box(x+j*.56,1.23,3.1,.021,.021,.34,'485455')
        s.box(x,1.23,3.07,1.39,.17,.067,white)
        lamps.box(x,1.23,3.03,1.33,.126,.047,white)
    rail=e.mesh('内廊 · 粉砖栏板',s,'Ceramic18')
    lamp=e.mesh('内廊 · 日光灯',lamps,'RoomLight')
    s=Shape()
    for i in [-1,1]:
        s.box(0,i*17.5,-.21,46,17,.21,'dbd8cf')
        s.box(i*16,0,-.21,14,18,.21,'dbd8cf')
        if i==1:s.box(16,34.5,-.21,14,17,.21,'dbd8cf')
    slab=e.mesh('回廊楼板',s)
    s=Shape()
    for i in [-1,1]:
        for x in [-4.5,4.5]:s.box(x,i*9,0,.45,.48,H,ivory)
        for y in [-8.94,0,8.94]:
            s.loft([(i*9,y,0,.32,.32),(i*9,y,H,.32,.32)],'d7d5cd')
    posts=e.mesh('天井柱',s,'Ceramic18')
    s=Shape()
    for i in [-1,1]:
        for j in [-1,1]:
            x=i*5.82+j*2.45
            s.box(x,0,0,.95,.19,H,ivory)
            s.box(x,0,0,.86,.23,2.59,'30484a')
            s.box(x,-.119,1.12,.71,.018,1.32,'729493')
            s.box(x+.3,-.14,.92,.047,.05,.24,white)
    front=promenade(e,42.9,8)
    open_storey(e)
    top=PILOTIS+6*H
    doors=e.mesh('内廊门',s)
    for f in range(7):
        g='Teaching/F'+str(f+1)
        z=PILOTIS+(f-1)*H
        if f:edge(e,g,posts,-39,162,z)
        else:e.put(posts,(-39,162,0),scale=(1,1,PILOTIS/H),group=g)
        for k in range(4):
            a=k*pi/2
            edge(e,g,lamp,-39-9*sin(a),162+9*cos(a),z,a)
        if not f:continue
        edge(e,g,slab,-39,162,z)
        for x,y,w,a,k in [(-61.88,162,52,-pi/2,'plain'),(-16.12,170.5,69,pi/2,'plain'),
                         (-46,187.87,32,pi,'plain'),(-29.87,196.5,17,-pi/2,'small'),(-23,204.86,14,pi,'plain')]:
            side(e,g,x,y,z,w,a,k)
        edge(e,g,front,-40.55,136.12,z)
        e.block(-40.55,136.12,z,42.9,.21,1.2)
        e.block(-40.55,138.72,z,42.9,.25,H)
        e.block(-40.55,137.42,z-.2,42.9,2.8,.2)
        e.block(-19.1,137.42,z,.25,2.8,H)
        for k in range(4):
            a=k*pi/2;u=-sin(a);v=cos(a)
            x=-39+9*u;y=162+9*v
            edge(e,g,rail,x,y,z,a)
            e.block(x,y,z,18 if k%2==0 else .21,.21 if k%2==0 else 18,1.18)
            # 2.65 m recessed corridor, paired door bays flanking each window.
            x+=2.65*u;y+=2.65*v
            edge(e,g,doors,x,y,z,a)
            for i in [-1,1]:
                side(e,g,x+5.82*i*v,y-5.82*i*u,z,4.06,a,'inner')
                side(e,g,x+10.16*i*v,y-10.16*i*u,z,2.98,a,'inner')
            side(e,g,x,y,z,5.84,a,'inner')
            e.block(x,y,z,23.3 if k%2==0 else .21,.21 if k%2==0 else 23.3,H)
    for i in [-1,1]:
        for j in [-1,1]:e.block(-39+i*4.5,162+9*j,0,.45,.48,top)
        for j in [-1,0,1]:e.block(-39+i*9,162+8.94*j,0,.64,.64,top)
    s=Shape();s.box(-17.55,136.18,0,3.1,.59,H,ivory)
    end=e.mesh('教学楼端墙',s)
    for f in range(1,7):edge(e,'Teaching/F'+str(f+1),end,0,0,PILOTIS+(f-1)*H)
    e.block(-17.55,136.18,PILOTIS,3.1,.59,6*H)
    sign(e,'Teaching/F7','教学楼②',-17.55,135.87,top-12.8,1.4,6.35,'765331',vertical=True)
    for x,t in [(-43.5,'情怀·胸怀家国 尊师爱校 志存高远 勇于担当'),(-34.5,'风度·衣着整洁 语言文雅 仪表阳光 举止文明')]:
        sign(e,'Teaching/F7',t,x,170.65,PILOTIS-2.36,.89,20.34,'ffe19a','b42837',True,font='simhei')
    g='Teaching/Roof7'
    roof(e,g,-39,162,top,46,52,hole=(18,18),outline=[(-23,-26),(23,-26),(23,43),(9,43),(9,26),(-23,26)])
    roof(e,g,-23,196.5,top,14,17,outline=[])
    for x,y in [(-56,141),(-21,181),(-21,199)]:
        s=Shape();s.box(x,y,top,5,4,2.38,ivory);s.box(x,y-2.02,top,1.3,.1,2.07,ink)
        edge(e,g,e.mesh('出屋面小间',s),0,0,0);roof(e,g,x,y,top+2.38,5.1,4.1)

def residence(e):
    for idx,(x,y,w,d,u,v,floors) in enumerate([(-86,151,38,66,10,31,7),(-88,68.5,32,37,13,7,6),(-91,38,27,17,0,0,5)]):
        name='Residence'+str(idx+1)
        if idx==0:
            balconies=[promenade(e,w-2.04,10,True),promenade(e,d-2.04,17,True)]
        for f in range(floors):
            z=f*H;g=name+'/F'+str(f+1)
            for k in range(4):
                a=pi*k/2;dx=sin(a);dy=-cos(a);L,D=(w,d) if k%2==0 else (d,w)
                A,B=(u,v) if k%2==0 else (v,u)
                offset=D/2-(2.8 if f==0 and k==1 else .14)
                if idx==0 and f>0 and k in (0,1):
                    # Stop both runs at a solid shared corner.
                    trim=1.02
                    px=x+dx*offset+(-trim if k==0 else 0)
                    py=y+dy*offset+(trim if k==1 else 0)
                    edge(e,g,balconies[k],px,py,z,a)
                    e.block(px,py,z,L-2*trim if k==0 else .25,.25 if k==0 else L-2*trim,1.15)
                    e.block(px-dx*1.72,py-dy*1.72,z,L-2*trim if k==0 else .24,.24 if k==0 else L-2*trim,H)
                    if k==0:
                        corner=Shape();corner.box(x+w/2-1.03,y-d/2+1.03,0,2.06,2.06,H,ivory)
                        edge(e,g,e.mesh('阳台端墙',corner),0,0,z)
                        e.block(x+w/2-1.03,y-d/2+1.03,z,2.06,2.06,H)
                else:
                    side(e,g,x+dx*offset,y+dy*offset,z,L,a,'small' if k%2==0 else 'plain',3.8)
                if u:side(e,g,x+dx*B/2,y+dy*B/2,z,A,a+pi,'inner')
            if f==0:
                s=Shape()
                for j in range(ceil(d/5)):
                    q=y-d/2+.55+j*5
                    s.box(x+w/2-.36,q,0,.6,.61,H,ivory);e.block(x+w/2-.36,q,0,.6,.61,H)
                s.box(x+w/2-1.35,y,H-.2,2.82,d,.2,ivory)
                edge(e,g,e.mesh('廊下',s),0,0,0)
        z=floors*H;g=name+'/Roof'+str(floors)
        roof(e,g,x,y,z,w,d,idx<2,(u,v) if u else None)
        s=Shape()
        for k in [-1,1]:
            for j in [-1,1]:
                cx=x+k*(w/2-5);cy=y+j*(d/2-4.7)
                s.loft([(cx,cy,z,1.3,1.3),(cx,cy,z+1.68,1.3,1.3),(cx,cy,z+1.87,.77,.77)],'c8cacf',18)
                s.box(cx,cy,z+.45,.15,6,.15,white)
            s.box(x+k*(w/2-4),y,z,5,6,2.31,ivory)
            roof(e,g,x+k*(w/2-4),y,z+2.31,5,6,idx<2)
        edge(e,g,e.mesh('天面设备',s),0,0,0)
    # Skew block on the south-west boundary.
    a=-.31;x=-89;y=15
    for f in range(4):
        g='Residence4/F'+str(f+1);z=f*H
        for k in range(4):
            t=a+k*pi/2;w,d=(31,12) if k%2==0 else (12,31)
            side(e,g,x+sin(t)*d/2,y-cos(t)*d/2,z,w,t,'plain',3.9,False)
    for j in range(-15,16):e.block(x+j*cos(a),y+j*sin(a),0,1.2,12.5,14.4)
    s=Shape();s.box(0,0,14.23,31,12,.23,shadow)
    for i in [-1,1]:
        s.box(i*15.45,0,14.4,.21,12,.34,white);s.box(0,i*5.92,14.4,31,.21,.34,white)
    for j in range(9):s.box(3*j-12,0,14.46,1.96,8,.2,'666b72')
    edge(e,'Residence4/Roof4',e.mesh('西南屋面',s),x,y,0,a)

def dining(e):
    for f in range(2):
        g='Dining/F'+str(f+1);z=f*H
        side(e,g,-100,102.5,z,27,-pi/2,'plain')
        for j in [-1,1]:
            side(e,g,-85.5,102.5+j*13.5,z,29,pi if j==1 else 0,'plain')
            side(e,g,-71,102.5+j*9,z,9,pi/2,'inner',4.5)
        if f:side(e,g,-71,102.5,z,9,pi/2,'inner')
        s=Shape();s.box(-85.5,102.5,z,29,27,.13,'dad6c8')
        for j in [-1,1]:
            s.box(-71,102.5+4.33*j,z,.5,.5,H,white);e.block(-71,102.5+4.33*j,z,.5,.5,H)
            for k in range(4):
                cx=-76-k*6;cy=102.5+6*j
                s.box(cx,cy,z,.45,.45,H,white);e.block(cx,cy,z,.45,.45,H)
        edge(e,g,e.mesh('饭堂楼板',s),0,0,0)
        e.block(-85.5,102.5,z-.05,29,27,.18)
    g='Dining/Roof2';roof(e,g,-85.5,102.5,7.2,29,27,False)
    s=Shape()
    for j in range(5):
        for k in range(3):s.box(-96.8+5.65*j,93.95+k*8.57,7.2,5.52,8.4,.05,'696a6d')
    for j in range(32):
        def p(i,x):
            t=i/16-1
            return (x,102.5+4.45*t,7.34+1.74*(1-t*t))
        quad(s,p(j,-89),p(j,-70.8),p(j+1,-70.8),p(j+1,-89),'93bdd6')
        for x in [-89,-70.8]:
            quad(s,p(j,x),p(j+1,x),(x,p(j+1,x)[1],7.2),(x,p(j,x)[1],7.2),'adc9d4')
        if j%2==0:s.tube(p(j,-89),p(j,-70.8),.044,.044,'aacbdc',6)
    s.box(-70.4,102.5,3.15,2,10,.21,white)
    s.box(-70.87,102.5,6.12,.43,9.5,1.17,ivory)
    edge(e,g,e.mesh('饭堂 · 蓝色弧顶',s),0,0,0)
    sign(e,'Dining/F2','饭 堂',-70.63,102.5,6.18,3.58,1.03,'8f322a',angle=pi/2)
def memorial(e,bush):
    g='Memorial/F1';s=Shape();b=s.box
    def block(x,y,z,w,d,h,c):
        b(x,y,z,w,d,h,c);e.block(x,y,z,w,d,h)
    # Deep folded roof and exposed side ribs.
    for i in [-1,1]:
        x=2+14.87*i
        block(x,175,0,.29,62,10.32,white)
        b(x,175,10.32,.24,62,3.6,glass)
        for j in range(13):
            b(x,145+5*j,9.8,.86,.56,4.42,white)
            s.tube((x,145+5*j,13.45),(x+i*.77,145+5*j,14.51),.29,.29,white,6)
        quad(s,(2,143.5,17.26),(2+i*15.6,143.5,14),(2+i*15.6,206.4,14),(2,206.4,17.26),'686a6b')
        for j in range(26):
            s.tube((2,143.5+2.51*j,17.26),(2+i*15.6,143.5+2.51*j,14),.043,.043,'838587',5)
        for y in [144,206]:
            quad(s,(2,y,13.93),(2+i*15,y,13.93),(2+i*15,y,14.02),(2,y,17.25),white)
        block(2+i*14.64,140,0,.72,8,10.22,white)
        quad(s,(2,135.7,13.39),(2+i*15.11,135.7,10.34),(2+i*15.11,144,10.34),(2,144,13.39),'626368')
    block(2,205.94,0,30,.25,14,white)
    from gym import entrance
    entrance(e,s,block,sign,quad,white)
    # Library opening.
    def arch(x,y,r,h,base,top,fall):
        def edgept(i,dy=0):
            t=i*pi/60
            return (x+r*cos(t),y+dy,base+h*sin(t))
        for j in range(60):
            p,q=edgept(j),edgept(j+1)
            high=lambda p:(p[0],p[1],top-fall*abs(p[0]-x)/r)
            quad(s,p,q,high(q),high(p),white)
            quad(s,p,q,edgept(j+1,.8),edgept(j,.8),'dfdfd8')
            quad(s,edgept(j,.8),edgept(j+1,.8),high(edgept(j+1,.8)),high(edgept(j,.8)),white)
    # Commemorative bust and clipped conifers.
    block(2,142,2.65,6,1.7,.38,'363637')
    b(2,142,3.03,1.86,1.26,1.28,'3f3834')
    s.loft([(2,142,4.31,.49,.38),(2,142,4.95,.8,.38),(2,142,5.16,.26,.22),(2,142,5.38,.2,.17)],'393431')
    s.ball((2,141.97,5.56),(.294,.32,.39),'443835')
    s.ball((2,141.69,5.51),(.057,.076,.09),'4b433e',10)
    for i in (-1,1):
        s.ball((2+i*.287,141.93,5.54),(.044,.064,.084),'453d38',8)
        s.tube((2+i*.371,141.635,5),(2,141.663,4.43),.039,.013,'524741')
        s.ball((2+i*.107,141.68,5.615),(.079,.034,.023),'322d2b',8)
    for i in [-1,1]:
        for j in range(3):
            x=2+i*(1.48+j*.64)
            s.loft([(x,142,3,.34,.34),(x,142,3.6,.29,.29),(x,142,5.16-.31*j,.02,.02)],'223c29')
    for j in range(23):
        x=-7.1+j*.823
        s.loft([(x,136.46,.04,.17,.17),(x,136.46,.38,.26,.26)],white)
        s.ball((x,136.46,.45),(.36,.31,.21),'345234',8)
        for i in range(5):s.ball((x+.2*cos(i*2.4),136.46+.18*sin(i*2.4),.63),(.116,)*3,'c92c32',6)
    # Tower and lower library.
    for i in [-1,1]:
        x=18.52+i*1.47
        block(x,137,0,.57,5.4,15.74,white)
        quad(s,(x-.29,134.3,15.74),(x+.29,134.3,15.74),(x+.29,139.7,18.4),(x-.29,139.7,18.4),white)
        for k in [-1,1]:
            u=x+k*.285;quad(s,(u,134.3,15.72),(u,139.7,15.72),(u,139.7,18.4),(u,134.3,15.76),white)
    block(18.52,136.5,0,2.43,3.67,14.2,white)
    b(18.52,134.06,5.98,2.52,.46,8.83,white)
    sign(e,g,'方一谦纪念大楼',18.52,133.818,6.32,1.33,8.17,'282528',vertical=True)
    arch(30.1,136,9.96,7.3,.1,9.92,0)
    block(30.1,137.38,0,19.9,.41,9.64,'354348')
    for j in range(14):b(20.4+j*1.49,137.1,0,.125,.18,7.44,white)
    for j in range(6):b(30.1,137.1,1.35*j,19.7,.19,.11,white)
    for j in [3.32,6.38]:b(30.1,136.96,j,19.6,.38,.31,white)
    for i in [-1,1]:block(30.1+9.88*i,146,0,.32,20,9.85,white)
    block(30.1,155.9,0,20,.3,9.86,white);b(30.1,146,9.66,20,20,.22,'74777a')
    sign(e,g,'图书馆',30.1,135.97,7.93,4.75,1.14,'494644')
    b(16,124.56,.04,7.4,2.05,.31,'667543')
    e.block(16,124.56,0,7.42,2.08,.56)
    for j in range(14):e.put(bush,(12.42+j*.55,124.56,.34),scale=(.79,1.26,.64),group=g)
    s.loft([(16,124.56,.33,.15,.15),(16,124.56,13.87,.064,.064)],'bfc7c9')
    s.ball((16,124.56,13.93),(.114,)*3,'ddad4c')
    flag=next(i for i,m in enumerate(e.g['meshes']) if m['name']=='五星红旗')
    e.put(flag,(16,124.56,4.96),.23,(1.2,1.2,1.18),g)
    edge(e,g,e.mesh('方一谦纪念大楼',s),0,0,0)

def pavilion(e,x,y,small=False):
    g='EastPark/F1';s=Shape()
    stone='cbc9bc' if not small else 'a94f2c'
    k=.69 if small else 1
    def p(i,r,z):
        t=(i+.5)*pi/4-pi/2
        return (cos(t)*r,sin(t)*r,z)
    def ring(r,z,h,c):
        for i in range(8):
            quad(s,p(i,r,z),p(i+1,r,z),p(i+1,r,z+h),p(i,r,z+h),c)
            s.f.append(tuple(s.vert(q,c) for q in [(0,0,z+h),p(i,r,z+h),p(i+1,r,z+h)]))
    for i in range(4):
        r=3.61-.18*i
        ring(r,.153*i,.153,'aaa9a0')
        for j in range(-6,7):
            w=min(.924*r,(r/.924-abs(j*.46))*.98)
            if w>0:e.block(x,y+j*.46*k,.153*i*k,2*w*k,.47*k,.153*k)
    for i in range(8):
        a=p(i,2.65,.61);q=p(i,2.65,3.93)
        s.tube(a,q,.162,.153,stone,16)
        s.tube(a,p(i,2.65,.97),.235,.212,'b2afa5',12)
        e.block(x+k*a[0],y+k*a[1],0,.32*k,.32*k,4*k)
        for j in [.12,.31,.51]:s.tube(p(i,2.65,3.95-j),p(i+1,2.65,3.95-j),.105,.105,stone)
    if not small:
        ring(2,4.72,.91,'b4b4ad')
        for i in range(8):
            s.tube(p(i,1.73,5.46),p(i,1.73,6.97),.126,.126,ivory,12)
            s.tube(p(i,2,4.9),p(i,2,5.84),.14,.14,'c4c9cb')
            s.tube(p(i,2,5.66),p(i+1,2,5.66),.073,.073,white)
        for i in [-1,1]:
            s.box(i*1.05,-3,.12,.16,1.95,.79,stone)
            s.tube((i*1.05,-3.97,.9),(i*1.05,-2.16,1.31),.125,.125,stone)
            e.block(x+i*1.05,y-3,0,.16,1.95,1.12)
        s.box(0,-2.54,3.04,1.63,.14,.54,'302c21')
        sign(e,g,'亭龍聚',x,y-2.632,3.08,1.41,.43,'f8c572','302c21')
    for r,z,R,h in ([(4.1,3.85,.06,5.64)] if small else [(4.05,3.77,1.79,5.18),(2.86,6.72,.07,8.08)]):
        ring(r*.86,z-.23,.24,stone)
        for i in range(8):
            def point(t,u):
                rad=r*(1-u)+R*u
                a=p(i,rad,0);b=p(i+1,rad,0)
                return (a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t,z+(h-z)*u**1.45+.37*(2*t-1)**6*(1-u)**3)
            for j in range(14):
                for m in range(4):
                    u=m/4;t=j/14
                    a=point(t,u);b=point(t,u+.25)
                    quad(s,a,point(t+1/14,u),point(t+1/14,u+.25),b,tile if small else '737a7a')
                    c='ed9342' if small else 'a4a9a8'
                    s.tube(a,b,.094 if not j else .052,.054,c,6)
                    if not m:s.tube(a,point(t+1/14,0),.073,.073,c,6)
            s.tube(point(0,0),p(i,r+.24,z+.72),.107,.06,c)
        s.loft([(0,0,h-.09,.28,.28),(0,0,h+.23,.14,.14),(0,0,h+.39,.035,.035)],stone)
    e.put(e.mesh('橙瓦小亭' if small else '聚龍亭',s),(x,y,0),scale=(k,k,k),group=g)

def stone(e,bush):
    g='EastPark/F1';s=Shape();rng=Random(186);x=38;y=57
    rings=[(-.07,.02,1.22,.65),(-.08,.43,1.21,.68),(-.02,.95,1.02,.61),(.11,1.32,.79,.49),(.13,1.91,.62,.5),(.12,2.32,.44,.36),(.19,2.46,.16,.2)]
    for i,(dx,z,w,d) in enumerate(rings):
        for j in range(24):
            a=tau*j/24;r=rng.uniform(.91,1.08)
            v=max(-.41,d*sin(a)*r)
            k=s.vert((dx+w*cos(a)*r,v,z),rgb(rng.choice(['c69252','daae68','b78947','deb67d']))*(.78+.14*i))
            if i:
                n=k+1 if j<23 else k-23
                s.quad(k-24,n-24,n,k)
    for i in range(1,23):s.f.append((144,144+i,145+i))
    # Subdivide the rock for a mottled mineral finish. Keep its inscription face flat.
    triangles=s.f;s.f=[]
    for a,b,c in triangles:
        n=9
        for i in range(n+1):
            for j in range(n+1-i):
                w=1-(i+j)/n
                X,Z,Y=[u*w+v*i/n+t*j/n for u,v,t in zip(s.p[a],s.p[b],s.p[c])]
                tint=1+.075*sin(22*X+8*Z+2*sin(17*Z))+.05*cos(59*X-21*Z)+rng.uniform(-.18,.17)
                k=s.vert((X,-Y,Z),(s.col[a]*w+s.col[b]*i/n+s.col[c]*j/n)*tint)
                if i:
                    d=n+2-i
                    s.f.append((k-d,k,k-d+1))
                    if j:s.f.append((k-d,k-1,k))
    edge(e,g,e.mesh('校友题石',s),x,y,0);e.block(x,y,0,2.14,1.06,2.34)
    for t,u,w,h,z in [('龍山人',.12,.535,1.56,.51),('八六届校友赠',-.48,.115,.69,.43),('二〇一六年',-.62,.099,.5,.43)]:
        sign(e,g,t,x+u,y-.424,z,w,h,'aa1723',vertical=True)
    for i in [-1,1]:
        for j in range(6):
            e.put(bush,(x+i*(1.04+.25*j),y+rng.uniform(-.16,.41),.01),j,(.68,.74,.71),g)
def grounds(e,bush):
    g='CampusSite/F1';s=Shape();b=s.box
    def paving(x1,x2,y1,y2,c):
        b((x1+x2)/2,(y1+y2)/2,-.43,x2-x1,y2-y1,.43,c)
        e.block((x1+x2)/2,(y1+y2)/2,-.43,x2-x1,y2-y1,.43)
    paving(-111,65,49,212,'d1c8b9')
    paving(-111,-66,0,49,'cbc3b8')
    def wedge(x,y,u,v,w):
        quad(s,(w,y,0),(x,y,0),(u,v,0),(w,v,0),'d2c9bc')
        quad(s,(x,y,-.43),(u,v,-.43),(u,v,0),(x,y,0),'847566')
        e.block((w+max(x,u))/2,(y+v)/2,-.43,max(x,u)-w,v-y,.43)
    wedge(38,0,65,49,38)
    quad(s,(-111,0,0),(-66,-20.35,0),(-66,0,0),(-111,0,0),'c4bdac')
    e.block(-88.5,-10.175,-.43,45,20.35,.43)
    # Brick perimeter with tiled caps, steps of collision following oblique edges.
    points=[(-61.5,-20.35),(-66,-20.35),(-111,0),(-111,212),(65,212),(65,49),(38,0),(32.5,-20.35)]
    for (x,y),(u,v) in zip(points,points[1:]):
        length=hypot(u-x,v-y);a=atan2(v-y,u-x)
        t=Shape();t.box(0,0,0,length,.27,2.33,'c0ad97')
        t.box(0,0,2.33,length,.55,.13,ivory)
        t.box(0,0,2.46,length,.61,.23,tile)
        n=ceil(length/5)
        for j in range(n):
            t.box(length*(j/n-.5),0,0,.32,.44,2.43,white)
            for i in [-1,1]:t.box(length*((j+.5)/n-.5),.15*i,.4,length/n-.67,.045,1.58,'d8c7ad')
        edge(e,g,e.mesh('沿校围墙',t),(x+u)/2,(y+v)/2,0,a)
        n=ceil(length/.37) if u!=x and v!=y else 1
        for j in range(n):
            r=(j+.5)/n;e.block(x+(u-x)*r,y+(v-y)*r,0,abs(u-x)/n+.28,abs(v-y)/n+.28,2.66)
    # Lawns, road shoulders, and the staggered strips of seating by the straight.
    for x,y,w,d in [(56,94,9,77),(56,170,10,72),(25,182,8,43),(-40,55,24,4),(-6.5,55,33,4),(-105,102,5,30),
                    (-4,208.9,108,3.6),(-90,197,34,23),(-69,72,2,32),(-89,25.9,20,1.8)]:
        b(x,y,.001,w,d,.029,'849851')
    # A paved cut in the tree belt from the main block's west bay.
    b(-25.26,52.34,.002,4.46,13.32,.017,'d1c7b7')
    for k in (-1,1):b(-25.26+k*2.24,52.34,.003,.09,13.32,.024,'908779')
    for k in range(16):b(-25.26,45.88+k*.84,.019,4.43,.014,.003,'a99f91')
    sign(e,'Main/F1','操 场 ↑',-25.26,34.438,3.73,2.08,.51,'fffdf0','276459',font='simhei')
    quad(s,(35,5,.011),(48,28,.011),(35,29,.011),(35,5,.011),'849951')
    b(43,26,.016,6.67,6.23,.019,'d7cbb4')
    b(43,58.2,.005,19,4.4,.018,'d6d0bb')
    for x,y in [(-4,69.7),(-8,122.27)]:
        for j in range(3):
            q=y+(j-1)*.53
            b(x,q,.04,35,.53,.16*(j+1),'cab29a')
            e.block(x,q,.04,35,.53,.16*(j+1))
    # Lighter instances for long tree rows. Preserve the original Kenney silhouettes.
    rng=Random(834)
    crowns=[]
    for col in [['486937','3c6137','557734'],['789342','688b3b','617f31'],['567936','698a37','527233']]:
        t=Shape();t.asset('tree',1,(6.5,6.5,8),(0,0,0),'66503b')
        for j in range(15):
            a=j*2.4;r=2.6 if j<9 else 1.37
            cx=r*cos(a);cy=r*sin(a);cz=5.5+(j>=9)*1.58+rng.uniform(-.63,.61)
            t.tube((0,0,2.83),(cx,cy,cz),.124,.053,'66563f',6)
            tone=rgb(rng.choice(col))*(.83+j*.028)
            t.asset('tree',0,(4.1,4,4),(cx,cy,cz-2.8),tone,a)
            for k in range(6):
                angle=k*2.4+a
                t.asset('tree',0,(1.9,1.8,1.94),(cx+1.24*cos(angle),cy+1.24*sin(angle),cz-1.7+.31*k),tone*(.77+.104*k),angle)
        crowns.append(e.mesh('榕荫',t))
    def tree(x,y,h=1):
        k=h*rng.uniform(.86,1.1)
        b(x,y,.032,1.3,1.3,.017,'82694d')
        for i in [-1,1]:
            b(x+i*.68,y,.03,.07,1.43,.068,'c4b7a3');b(x,y+i*.68,.03,1.32,.07,.068,'c4b7a3')
        e.put(rng.choice(crowns),(x,y,.04),rng.random()*tau,(k,k,k*rng.uniform(.95,1.2)),g)
        e.block(x,y,0,.54*k,.54*k,3.45*k)
    for x in range(-53,33,6):tree(x,54+rng.uniform(-.44,.44),1.21)
    for x in [-32,-26,-20,11.4,28]:tree(x,124.65,.77)
    for k in [-1,1]:
        for j in range(13):
            a=-1.32+j*.22
            if k==-1 and j==7:continue
            tree(-8+k*(23+29*cos(a)),96+29*sin(a),rng.uniform(.67,1.06))
    for y in range(66,208,7):tree(56+rng.uniform(-2,2),y,1.31)
    for y in range(162,205,7):tree(24,y,1.33)
    for j in range(10):tree(-103+j*6,199+rng.uniform(-6,6))
    for j in range(12):tree(-70,2+j*4,.59)
    for j in range(9):tree(38+j*2.89,6+j*5.15,.67)
    for x,y in [(35,60),(41,62),(50,60),(54,54),(57,61),(61,60),(49,39),(37,32)]:tree(x,y,1.1)
    for j in range(29):
        e.put(bush,(36+j*.76,61.2+rng.uniform(-.61,.61),.04),j,(1.22,1.3,1.58),g)
    edge(e,g,e.mesh('园路与绿地',s),0,0,0)

def install(e,bush):
    e.bays={}
    mat=e.material('Ceramic18')
    e.g['materials'][mat]['extras']['tileSize']=[.082,.082]
    grounds(e,bush);sports(e);school(e);residence(e);dining(e);memorial(e,bush)
    pavilion(e,46,57);pavilion(e,43,26,True);stone(e,bush)
