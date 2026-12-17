"""Finish Sculta's instanced GLB with glTF PBR surfaces and metric tile UVs."""
import json, struct, math, io, copy
from PIL import Image
SIZES={'paver':(.32,.32),'ceramic':(.24,.06),'railface':(.24,.06),'pillar':(.065,.24),'hall':(.48,.48)}

def tile(size):
    # One repeating ceramic tile with fine mortar and glazed edges.
    w,h=(round(1024*a) for a in size)
    img=Image.new('RGB',(w,h))
    def shade(x,y):
        d=min(x,y,w-x-1,h-y-1)
        return (154,188,241,255)[min(d,3)]
    img.putdata([(shade(i%w,i//w),)*3 for i in range(w*h)])
    stream=io.BytesIO()
    img.save(stream,format='PNG')
    return stream.getvalue()

def finish(path):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+n])
    buf=bytearray(data[28+n:28+n+g['buffers'][0]['byteLength']])
    def append(payload):
        buf.extend(bytes(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(payload)))
        buf.extend(payload)
        return len(g['bufferViews'])-1
    def read(idx):
        acc=g['accessors'][idx]
        bv=g['bufferViews'][acc['bufferView']]
        return [struct.unpack_from('<3f',buf,bv.get('byteOffset',0)+acc.get('byteOffset',0)+i*bv.get('byteStride',12)) for i in range(acc['count'])]
    g['images']=[];g['textures']=[]
    for m in g['materials']:
        name=m['name']
        pbr=m['pbrMetallicRoughness']
        if name=='glass':
            m['alphaMode']='BLEND'
            pbr['baseColorFactor'][3]=.19
            pbr['roughnessFactor']=.105
        if name in SIZES:
            pbr['roughnessFactor']=.35
            index=len(g['images'])
            g['images'].append(dict(bufferView=append(tile(SIZES[name])),mimeType='image/png'))
            g['textures'].append(dict(source=index))
            pbr['baseColorTexture']=dict(index=index)
            m['extras']={'tileSize':SIZES[name]}
        if name in ('alloy','chrome','tray'):
            pbr.update(metallicFactor=.82 if name=='chrome' else .32,roughnessFactor=.19 if name=='chrome' else .39)
        if name=='diffuser':m['emissiveFactor']=[.61,.58,.52]
        if name=='jade':pbr.update(roughnessFactor=.99)
    cache={}
    for node in g['nodes']:
        if 'mesh' not in node:continue
        idx=node['mesh']
        mesh=g['meshes'][idx]
        prim=mesh['primitives'][0]
        name=g['materials'][prim['material']]['name']
        if name not in SIZES:continue
        sx,sy,sz=node['scale']
        x,y,z=node['translation']
        a,b,c,d=node.get('rotation',[0,0,0,1])
        assert abs(a)+abs(c)<1e-5
        co,si=round(1-2*b*b),round(2*b*d)
        tw,th=SIZES[name]
        uv=[]
        attr=prim['attributes']
        for (u,v,w),(nx,ny,nz) in zip(read(attr['POSITION']),read(attr['NORMAL'])):
            xx=x+co*u*sx+si*w*sz
            zz=z-si*u*sx+co*w*sz
            if abs(ny)>.5:
                s,t=xx,zz
            else:
                s=xx if abs(co*nx+si*nz)<.5 else zz
                t=y+v*sy-.96
            uv.extend((s/tw,t/th))
        # Keep the UV origin nearby for precision and reuse equivalent modules.
        ox,oy=math.floor(uv[0]+1e-4),math.floor(uv[1]+1e-4)
        encoded=struct.pack('<%df'%len(uv),*(round(q-(ox,oy)[i%2],4) for i,q in enumerate(uv)))
        key=idx,encoded
        if key not in cache:
            cache[key]=len(g['meshes'])
            variant=copy.deepcopy(mesh)
            variant['extras']={'prototype':idx}
            variant['primitives'][0]['attributes']['TEXCOORD_0']=len(g['accessors'])
            g['accessors'].append(dict(bufferView=append(encoded),componentType=5126,count=len(uv)//2,type='VEC2'))
            g['meshes'].append(variant)
        node['mesh']=cache[key]
    # The local walkthrough batches the UV variants using world-space coordinates.
    for idx in {key[0] for key in cache}:
        g['meshes'][idx]['primitives'][0]['attributes']['TEXCOORD_0']=next(m['primitives'][0]['attributes']['TEXCOORD_0'] for m in g['meshes'] if m.get('extras',{}).get('prototype')==idx)
    buf.extend(bytes(-len(buf)%4))
    from garden import decorate
    decorate(g,append)
    buf.extend(bytes(-len(buf)%4))
    g['buffers'][0]['byteLength']=len(buf)
    doc=json.dumps(g,separators=(',',':')).encode()
    doc+=b' '*(-len(doc)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(doc)+len(buf),len(doc),b'JSON')+doc+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
