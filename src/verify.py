"""Verify the exported GLB, not just layout metadata. Axis-aligned bounds probes, metres."""
import json,struct,math
from pathlib import Path
import numpy as np
import os
os.chdir(Path(__file__).resolve().parent.parent)
from build import IA,IB,IV,AW,EAST_END,EAST_BACK,WX,BAY,OF_LEFT,OF_FRONT,OF_REAR,PAIRS,ELBOW,RETURN,C,H,Z,MC,WBREAK,zf,MID,J,WX0,LAB_N,SW,E,OFF_N,BANDS,OE,OW,LAB_EDGE,LAB_START,HALL_Z,SIDE_END,PORT_IN,PORT_END,PASS_FRONT
p=Path('Longshan.glb').read_bytes()
sig,ver,size,jslen=struct.unpack_from('<4sIII',p)
assert sig==b'glTF' and ver==2 and size==len(p)
g=json.loads(p[20:20+jslen]);nodes=g['nodes']; bounds=[]; tags=[]
def rec(i,path):
 n=nodes[i]
 if 'mesh' in n:
    if g['meshes'][n['mesh']].get('extras',{}).get('decoration'):return
    prim=g['meshes'][n['mesh']]['primitives'][0]
    a=g['accessors'][prim['attributes']['POSITION']]
    x,y,z,w=n.get('rotation',[0,0,0,1])
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    R=np.array([[1,0,0],[0,0,-1],[0,1,0]]) @ R @ np.diag(n.get('scale',[1]*3))
    t=n.get('translation',[0]*3)
    center=R@((np.array(a['min'])+a['max'])/2)+[t[0],-t[2],t[1]]
    size=np.abs(R)@((np.array(a['max'])-a['min'])/2)
    bounds.append([center-size,center+size])
    tags.append(path+n['name'])
 else:
    assert not set(n).intersection(['matrix','scale','rotation','translation'])
    for j in n['children']:rec(j,path+n['name']+'/')
for i in g['scenes'][0]['nodes']:rec(i,'')
B=np.array(bounds)
assert np.isfinite(B).all()
labels=json.loads(Path('src/layout.json').read_text(encoding='utf8'))['labels']
print('GLB nodes',len(nodes),'mesh instances',len(B))
tests=0
def probe(x,y,n,w=.26):
 global tests
 z=zf(n)
 hit=np.where(((B[:,1,:]>[x-w,y-w,z+.06])&(B[:,0,:]<[x+w,y+w,z+1.98])).all(axis=1))[0]
 assert not len(hit), (x,y,n,[tags[i] for i in hit])
 support=np.where(((B[:,1,:]>[x-.02,y-.02,z-.045])&(B[:,0,:]<[x+.02,y+.02,z+.025])).all(axis=1))[0]
 assert len(support)>0,('floor gap',x,y,n)
 tests+=1
for n in range(1,6):
 lay=[q for q in labels if q[3]==n]
 rooms=[q for q in lay if q[4]=='room']
 assert len(rooms)==(9 if n<4 else 3 if n==4 else 1)
 if n<4:
    assert len([q for q in lay if q[4]=='stair'])==6
 if n<=4:
    assert len([q for q in lay if q[4]=='wc'])==(0 if n==1 else 2)
    assert len([q for q in lay if q[4]=='passage'])==int(n==1)
 for name,x,y,_,kind in lay:
    if kind=='room':
        probe(x-.55 if name=='主中' and n>=4 else x,y,n,1.82)
        if name.startswith('主'):
            k=MID if name=='主中' else (22-MC/2-SW)/2
            for sign in [-1,1]:probe(x+sign*(k-1.01),32+C,n,.36)
        else:
            for sign in [-1,1]:probe(math.copysign(22+C,x),y+sign*((WBREAK[int(name[1])]-WBREAK[int(name[1])-1])/2-1.01),n,.36)
    if kind=='wc':probe(x,32+C,n,.36)
 for x in np.arange(-58 if n<5 else E+.55,5,.12):probe(x,33.16,n)
 for x in np.arange(5,29 if n<4 else EAST_END-.46,.12):probe(x,33.16,n)
 for x in np.arange(-5.1,5.1,.12):probe(x,31.16,n)
 for s in [-1,1]:
    for y in np.arange(31.15,33.18,.12):probe(5.1*s,y,n)
    if n==5 or (n==4 and s==1):continue
    for y in np.arange(.55 if s==1 else -1.5,33.26,.12):probe(s*23.14,y,n)
 print('Floor',n,':',len(rooms),'classrooms. Door, room, corridor sample points OK')
