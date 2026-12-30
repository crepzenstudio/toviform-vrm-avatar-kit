"""Compare actual VRM identity meshes, shape keys and humanoid rest transforms."""
import json,struct,numpy as np,sys
from pathlib import Path
def load(p):
    b=Path(p).read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);buf=28+n
    def value(i):
        a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
        k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        ty=np.dtype({5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        ar=np.ndarray((a['count'],k),ty,b,buf+v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',k*ty.itemsize),ty.itemsize))
        return ar.copy()
    result={}
    for node in d['nodes']:
        name=node.get('name','')
        if 'mesh' not in node or not name.startswith(('Head |','Ear ','Nose |','Eye','Brow.','Mouth |','Hair')):continue
        m=d['meshes'][node['mesh']]
        vals=[]
        for pr in m['primitives']:
            arr=[value(pr['attributes']['POSITION'])]
            for t in pr.get('targets',[]):arr.append(value(t['POSITION']))
            # Compare position+morph tuple sorted independently of vertex export ordering.
            x=np.round(np.concatenate(arr,axis=1),5)
            vals.append(x[np.lexsort(x.T[::-1])])
        result[name]=vals
    bones={b['bone']:d['nodes'][b['node']] for b in d['extensions']['VRM']['humanoid']['humanBones']}
    rest={k:[n.get('matrix'),n.get('translation'),n.get('rotation'),n.get('scale')] for k,n in bones.items()}
    return result,rest
a,ra=load(sys.argv[1]);b,rb=load(sys.argv[2])
assert a.keys()==b.keys()
deltas={k:max(float(np.max(abs(x-y))) for x,y in zip(a[k],b[k])) for k in a}
assert max(deltas.values())<=.00002
assert ra==rb
result={'identity_meshes':len(deltas),'max_coordinate_or_morph_delta':max(deltas.values()),'per_mesh':deltas,'rest_bones_exact':len(ra),'note':'Geometry/expressions and rest transforms unchanged; outfit/accessory/footwear change.'}
Path(sys.argv[3]).write_text(json.dumps(result,indent=2)+'\n')
print(result)
