"""Recessed stage and covered spectator gallery for the 2021 sports festival."""
from math import pi, sin, cos
from random import Random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from garden import Shape

def placard(e, name, img, x, y, z, width, height):
    g='Memorial/F1'
    s=Shape()
    s.quad(*(s.vert((u*width,0,v*height),'ffffff') for u,v in [(-.5,0),(.5,0),(.5,1),(-.5,1)]))
    s.uv=[(0,1),(1,1),(1,0),(0,0)]
    e.material(name,img)
    e.put(e.mesh(name,s,name),(x,y,z),group=g)

def festival(e):
    slogan='激情拼搏燃青春 奋进超越逐梦想'
    for led in (True,False):
        line=slogan+'——中山市龙山中学2021年体育'+('节' if led else '文化节暨学生运动会')
        e.g['extras'].setdefault('sportsFestival',[]).append(line)
        W,H=4096,134 if led else 177
        img=Image.new('RGB',(W,H),'#100e15' if led else '#b52424')
        face=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf',106)
        label=Image.new('L',(round(face.getlength(line))+14,132))
        ImageDraw.Draw(label).text((label.width/2,66),line,255,font=face,anchor='mm',stroke_width=0 if led else 2)
        mask=Image.new('L',img.size)
        pad=335 if led else 81
        mask.paste(label.resize((W-pad*2,H-8),Image.Resampling.LANCZOS),(pad,4))
        if led:
            img.paste('#fb1712',mask=mask.filter(ImageFilter.GaussianBlur(7)))
            img.paste('#ff473c',mask=mask)
            placard(e,'SportsLED',img,2,142.51,8.24,22.35,.73)
        else:
            img.paste('#ffda89',mask=mask)
            for j in [4,8,H-9,H-5]:ImageDraw.Draw(img).line((0,j,W,j),'#d65b42',2)
            placard(e,'体育文化节横幅',img,2,136.84,2.75,19.33,.86)

def masonry(e):
    # Neighbouring stones share cut planes. Inset each piece for dark mortar.
    rng=Random(249);W,H=3072,386
    img=Image.new('RGB',(W,H),'#554639')
    d=ImageDraw.Draw(img)
    seeds=[(i*111+rng.uniform(-42,42),j*84+rng.uniform(-33,33)) for i in range(29) for j in range(6)]
    for x,y in seeds:
        poly=[(x-130,y-130),(x+130,y-130),(x+130,y+130),(x-130,y+130)]
        for a,b in seeds:
            dx,dy=a-x,b-y
            if (dx==0 and dy==0) or abs(dx)>260 or abs(dy)>260:continue
            def dist(p):return (p[0]-(a+x)/2)*dx+(p[1]-(b+y)/2)*dy
            result=[]
            for u,v in zip(poly,poly[1:]+poly[:1]):
                q,r=dist(u),dist(v)
                if q<=0:result.append(u)
                if (q<=0)!=(r<=0):
                    result.append(tuple(u[k]+(v[k]-u[k])*q/(q-r) for k in (0,1)))
            poly=result
        def inset(t):return [(x+(a-x)*t,y+(b-y)*t) for a,b in poly]
        light=rng.randrange(130,195)
        d.polygon(inset(.94),(light+20,light+10,light+3))
        d.polygon(inset(.86),(light,light-16,light-25))
    for i in range(45000):
        u=rng.randrange(W);v=rng.randrange(H)
        level=rng.choice([.85,1.14])
        d.line((u,v,u+2,v+1),tuple(int(level*c) for c in img.getpixel((u,v))),2)
    placard(e,'主席台石墙',img,2,136.987,.04,19.4,2.43)

