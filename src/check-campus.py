"""Structural checks only. No player simulation."""
import base64, json, struct
from pathlib import Path
from collections import Counter
import numpy as np

root = Path(__file__).resolve().parents[1]
data = (root/'Longshan.glb').read_bytes()
magic, rev, size, length = struct.unpack_from('<4sIII',data)
assert magic == b'glTF' and rev == 2 and len(data) == size
g = json.loads(data[20:20+length])
assert base64.b64encode(data) in (root/'Longshan.html').read_bytes()
lines=g['extras']['sportsFestival']
assert len(lines)==2 and all('2021年' in text for text in lines)
labels=json.loads((root/'src/layout.json').read_text(encoding='utf-8'))['labels']
assert [q[3] for q in labels if q[4]=='wc']==[2,2,3,3,4,4]
assert [q[3] for q in labels if q[4]=='passage']==[1]
teaching=next(n for n in g['nodes'] if n['name']=='Teaching')
ground=next(g['nodes'][i] for i in teaching['children'] if g['nodes'][i]['name']=='F1')
assert {g['nodes'][i]['name'] for i in ground['children']}=={'天井柱','首层架空梁柱','架空层灯带','内廊 · 日光灯'}
decks=sorted(round(n['translation'][1],2) for n in g['nodes'] if n['name']=='回廊楼板')
assert decks==[7.2,10.8,14.4,18.0,21.6,25.2],decks
assert any(n.get('scale')==[1,2,1] for n in g['nodes'] if n['name']=='天井柱')
nodes = Counter(n.get('name') for n in g['nodes'])
assert nodes['球架'] == 16 and nodes['五星红旗'] == 2
assert nodes['内廊 · 粉砖栏板'] == 24 and nodes['内廊 · 日光灯'] == 28
assert nodes['方一谦纪念大楼'] == 2  # building and its vertical inscription
for name in ['首层架空梁柱','操 场 ↑','SportsLED','体育文化节横幅','主席台石墙','龍山人','亭龍聚','饭堂 · 蓝色弧顶','体育馆','图书馆','教学楼②','聚龍亭','橙瓦小亭','田径场','WestClassroom']:
    assert nodes[name] == 1,name
for m in g['meshes']:
    if not m.get('extras',{}).get('decoration'): continue
    for p in m['primitives']:
        assert len({g['accessors'][i]['count'] for i in p['attributes'].values()})==1
        indices = g['accessors'][p['indices']]
        offset=28+length+g['bufferViews'][indices['bufferView']].get('byteOffset',0)
        a=np.frombuffer(data,dtype='<u4',count=indices['count'],offset=offset)
        assert a.size%3==0 and a.max()<g['accessors'][p['attributes']['POSITION']]['count'],m['name']
print('OK: embedded GLB, signage, hoops, flags, atrium, mesh attributes and indices')
