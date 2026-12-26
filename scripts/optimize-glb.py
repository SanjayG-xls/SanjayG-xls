"""Combine KiCad triangle primitives by material, preserving component nodes."""
import json, struct, sys
from pathlib import Path
from collections import defaultdict
import numpy as np

source,target=map(Path,sys.argv[1:])
raw=source.read_bytes()
size=struct.unpack_from('<I',raw,12)[0]
model=json.loads(raw[20:20+size])
data=memoryview(raw)[28+size:]
views,accessors=model['bufferViews'],model['accessors']
dest=bytearray()
nv,na=[],[]
types={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
widths={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
assert not model.get('images')

def read(i):
    a=accessors[i]; v=views[a['bufferView']]
    dtype=np.dtype(types[a['componentType']]); width=widths[a['type']]
    assert not a.get('normalized') and 'sparse' not in a
    stride=v.get('byteStride',width*dtype.itemsize)
    return np.ndarray((a['count'],width),dtype,data,v.get('byteOffset',0)+a.get('byteOffset',0),(stride,dtype.itemsize))

def write(array,kind,component,target,bounds=False):
    dest.extend(bytes(-len(dest)%4))
    nv.append({'buffer':0,'byteOffset':len(dest),'byteLength':array.nbytes,'target':target})
    dest.extend(array.tobytes())
    a={'bufferView':len(nv)-1,'componentType':component,'count':len(array),'type':kind}
    if bounds: a.update(min=array.min(axis=0).tolist(),max=array.max(axis=0).tolist())
    na.append(a)
    return len(na)-1

for mesh in model['meshes']:
    groups=defaultdict(list)
    for p in mesh['primitives']:
        groups[(p.get('material'),p.get('mode',4),tuple(sorted(p['attributes'])))].append(p)
    result=[]
    for (material,mode,keys),group in groups.items():
        assert mode==4
        arrays={key:[] for key in keys}; indices=[]; offset=0
        for p in group:
            n=accessors[p['attributes']['POSITION']]['count']
            ix=read(p['indices']).flatten().astype('<u4') if 'indices' in p else np.arange(n,dtype='<u4')
            indices.append(ix+offset)
            for key in keys: arrays[key].append(read(p['attributes'][key]))
            offset+=n
        attrs={}
        for key,chunks in arrays.items():
            a=accessors[group[0]['attributes'][key]]
            attrs[key]=write(np.concatenate(chunks),a['type'],a['componentType'],34962,key=='POSITION')
        component,dtype=(5123,'<u2') if offset<=65535 else (5125,'<u4')
        p={'attributes':attrs,'indices':write(np.concatenate(indices).astype(dtype),'SCALAR',component,34963)}
        if material is not None: p['material']=material
        result.append(p)
    mesh['primitives']=result

for node in model['nodes']:
    if not node.get('name','').startswith('=>') or 'mesh' not in node: continue
    for primitive in model['meshes'][node['mesh']]['primitives']:
        material=model['materials'][primitive['material']].get('pbrMetallicRoughness',{})
        red, green, blue, alpha = material.get('baseColorFactor',[1,1,1,1])
        if .8 < alpha < .87:
            layer = 'Solder mask'
        elif abs(red-.3)<.001 and abs(green-.3)<.001 and abs(blue-.3)<.001:
            layer = 'Board substrate'
        elif min(red, green, blue) > .9:
            layer = 'Silkscreen'
        elif red > .65 and green > .55 and blue < .05:
            layer = 'Copper'
        else:
            continue
        node['extras']={'layer':layer}
        break
dest.extend(bytes(-len(dest)%4))
model.update(bufferViews=nv,accessors=na,buffers=[{'byteLength':len(dest)}])
payload=json.dumps(model,separators=(',',':')).encode()
payload+=b' '*(-len(payload)%4)
target.write_bytes(struct.pack('<4sII',b'glTF',2,len(payload)+len(dest)+28)+struct.pack('<I4s',len(payload),b'JSON')+payload+struct.pack('<I4s',len(dest),b'BIN'+bytes(1))+dest)
print(target.name,target.stat().st_size,'bytes',sum(len(m['primitives']) for m in model['meshes']),'primitives')