print('Total axis-aligned box probes:',tests)

# One unbroken East roof over the third-floor stair and the full wing.
east=[i for i,t in enumerate(tags) if t.startswith('East/Roof4/roofgray_')]
assert len(east)==1
assert np.allclose(B[east[0]],[[22,0,zf(4)-.22],[32.5,43.5,zf(4)]],atol=.0001)
assert not any(label[0]=='梯3' and label[3]>3 for label in labels)
for x in np.arange(22.5,32,.4):
 for y in np.arange(30,43,.4):probe(x,y,4,.18)
print('Continuous East roof, no fourth-floor stair or cross rail')
# Terrace limits checked in world coordinates against the exported fifth-floor slab.
decks=[i for i,t in enumerate(tags) if t.startswith('Main/F5/floor_')]
assert len(decks)==1
i=decks[0]
assert np.allclose(B[i], [[E,29.45,zf(5)-.22],[EAST_END,EAST_BACK,zf(5)]],atol=.0001)
print('Main shared floor and terraces at', round(B[i,1,2],3), 'm; west wing terrace at', round(zf(4),3),'m')
for x in [-19,-16,-12,12,16,19]:probe(x,39.5,5)
print('Deck and central classroom on the same surface.')

layout=json.loads(Path('src/layout.json').read_text(encoding='utf8'))
for code,top in zip('1234567',[LAB_N+1,4,3,3,4,4,5]):
 flights=[(n,x,y) for key,n,(x,y) in layout['stairs'] if key==code]
 assert [item[0] for item in flights]==list(range(4 if code=='7' else 1,top)), (code,flights)
 for n,x,y in flights:
    if code in '156':
        assert np.isclose(x,{'1':WX0,'5':-MID-SW/2,'6':MID+SW/2}[code])
        probe(x+(-.62 if code=='6' else .62),y-.42,n+1)
for n in [5,6,7]:
 for x in np.arange(-40,WX0+.56,.12):probe(x,33.16,n)
for n in [4,5,6,7]:
 windows=[i for i,name in enumerate(tags) if name.startswith('Link/F'+str(n)+'/glass_') and abs(B[i,:,1].mean()-32)<.20 and B[i,:,0].mean()<J]
 assert len(windows)==1,(n,windows)
 assert np.isclose(B[windows[0],:,0].mean(),WX0)
