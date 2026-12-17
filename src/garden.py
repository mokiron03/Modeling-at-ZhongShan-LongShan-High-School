"""Procedural courtyard additions. Metres, X east, Y towards main, Z up."""
import json, struct, io
from math import sin,cos,pi,tau,sqrt
from pathlib import Path
from random import Random
import numpy as np
from PIL import Image, ImageFont, ImageDraw
TREES=[(-8.45,9.75,1.05,.6),(8.8,12.3,1.10,1.7),(14.5,6.22,.73,2.48),(-13.2,14.1,.68,-.55)]
V=lambda *x:np.array(x,dtype=float)
def unit(x):return x/max(1e-9,np.linalg.norm(x))
def rgb(color):return (np.array(list(bytes.fromhex(color)))/255.)**2.2 if isinstance(color,str) else np.array(color)
def gl(p):
    x,y,z=p
    return [float(x),float(z),float(-y)]
class Shape:
    def __init__(self):
        self.p=[];self.f=[];self.col=[];self.uv=[]
    def vert(self,p,c):
        self.p.append(gl(p));self.col.append(rgb(c));return len(self.p)-1
    def quad(self,a,b,c,d):self.f.extend([(a,b,c),(a,c,d)])
    def loft(self,rings,c,n=16,fold=0):
        for i,(x,y,z,w,d) in enumerate(rings):
            j=len(self.p)
            for k in range(n):
                a=tau*k/n; q=1+fold*sin(8*a)*(1-i/len(rings))
                self.vert((x+w*q*cos(a),y+d*q*sin(a),z),c)
            if i:
                for k in range(n):
                    a=j+k;b=j+(k+1)%n
                    self.quad(a-n,b-n,b,a)
            if i==0 or i==len(rings)-1:
                for k in range(1,n-1):
                    self.f.append((j,j+k+1,j+k) if not i else (j,j+k,j+k+1))
    def ball(self,p,size,c,n=12):
        x,y,z=p;w,d,h=size
        self.loft([(x,y,z+h*sin(a),w*cos(a),d*cos(a)) for a in np.linspace(-1.56,1.56,n//2+2)],c,n)
    def tube(self,p,q,r,s,c,n=9):
        p=np.array(p);q=np.array(q);axis=unit(q-p)
        u=unit(np.cross(axis,(1,0,0) if abs(axis[0])<.85 else (0,1,0)))
        v=np.cross(axis,u);j=len(self.p)
        for k in range(n):
            a=tau*k/n;t=u*cos(a)+v*sin(a)
            self.vert(p+t*r,c);self.vert(q+t*s,c)
        for k in range(n):
            a=j+k*2;b=j+((k+1)%n)*2
            self.quad(a,b,b+1,a+1)
    def box(self,x,y,z,w,d,h,c):
        pts=[(x+i*w/2,y+j*d/2,z+k*h) for k in (0,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.quad(*(self.vert(pts[i],c) for i in face))
    def asset(self,name,part,scale,offset,color,rot=0):
        p,f=source(name,part);co,si=cos(rot),sin(rot)
        xyz=(p*scale)@np.array([[co,si,0],[-si,co,0],[0,0,1]])+offset
        if name=='tree' and part==1:
            # Fit the stock flared root geometry inside a square tree pit.
            xyz[:,:2]*=(.28+.72*np.clip(xyz[:,2]/2.8,0,1))[:,None]
        self.f.extend(f+len(self.p))
        for pt in xyz:self.vert(pt,rgb(color)*(.72+.4*pt[2]/max(.01,xyz[:,2].max())))
from functools import lru_cache
@lru_cache(None)
def source(name,part):
    d=Path('src/nature_'+name+'.glb').read_bytes()
    n=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+n])
    p=g['meshes'][0]['primitives'][part]
    def data(i,k):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(d,dtype='<f4' if k==3 else '<u2',count=a['count']*k,offset=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    xyz=data(p['attributes']['POSITION'],3)[:,[0,2,1]]*[1,-1,1]
    return xyz,data(p['indices'],1).astype(int)

class Export:
    def __init__(self,g,append):
        self.g=g;self.append=append;self.mat={};self.groups={}
        self.blocks=[];g.setdefault('extras',{})['courtCollision']=self.blocks
    def block(self,x,y,z,w,d,h):
        self.blocks.append([x-w/2,y-d/2,x+w/2,y+d/2,z,z+h])
    def access(self,arr,kind):
        a=np.ascontiguousarray(arr,dtype='<f4' if kind!='SCALAR' else '<u4')
        desc=dict(bufferView=self.append(a.tobytes()),componentType=5126 if kind!='SCALAR' else 5125,count=len(a),type=kind)
        if kind=='VEC3':desc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        self.g['accessors'].append(desc);return len(self.g['accessors'])-1
    def material(self,name,img=None):
        if name in self.mat:return self.mat[name]
        g=self.g;idx=self.mat[name]=len(g['materials'])
        pbr=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=.89)
        m=dict(name=name,doubleSided=True,pbrMetallicRoughness=pbr,extras={'campus':True})
        if img is not None:
            out=io.BytesIO();img.save(out,format='PNG')
            pbr['baseColorTexture']={'index':len(g['textures'])}
            g['textures'].append(dict(source=len(g['images'])))
            g['images'].append(dict(bufferView=self.append(out.getvalue()),mimeType='image/png'))
        g['materials'].append(m)
        return idx
    def mesh(self,name,s,material='Landscape'):
        g=self.g;pos=np.array(s.p);faces=np.array(s.f,dtype=int);norm=np.zeros_like(pos)
        a,b,c=pos[faces].transpose(1,0,2)
        normals=np.cross(b-a,c-a);normals/=np.maximum(1e-10,np.linalg.norm(normals,axis=1))[:,None]
        for k in range(3):np.add.at(norm,faces[:,k],normals)
        norm[np.linalg.norm(norm,axis=1)<1e-8]=[0,1,0]
        norm/=np.linalg.norm(norm,axis=1)[:,None]
        attrs=dict(POSITION=self.access(pos,'VEC3'),NORMAL=self.access(norm,'VEC3'),COLOR_0=self.access(np.clip(s.col,0,1),'VEC3'))
        if s.uv:attrs['TEXCOORD_0']=self.access(s.uv,'VEC2')
        prim=dict(attributes=attrs,material=self.material(material),indices=self.access(faces.flatten(),'SCALAR'),mode=4)
        g['meshes'].append(dict(name=name,primitives=[prim],extras={'decoration':True}))
        return len(g['meshes'])-1
    def put(self,idx,pos=(0,0,0),angle=0,scale=(1,1,1),group='CourtGarden/F1'):
        g=self.g;children=g['scenes'][0]['nodes'];prefix=''
        for part in group.split('/'):
            prefix+='/'+part
            if prefix not in self.groups:
                self.groups[prefix]=len(g['nodes']);children.append(len(g['nodes']));g['nodes'].append(dict(name=part,children=[]))
            children=g['nodes'][self.groups[prefix]]['children']
        children.append(len(g['nodes']))
        g['nodes'].append(dict(name=g['meshes'][idx]['name'],mesh=idx,translation=gl(pos),
           scale=[scale[0],scale[2],scale[1]],rotation=[0,sin(angle/2),0,cos(angle/2)]))

def banners(e):
    # Facing the west elevation from the court, south (smaller Y) is on the left.
    rows=[
      ('West',2,-21.70,9.45,12.1,'天王盖地虎 保底985'),
      ('West',2,-21.70,23.45,12.1,'宝塔镇河妖 至少211'),
      ('West',3,-21.70,9.45,12.1,'星光不负赶路人 时光不负有心人'),
      ('West',3,-21.70,23.45,12.1,'少年自有凌云志 何惧关山千万重'),
      ('East',2,21.70,23.45,12.1,'笔锋所至 皆是心之所向'),
      ('East',2,21.70,9.45,12.1,'十年磨一剑 六月试锋芒'),
      ('East',3,21.70,23.45,12.1,'拼搏改变命运 励志照亮人生'),
      ('East',3,21.70,9.45,12.1,'今日寒窗苦读 明日金榜题名'),
      ('Main',2,-16.28,31.71,10.42,'鼓足干劲 奋战三四五'),
      ('Main',2,16.28,31.71,10.42,'牛转乾坤 笑迎六七八'),
      ('Main',3,-14,31.71,14.9,'知识改变命运 奋斗成就未来'),
      ('Main',3,14,31.71,14.9,'龙山人 向梦想出发 向未来进发'),
      ('Main',3,0,29.08,11.8,'逢考必胜 金榜题名 顶峰相见'),
      ('Main',4,0,29.08,11.8,'鹏程万里 无坚不摧 志在必得')]
    W,H=2048,160
    img=Image.new('RGB',(W,H*len(rows)),'#b5161d')
    draw=ImageDraw.Draw(img)
    font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',108)
    e.g['extras']['banners']=rows
    for i,(site,n,x,y,width,words) in enumerate(rows):
        height=.83;z=.96+3.6*(n-1)+.016
        dy=H*i
        for j in range(H):
            fac=1-.16*(j/H)**2+.04*cos(j*.065)
            draw.line((0,dy+j,W,dy+j),fill=tuple(int(v*fac) for v in (212,27,30)))
        for j in (7,H-8):draw.line((0,dy+j,W,dy+j),fill='#f77a49',width=2)
        weights=[.84 if c==' ' else .67 if c.isdigit() else 1 for c in words]
        unitlen=min((W-100)/sum(weights),W*.090)
        left=(W-unitlen*sum(weights))/2
        for letter,k in zip(words,weights):
            if letter!=' ':
                a,b,c,d=font.getbbox(letter)
                px=left+(unitlen*k-c-a)/2;py=dy+(H-b-d)/2
                draw.text((px+2,py+3),letter,font=font,fill='#951720')
                draw.text((px,py),letter,font=font,fill='#ffe696',stroke_width=1)
            left+=unitlen*k
    e.material('Silk',img)
    for i,(site,n,x,y,width,words) in enumerate(rows):
        s=Shape();angle={'West':pi/2,'East':-pi/2,'Main':0}[site]
        for j in range(65):
            u=j/64;drift=.017*sin(u*13*pi)+.009*cos(u*17*pi)
            for k in (0,1):
                s.vert(((u-.5)*width,drift-.021*(1-k),.83*k-.042*sin(u*pi)),[1,1,1])
                s.uv.append((u,(i*H+4+(1-k)*(H-8))/img.height))
            if j:s.quad(2*j-2,2*j,2*j+1,2*j-1)
        idx=e.mesh(words,s,'Silk')
        e.put(idx,(x,y,.96+3.6*(n-1)+.052),angle,group=site+'/F'+str(n)+'/Banners')

def marble(e):
    s=Shape();white='f4f3ed';shade='e2e4e2'
    # Low tiled plinth, polished cap, white figure with windblown drapery.
    for z,w,h,c in [(0,1.85,.17,'582f35'),(.17,1.69,.81,'943843'),(.98,1.74,.07,'ad5051'),(1.05,1.44,.15,'89313b'),(1.2,1.21,.08,'d2c9c0')]:
        s.box(0,0,z,w,w,h,c)
    for j in range(-4,5):s.box(j*.165,-.848,.17,.006,.005,.81,'c46660')
    s.box(0,-.856,.36,1.21,.04,.47,'c6a374');s.box(0,-.88,.378,1.17,.03,.434,'302932')
    s.loft([(0,0,1.28,.5,.39),(0,0,1.36,.45,.32)],white,24)
    for side in [-1,1]:
        x=.115*side
        s.loft([(x,0,1.36,.087,.105),(x,.018,1.57,.088,.098),(x,.02,1.88,.111,.127),(x,-.015,2.13,.11,.125),(x,0,2.49,.143,.16)],white)
        s.ball((x,-.061,1.403),(.1,.184,.075),white)
    s.loft([(-.08,.04,2.30,.454,.285),(-.068,.046,2.39,.412,.268),(0,.012,2.65,.34,.223),(.028,0,2.88,.284,.202),(.02,.026,3.05,.213,.158),(0,.017,3.18,.251,.18),(-.02,-.012,3.37,.303,.191),(-.03,.009,3.52,.335,.152),(-.03,0,3.59,.112,.125)],white,40,.08)
    s.tube((-.038,0,3.5),(-.019,0,3.76),.132,.102,white,16)
    # Cheek, brow, nose and swept hair, looking up and to the east.
    s.loft([(.057,-.107,3.658,.066,.073),(.04,-.056,3.718,.139,.126),(.025,-.041,3.82,.163,.164),(.024,-.025,3.94,.171,.163),(0,0,4.027,.139,.14),(0,0,4.067,.075,.074)],white,24)
    s.loft([(.081,-.184,3.78,.014,.012),(.085,-.193,3.807,.028,.028),(.079,-.182,3.884,.011,.012)],white)
    for xx,yy in [(.009,-.204),(.136,-.164)]:
        s.ball((xx,yy,3.85),(.032,.011,.011),'d6d5d0')
        s.ball((xx,yy+.003,3.88),(.037,.009,.009),white)
    s.ball((.076,-.184,3.749),(.034,.011,.009),'dfdeda')
    s.ball((-.122,-.06,3.795),(.035,.032,.05),white)
    s.ball((-.021,-.039,3.998),(.192,.189,.105),shade,18)
    s.ball((-.046,.05,3.92),(.217,.191,.207),shade,18)
    s.ball((-.182,.123,3.837),(.151,.155,.136),shade)
    for j in range(5):
        s.tube((-.12,.115,3.91-j*.026),(-.44-j*.018,.12,3.8-j*.034),.059,.012,shade)
    for path in [[(-.282,0,3.48,.104),(-.34,-.035,3.08,.082),(-.42,-.158,2.77,.052),(-.455,-.15,2.693,.059)],
                 [(.237,.0,3.47,.108),(.552,-.07,3.316,.088),(.64,-.098,3.377,.082),(.374,-.148,3.584,.05),(.27,-.112,3.588,.05)]]:
        for p,q in zip(path,path[1:]):
            s.tube(p[:3],q[:3],p[3],q[3],white,12)
        for x,y,z,r in path:s.ball((x,y,z),(r,r,r),white)
    s.loft([(-.329,.07,2.257,.24,.204),(-.426,.015,2.407,.212,.241),(-.47,-.074,2.57,.159,.202),(-.46,-.123,2.71,.076,.071)],white,24,.095)
    for n in (0,1):
        prev=None
        for a in np.linspace(-pi/2,pi*1.4,29):
            point=(.22+(.39-.09*n)*cos(a),.18+.09*n,1.68+.29*n+.34*sin(a))
            if prev is not None:s.tube(prev,point,.019,.019,white)
            prev=point
    e.put(e.mesh('白石人像与红石基座',s),(0,10,0))
    e.block(0,10,0,1.76,1.76,1.28);e.block(0,10,1.28,.76,.56,2.86)

def leafmap(e):
    # Alpha-cut sprigs for the edges of the downloaded low-poly crowns.
    img=Image.new('RGBA',(256,256),(210,230,166,0));draw=ImageDraw.Draw(img)
    r=Random(75)
    for j in range(12):
        a=j*2.4;ux,uy=cos(a),sin(a)
        length=r.uniform(70,115)
        draw.line((128,128,128+length*ux,128+length*uy),fill=(137,168,108,255),width=2)
        for k in range(12):
            t=.24+.7*k/12
            a1=a+(-1 if k%2 else 1)*r.uniform(.55,1.38)
            x,y=128+ux*length*t,128+uy*length*t
            dx,dy=cos(a1),sin(a1);w=r.uniform(5,10);l=r.uniform(17,29)
            col=r.randint(175,255)
            draw.polygon([(x,y),(x+dx*l*.43-dy*w,y+dy*l*.43+dx*w),(x+dx*l,y+dy*l),(x+dx*l*.53+dy*w,y+dy*l*.53-dx*w)],fill=(col,min(col+16,255),col-12,255))
    id=e.material('Sprigs',img)
    e.g['materials'][id].update(alphaMode='MASK',alphaCutoff=.39)

def plants(e):
    leafmap(e)
    rnd=Random(177);U=rnd.uniform
    def green(palette):return rgb(rnd.choice(palette))*U(.77,1.13)
    def shrub(name,colors):
        s=Shape()
        s.asset('bush',0,(1.25,1.25,1.56),(0,0,.015),green(colors))
        for j in range(7):
            a=tau*j/7
            s.asset('bush',0,(.76,.76,U(.8,1.34)),(.281*cos(a),.281*sin(a),.014),green(colors),a)
        return e.mesh(name,s)
    tones=['487632','648d32','699334','86a742','4b7738']
    bush=shrub('Kenney | clipped shrub',tones)
    # Repurpose Kenney oak's crown and branching trunk, layering smaller
    # leaf masses on the convex canopy to avoid a plain polyhedral outline.
    def tree(palette,low=False):
        s=Shape();fol=Shape()
        s.asset('tree',1,(7,7,8.65 if low else 11.86),(0,0,0),'65503d')
        if low:s.asset('tree',0,(12,11.5,10.6),(0,0,-3.36),green(palette)*.65)
        else:s.asset('tree',0,(7.5,6.4,6.6),(0,0,1.9),green(palette)*.75)
        count=76 if low else 40
        for j in range(count):
            a=j*2.4;t=1-2*(j+.5)/count;r=sqrt(1-t*t)
            d=V(cos(a)*r,sin(a)*r,t)
            if low:
                center=V(0,0,5.66)+d*V(3.68,3.59,3.04)
                if t<-.4:center[:2]*=1.20
                scale=U(3.6,4.87)
            else:
                center=V(.42,0,7.67)+d*V(3.92,3.39,2.51)*U(.73,1.13)
                scale=U(2.57,3.71)
                fork=V(.2,0,4.32)+V(d[0],d[1],.5)*1.5
                s.tube((0,0,3.2),fork,.14,.078,'61523c')
                s.tube(fork,center,.086,.03,'635339')
            col=green(palette)*(.91+.4*t)
            s.asset('tree',0,(scale,scale,.82*scale),center-V(0,0,.705*scale),col,a)
            # Smaller sprays on the silhouette.
            for k in range(3):
                u=unit(d+V(U(-1,1),U(-1,1),U(-1,1)))
                off=center+u*(scale*.253)-V(0,0,.19)
                s.asset('bush',0,(1.58,1.58,1.42),off,col*U(.8,1.32),a+k)
            for k in range(8):
                ray=unit(d+.95*V(U(-1,1),U(-1,1),U(-1,1)))
                centre=center+ray*scale*.315
                normal=unit(ray+.55*V(U(-1,1),U(-1,1),U(-1,1)))
                u=unit(np.cross(normal,V(0,1,0)));v=np.cross(normal,u)
                extent=U(.62,1.04)
                tint=col*U(1.24,1.97)
                base=len(fol.p)
                for xx,yy in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                    fol.vert(centre+extent*(u*xx+v*yy),tint)
                    fol.uv.append(((xx+1)/2,(1-yy)/2))
                fol.quad(base,base+1,base+2,base+3)
        return e.mesh('Kenney | spreading oak',s),e.mesh('Crown tips',fol,'Sprigs')
    dark=tree(['3f6133','355432','516831','566f3c','386038'],True)
    light=tree(['839844','70843a','83983c','647f31','92a746'])
    def plant(idx,x,y,k,ang):
        for mesh in idx:e.put(mesh,(x,y,.014),ang,(k,k,k))
        e.block(x,y,0,.79*k,.79*k,4.1*k)
    ground=Shape()
    for idx,(x,y,k,ang) in zip([dark,light,dark,light],TREES):
        plant(idx,x,y,k,ang)
        # Stone square, soil at paving level and a sparse scatter of dry leaves.
        size=1.44*k
        ground.box(x,y,0,size,size,.018,'69513e')
        for sign in (-1,1):
            ground.box(x+sign*(size/2+.032),y,0,.064,size+.12,.032,'ada698')
            ground.box(x,y+sign*(size/2+.032),0,size,.064,.032,'ada698')
        for j in range(136):
            a=U(0,tau);d=U(.48,3.7)*k;l=U(.045,.12)
            p=V(x+cos(a)*d,y+sin(a)*d,U(.021,.028))
            u=V(cos(j),sin(j),0)*l;v=V(-sin(j),cos(j),.18)*l*.4
            col=rnd.choice(['947342','ba8e43','bb9b5d','8c7a46','c5ac63'])
            ground.quad(*(ground.vert(o,col) for o in [p-u,p-v,p+u,p+v]))
    e.put(e.mesh('Square tree pits and leaf litter',ground))
    # Palm crown with arched midribs and individual pinnae.
    palm=Shape()
    palm.loft([(0,0,0,.31,.31),(0,0,.5,.245,.245),(.06,0,6,.165,.165),(.16,0,11.60,.2,.2),(.16,0,12.42,.245,.245),(.16,0,12.85,.11,.11)],'8a7960',12)
    for j in range(26):
        z=.4+j*.445;x=.013*z
        r=.18+.06*abs(z-6)/6
        palm.tube((x,0,z),(x,0,z+.038),r,r-.01,'756d52')
    for j in range(19):
        a=j*2.4;u=V(cos(a),sin(a),0);v=V(-sin(a),cos(a),0);up=V(0,0,1)
        rise=1.4+3.95*j/18;reach=U(2.62,3.56)*(1-.40*(j/18)**4)
        col=green(['386733','3e762c','51863b','315e32','709b45'])
        def leaf(t):return V(.16,0,12.3)+u*reach*t+up*(rise*t-3.02*t*t)+v*.31*t*t
        for i in range(7):palm.tube(leaf(i/7),leaf((i+1)/7),.037-.004*i,.033-.004*i,'75924b',5)
        for sign in (-1,1):
            for k in range(21):
                t=.11+k*.041
                h=.58*sin(t*pi)**.60*U(.84,1.14)
                p=leaf(t);q=p+(sign*v+.72*u-up*(.54+t*.72))*h
                col1=col*U(.7,1.2)
                offset=.07*u
                palm.quad(*(palm.vert(pt,col1) for pt in [p,leaf(t+.043),q+offset,q]))
    palm_id=e.mesh('Phoenix | palm',palm)
    s=Shape()
    for sign in (-1,1):
        x=14.82*sign
        for j,(z,r,c) in enumerate([(.015,1.26,'d3c9b1'),(.215,1.13,'75943d')]):
            # Capsule beds with a raised stone edge.
            y=27.83
            for k in range(42):
                a=tau*k/42;xx=x+(2.23 if cos(a)>=0 else -2.23)+r*cos(a)
                for dz in [0,.207 if j==0 else .02]:s.vert((xx,y+r*sin(a),z+dz),c)
            base=len(s.p)-84
            for k in range(42):
                i=base+2*k;l=base+2*((k+1)%42)
                s.quad(i,l,l+1,i+1)
                if k>0 and k<41:s.f.append((base+1,i+1,l+1))
        for k in [-1,1]:
            h=1.13 if k==sign else .889
            e.put(palm_id,(x+k*1.98,27.82,.22),U(-2,2),(1,1,h))
            e.block(x+k*1.98,27.82,.2,.5,.5,11.7*h)
        for j in range(2):
            plant(dark,sign*11.63,29.58+1.37*j,.30,U(-2,2))
        # Hedges behind the path, with breaks at both sets of steps.
        for yy in [5.0+i*.61 for i in range(42)]:
            if min(abs(yy-a) for a in (10.1,11.85,23.99,24.0))<1.67:continue
            e.put(bush,(sign*20.84,yy,.01),U(0,6),(1,1,1.41))
            e.block(sign*20.84,yy,0,.80,.59,.61)
        for j in range(12):
            e.put(bush,(sign*(12.2+.75*j),30.91,.03),U(0,6),(.98,.96,1.48))
        for j in range(7):
            e.put(bush,(sign*(4.83+.64*j),.46,.02),U(0,6),(.84,.84,1.04))
    e.put(e.mesh('Palm beds',s))
    # Repeated pots flank the walkable strip of the west terrace.
    pot=Shape()
    pot.loft([(0,0,0,.216,.216),(0,0,.43,.345,.345),(0,0,.46,.37,.37),(0,0,.53,.37,.37)],'493f38')
    pot.asset('tree',0,(1.56,1.45,1.57),[0,0,-.29],'528533')
    for j in range(8):
        a=j*tau/8
        pot.asset('bush',0,(.92,.92,1.28),[.31*cos(a),.31*sin(a),.75],green(tones),a)
    potid=e.mesh('Topiary',pot)
    for x in [-22.64,-31.69]:
        for i in range(10):
            y=5.9+2.69*i
            if x==-22.64 and i==4:y=4.06
            e.put(potid,(x,y,11.76),U(0,6),(.91,.91,U(.86,1.12)),group='West/Roof4/Garden')
            e.block(x,y,11.76,.67,.67,1.22)
    # Five lobes of the central planting, clipped around the stone pedestal.
    bed=Shape()
    for i in range(90):
        a=tau*i/90;rad=3.02+.29*cos(5*a-pi/2)
        for z in [.006,.29]:bed.vert((cos(a)*rad,sin(a)*rad,z),'8e3031')
    for i in range(90):
        k=i*2;j=(k+2)%180;bed.quad(k,j,j+1,k+1)
        if i and i<89:bed.f.append((1,k+1,j+1))
    e.put(e.mesh('Flower island',bed),(0,10,0))
    for r,count in [(1.44,16),(1.97,23),(2.50,29)]:
        for i in range(count):
            a=tau*i/count;rad=r+.28*cos(5*a-pi/2)
            x=rad*cos(a);y=10+rad*sin(a)
            e.put(bush,(x,y,.27),U(0,tau),(1.12,1.12,U(1.13,1.26)))
            if r>2.4:e.block(x,y,0,.93,.93,.87)
    petals=Shape()
    for j in range(16):
        a=U(0,tau);r=U(1.4,2.7)+.24*cos(a*5+.44);x=r*cos(a);y=10+r*sin(a)
        for i in range(4):petals.ball((x+U(-.075,.075),y+U(-.075,.075),U(.81,.92)),(.044,.044,.052),rnd.choice(['e8672c','f58839','c83921']),6)
    e.put(e.mesh('Ixora',petals))

    from west_garden import install
    install(e,(light,dark),bush)
    from gate import install as entrance
    entrance(e,light,dark,bush,palm_id)
    from expansion import install as expand
    expand(e,bush)

def national_flag(e):
    from math import atan2
    x,y,z=0,27.8,4.56
    pole=Shape()
    for a,b,r,t,c in [(0,.14,.33,.33,'b6ada0'),(.14,.28,.23,.17,'c2c6c7'),(.28,7.54,.076,.042,'c7d0d5')]:
        pole.loft([(0,0,a,r,r),(0,0,b,t,t)],c,24)
    pole.ball((0,0,7.59),(.094,)*3,'e3b352')
    e.put(e.mesh('旗杆',pole),(x,y,z),group='Flag/F2')
    e.block(x,y,z,.22,.22,7.68)
    img=Image.new('RGB',(1500,1000),'#ed1019')
    pen=ImageDraw.Draw(img)
    for cx,cy in [(5,5),(10,2),(12,4),(12,7),(10,9)]:
        a,r=(-pi/2,3) if cx==5 else (atan2(5-cy,5-cx),1)
        pen.polygon([(50*(cx+cos(a+i*pi/5)*r*d),50*(cy+sin(a+i*pi/5)*r*d))
                     for i,d in enumerate([1,.381966]*5)],fill='#ffde00')
    e.material('NationalFlag',img.resize((900,600),Image.Resampling.LANCZOS))
    cloth=Shape()
    for j in range(25):
        v=j/24
        for i in range(61):
            u=i/60
            wave=sin(9*u-1.8*v)+.29*sin(16*u+3*v)
            cloth.vert((.045+2.27*u,.19*u**.75*wave,7.42-1.6*v+u*(.14*sin(7*u+1.4*v)-.085)),'ffffff')
            cloth.uv.append((u,v))
            k=j*61+i
            if i and j:cloth.quad(k-62,k-1,k,k-61)
    e.put(e.mesh('五星红旗',cloth,'NationalFlag'),(x,y,z),group='Flag/F2')

def decorate(g,append):
    e=Export(g,append)
    banners(e);marble(e);national_flag(e);plants(e)
    from classroom import install
    install(e)
    from terrace import install as students
    students(e)