def entrance(e,s,block,sign,quad,white):
    b=s.box;g='Memorial/F1'
    # Bent arch ribs merge into a low pitched crown instead of a continuous oval.
    for direction in (-1,1):
        points=[]
        for j in range(33):
            t=j*pi/64
            points.append((2+direction*(9.5+5.45*cos(t)),.08+9.85*sin(t)))
        points.extend([(2+direction*.65,12.14),(2,12.21)])
        for y,span in [(135.68,.73),(139.24,.41),(142.98,.42)]:
            for (x,z),(u,v) in zip(points,points[1:]):
                top=lambda k:13.39-3.05*abs(k-2)/15.11
                for q in [y,y+span]:
                    quad(s,(x,q,z),(u,q,v),(u,q,top(u)),(x,q,top(x)),white)
                quad(s,(x,y,z),(u,y,v),(u,y+span,v),(x,y+span,z),'dfded6')
        quad(s,(2,135.7,13.12),(2+15.11*direction,135.7,10.07),
             (2+15.11*direction,144,10.07),(2,144,13.12),'ece9df')
        # Clerestory under the ridge, including the structural uprights.
        quad(s,(2,143.61,9.8),(2+direction*10,143.61,9.8),
             (2+direction*10,143.61,10.12),(2,143.61,12.43),'273236')
        for i in range(8):
            u=1.26*i
            b(2+direction*u,143.55,9.8,.082,.12,2.65-.227*u,'4e5d61')
        for j in range(5):
            x=2+direction*(1.2+j*2.68)
            b(x,139.76,12.92-.202*abs(x-2),.091,8,.23,'e9e6db')
    # Gallery above the plinth and recessed doors behind its guard rail.
    block(2,146.52,0,19.4,7.04,5.43,'eeeae1')
    block(2,150,0,29,.24,13.98,white)
    b(2,143.81,9.63,28,.29,4.37,white)
    b(2,143.05,8.87,24.55,.56,1.36,white)
    b(2,142.77,8.18,22.5,.48,.86,'171519')
    sign(e,g,'体育馆',2,142.756,8.99,5.53,1.15,'2c201d')
    festival(e)
    for i in range(-3,4):
        x=2+3.24*i
        b(x,149.813,5.46,3,.16,3.09,'253236')
        for k in (-1,0,1):b(x+1.45*k,149.694,5.46,.057,.099,3.12,'929998')
        b(x,149.692,7.82,3,.092,.075,'898f8c')
        for k in (-1,1):b(x+.134*k,149.64,6.36,.048,.069,.48,'c5c0ba')
    for u in (-7.47,-2.49,2.49,7.47):
        s.loft([(2+u,143.16,5.43,.237,.237),(2+u,143.16,8.93,.237,.237)],white,22)
        b(2+u,143.2,10.15,.31,.34,2.32-.231*abs(u),'d2d0c7')
        e.block(2+u,143.16,5.43,.46,.46,3.5)
    for z in (5.53,6.29,6.43):b(2,142.98,z,19.4,.076,.052,'d5d6d1')
    for j in range(136):
        b(-7.68+19.36*j/135,142.98,5.43,.043 if j%9==0 else .024,.042,1,'d2d7d4')
    e.block(2,142.98,5.43,19.4,.069,1.05)
    block(2,140,0,19.4,6,2.47,'a48e78')
    block(2,140,2.47,19.45,6.04,.18,'d4cfc3')
    masonry(e)
    for i in (-1,1):
        # Two flights with a level opening onto the podium between them.
        x=2+11.75*i
        for y,z,n,height in [(135.84,0,15,2.65),(141.89,2.65,16,2.78)]:
            for j in range(n):
                q=y+.3*j;h=z+(j+1)*height/n
                block(x,q+.15,0,4.1,.30,h,'c6c6ac')
                b(x,q,h-.034,4.09,.04,.036,'e1dfc8')
            for k in (-1,1):
                a=x+1.88*k
                for j in range(6):
                    v=j/5
                    b(a,y+.11+(n-1)*.3*v,z+height*(1+(n-1)*v)/n,.045,.046,.91,'494b44')
                s.tube((a,y+.11,z+.91+height/n),(a,y+.11+(n-1)*.3,z+height+.91),.039,.039,'353b39',10)
        block(x,141.115,0,4.1,1.55,2.65,'d4d2c4')
        block(x,148.345,0,4.1,3.31,5.43,'d4d2c4')
        for j in range(8):
            q=141.98+.49*j
            s.ball((x-i*1.71,q,3.09+.28*j),(.23,.34,.31),'395236',8)
        b(2+14.07*i,139.85,5.31,.44,.62,.92,'353837')
    b(2,136.87,2.75,19.33,.046,.86,'962322')
    for j in range(22):b(-7.65+j*.92,136.985,2.63,.04,.044,1.04,'898e86')
    b(2,136.97,3.65,19.43,.061,.055,'ccc8bf')
    e.block(2,136.93,2.65,19.45,.12,1.05)
    for color,y,dz in [('50382a',136.947,-.034),('ffdc80',136.927,0)]:
        sign(e,g,'生 命 在 于 运 动',2,y,.66+dz,15.96,1.61,color,name='石墙题字'+color)