print('Link stairs, rooftop access, shared window axis and central stair landings OK.')
def data(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 return np.frombuffer(p, dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']], offset=28+jslen+v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*(3 if a['type']=='VEC3' else 1))
node=next(n for n in nodes if n.get('name')==tags[decks[0]].split('/')[-1])
prim=g['meshes'][node['mesh']]['primitives'][0]
xyz=data(prim['attributes']['POSITION']).reshape(-1,3)
tri=xyz[data(prim['indices']).reshape(-1,3)]
top=tri[np.isclose(tri[:,:,1],xyz[:,1].max()).all(axis=1)]
area=np.abs(np.cross(top[:,1]-top[:,0],top[:,2]-top[:,0])[:,1]).sum()/2
expected=(EAST_END-E)*(EAST_BACK-32)+MC*2.55-(IB-IA-2*AW)*4.35
assert abs(area-expected)<.001,(area,expected)
print('Verified top surface of main F5 incl terraces, one rear internal stair opening:',area,'m2')

assert OFF_N==LAB_N==6
# Exercise office-to-lab and office-to-west circulation across both joints.
for n in range(1,7):
 for y in np.arange(-2,33.21,.21):probe(-51.18,y,n,.46)
 for x in np.arange(-51.18,-23,.21):probe(x,-2,n,.46)
 for x in np.arange(-51.18,WX0,.21):probe(x,33.16,n,.46)
 for x,y in [(-51.3,-2),(-49.2,-6),(-45,-10)]:probe(x,y,n,.55)
 if n<=4:
    for y in np.arange(-2,33.21,.21):probe(-23.2,y,n,.46)
# All three sections share a common roof plane where they touch.
for y in np.arange(-2,33.21,.21):probe(-50.95,y,7,.32)
for x in np.arange(-50.95,-23,.21):probe(x,-2,7,.32)
for root in ['Office','Lab','Link']:
 slabs=[k for k,name in enumerate(tags) if name.startswith(root+'/Roof7/roofgray_')]
 assert slabs and all(abs(B[k,1,2]-zf(7))<1e-4 for k in slabs)
 print(root,'roof at',round(zf(7),2),'m')
# Mesh area and the actual outline corners of every office plate.
for n in range(1,8):
 prefix='Office/'+('F%d/floor_'%n if n<7 else 'Roof7/roofgray_')
 tag,=[t for t in tags if t.startswith(prefix)]
 node=next(n for n in nodes if n.get('name')==tag.split('/')[-1])
 pr=g['meshes'][node['mesh']]['primitives'][0]
 pts=data(pr['attributes']['POSITION']).reshape(-1,3)
 tris=pts[data(pr['indices']).reshape(-1,3)]
 up=tris[np.isclose(tris[:,:,1],pts[:,1].max()).all(axis=1)]
 top_area=np.abs(np.cross(up[:,1]-up[:,0],up[:,2]-up[:,0])[:,1]).sum()/2
 expected=sum((OE-x)*((BANDS[j+1][1] if j<2 else 0)-y) for j,(x,y) in enumerate(BANDS))+(LAB_EDGE-OW)*LAB_START
 assert abs(top_area-expected)<.001
 for x,y in BANDS:
    assert np.any(np.isclose(pts[:,0],x)&np.isclose(pts[:,2],-y))
print('Six stepped storeys and stepped roof OK. Passage checks incl both intersections OK.',tests,'probes.')

# Test the two staggered paths at their actual tread and landing heights.
def walk(x,y,h,r=.30):
 global tests
 floor=np.flatnonzero((B[:,0,0]<=x+.001)&(B[:,1,0]>=x-.001)&(B[:,0,1]<=y+.001)&(B[:,1,1]>=y-.001)&(abs(B[:,1,2]-h)<.007))
 assert len(floor), ('support',x,y,h)
 hits=np.flatnonzero(((B[:,1,:]>[x-r,y-r,h+.19])&(B[:,0,:]<[x+r,y+r,h+2.08])).all(axis=1))
 assert not len(hits),(x,y,h,[tags[i] for i in hits])
 tests+=1
for s in (-1,1):
 turn=s*19.45
 for x in np.arange(.05,7.36,.08):walk(s*x,-5.3,HALL_Z,.35)
 for y in np.arange(-8.67,-.63,.08):walk(s*7.32,y,HALL_Z,.34)
 for x in np.arange(7.32,19.5,.08):walk(s*x,-2.415,HALL_Z,.36)
 for y in np.arange(-3.51,-.98,.08):walk(turn,y,HALL_Z,.30)
 walk(turn,-.81,(Z+HALL_Z)/2)
 for y in np.arange(-.63,1.84,.08):walk(turn,y,Z)
 for x in np.arange(19.45,23.45,.08):walk(s*x,1.80,Z,.39)
 for y in np.arange(1.80,PORT_END,.08):walk(s*20.1,y,Z)
 for k in range(6):walk(s*20.1,PORT_END+.32*(k+.5),Z*(6-k)/6,.26)
 for k in range(4):walk(turn,PASS_FRONT-.32*(k+.5),HALL_Z*(4-k)/4,.23)
 # Roof coverage above the complete path from room wall to teaching gallery.
 root='AcademyWest' if s<0 else 'AcademyEast'
 ids=[j for j,t in enumerate(tags) if t.startswith(root+'/Roof2/')]
 for x,y in [(s*x,-2.41) for x in np.arange(SIDE_END,19.5,.10)]+[(turn,y) for y in np.arange(-2.41,1.81,.1)]+[(s*x,1.8) for x in np.arange(19.45,22,.10)]:
    assert any(B[i,0,0]-.001<=x<=B[i,1,0]+.001 and B[i,0,1]-.001<=y<=B[i,1,1]+.001 for i in ids),(x,y,'uncovered')
 print(root,'entrance, side door, wing, courtyard steps and roof coverage checked')
print('Total probes',tests)


# Validate the as-exported office doors, full-height partitions and cantilever edges.
offices=layout['offices']
assert len(offices)==OFF_N*2*PAIRS
assert np.isclose(BAY,WBREAK[1]-WBREAK[0]) and np.isclose(OF_FRONT-OF_REAR,10.5-C)
def intersect(low,high):
 return np.flatnonzero(((B[:,0,:]<high)&(B[:,1,:]>low)).all(axis=1))
def open_edge(x1,y1,x2,y2,n):
 hit=intersect([x1,y1,zf(n)+1.25],[x2,y2,zf(n)+2.99])
 assert not hit.size,(n,'gallery posts',[tags[i] for i in hit])
for n in range(1,OFF_N+1):
 z=zf(n)
 row=[r for r in offices if r['floor']==n]
 assert len(row)==2*PAIRS
 for i,r in enumerate(row):
    left,rear,right,face=r['limits']
    door,y=r['door']
    assert np.isclose(right-left,BAY/2) and np.isclose(y,OF_FRONT)
    assert np.isclose(door,left+1.01 if i%2==0 else right-1.01)
    for yy in np.arange(face-.78,face+.80,.16):probe(door,yy,n,.44)
    probe((left+right)/2,(rear+face)/2,n,1.92)
    if i>0:
        walls=intersect([left-.01,rear+.22,z+1.8],[left+.01,face-.22,z+1.9])
        assert any(B[k,0,1]<rear+.21 and B[k,1,1]>face-.21 and B[k,0,2]<z+.02 and B[k,1,2]>z+H-.24 for k in walls)
    # Each office faces the gallery with one and only one clear gap at chest height.
    items=intersect([left+.12,face-.045,z+1.1],[right-.12,face+.045,z+1.65])
    samples=np.arange(left+.16,right-.16,.01)
    empty=~((samples[:,None]>B[items,0,0])&(samples[:,None]<B[items,1,0])).any(axis=1)
    gap=samples[empty]
    assert 1.05<len(gap)*.01<1.11 and np.max(np.diff(gap))<.011 and abs(np.mean(gap)-door)<.02
 open_edge(-50.05,3.21,-49.95,32-RETURN-.18,n)
 open_edge(-49.84,32-RETURN-.05,ELBOW-.15,32-RETURN+.05,n)
 open_edge(ELBOW-.055,32-RETURN+.10,ELBOW+.055,31.93,n)
 open_edge(ELBOW+.07,31.95,WX-.19,32.05,n)
 open_edge(-49.8,-.05,WX-.21 if n<=4 else OE-.22,.05,n)
 open_edge(-50.05,.15,-49.95,2.87,n)
 if n<4:
    assert any(t.startswith('West/F'+str(n)+'/pillar_') and B[i,1,2]-B[i,0,2]>3.45 for i,t in enumerate(tags))
 print(n,'offices: single door and central walls, column-free edges OK')
print('All office checks passed;',len(offices),'offices;',tests,'walk probes.')

# Check that the GLB, the embedded viewer model and the west banner order agree.
from base64 import b64encode
assert b64encode(p) in Path("Longshan.html").read_bytes()
rows=g["extras"]["banners"]
assert len(rows)==14
west=sorted((row[3],row[-1]) for row in rows if row[:2]==["West",2])
assert [x[1] for x in west]==["天王盖地虎 保底985","宝塔镇河妖 至少211"]
for row in rows:
 assert any(mesh['name']==row[-1] for mesh in g['meshes'])
for m in g['meshes']:
 if m.get('extras',{}).get('decoration'):
    pr=m['primitives'][0]
    assert g['accessors'][pr['indices']]['count']%3==0
    assert len({g['accessors'][attr]['count'] for attr in pr['attributes'].values()})==1
print('Embedded assets, 14 banners, west pair and decorative geometry OK')

from gate import SIGN_SCALE, RIGHT, GAP, FOLD
assert g["extras"]["gateTravel"]==[RIGHT,GAP,FOLD]
signs=[n for n in g["nodes"] if n["name"].startswith(("校牌 · 石框","龍山中學 ·"))]
assert len(signs)==2 and all(n["scale"]==[SIGN_SCALE]*3 for n in signs)
print("Entrance verified, sign width", round(6.26*SIGN_SCALE,2),"m")

furnished=g['extras']['classroom']
assert len(furnished['bookHeights'])==48 and len(set(furnished['bookHeights']))>20
assert furnished['countdown']==6
entrances=[i for i,n in enumerate(g['nodes']) if n['name']=='WestClassroom']
assert len(entrances)==1
child,=g['nodes'][entrances[0]]['children']
assert g['nodes'][child]['name']=='F2'
items=[g['nodes'][k] for k in g['nodes'][child]['children']]
for name,count in [('木面钢架课桌',48),('木背椅',48),('多媒体',1),('毕业留言板',1),('高考倒计时',1)]:
    assert sum(n['name']==name for n in items)==count
    assert sum(n['name']==name for n in g['nodes'])==count
print('Only West F2 middle classroom furnished. 48 places, countdown and boards OK.')
