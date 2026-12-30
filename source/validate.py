"""Independent GLB/accessor, humanoid, weight, expression and bind checks for this export."""
from pathlib import Path
import struct,hashlib,json,sys
import numpy as np
def validate(path):
    buf=path.read_bytes()
    magic,version,size,jlen,jid=struct.unpack_from('<4s4I',buf)
    assert (magic,version,size,jid)==(b'glTF',2,len(buf),0x4e4f534a)
    doc=json.loads(buf[20:20+jlen])
    blen,btype=struct.unpack_from('<II',buf,20+jlen)
    assert btype==0x004e4942 and 28+jlen+blen==size and len(doc['buffers'])==1 and 'uri' not in doc['buffers'][0]
    assert not any('uri' in v for v in doc.get('images',[]))
    def arr(i):
        a=doc['accessors'][i]
        assert not a.get('sparse')
        view=doc['bufferViews'][a['bufferView']]
        k=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
        ty=np.dtype({5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        stride=view.get('byteStride',k*ty.itemsize)
        start=a.get('byteOffset',0)
        assert start+(a['count']-1)*stride+k*ty.itemsize<=view['byteLength']
        start+=view.get('byteOffset',0)
        assert start+(a['count']-1)*stride+k*ty.itemsize<=blen
        v=np.ndarray((a['count'],k),ty,buf,28+jlen+start,(stride,ty.itemsize))
        assert np.isfinite(v).all()
        return v/np.iinfo(ty).max if a.get('normalized') else v
    v=doc['extensions']['VRM']
    assert v['specVersion']=='0.0' and v['meta']['allowedUserName']=='Everyone' and v['meta']['commercialUssageName']=='Allow' and v['meta']['licenseName']=='Other' and v['meta']['otherLicenseUrl']=='https://github.com/crepzenstudio/toviform-vrm-avatar-kit/blob/main/LICENSE.md'
    names=v['humanoid']['humanBones']
    nodes=doc['nodes']
    bones={b['bone']:b['node'] for b in names}
    assert len(bones)==len(names)==len(set(bones.values()))==21
    def chain(names):
        for x,y in zip(names,names[1:]):assert bones[y] in nodes[bones[x]]['children']
    chain(['hips','spine','chest','neck','head'])
    for side in ['left','right']:
        chain(['chest']+[side+x for x in ('Shoulder','UpperArm','LowerArm','Hand')])
        chain(['hips']+[side+x for x in ('UpperLeg','LowerLeg','Foot','Toes')])
    assert v['firstPerson']['firstPersonBone']==bones['head']
    meshes=doc['meshes']
    assert len(meshes)>=44 and not any(n.get('name','').startswith('Cube') for n in doc['nodes'])
    count=tris=targets=0
    deviation=0.
    used=set()
    hashes=hashlib.sha256()
    for node in nodes:
        if 'mesh' not in node:continue
        mesh=meshes[node['mesh']]
        skin=doc['skins'][node['skin']]
        assert set(skin['joints'])==set(bones.values())
        assert len(arr(skin['inverseBindMatrices']))==len(bones)
        for p in mesh['primitives']:
            a=p['attributes']
            coords=arr(a['POSITION'])
            n=len(coords)
            assert n==len(arr(a['NORMAL']))
            w=arr(a['WEIGHTS_0'])
            j=arr(a['JOINTS_0'])
            assert w.shape==j.shape==(n,4) and w.min()>=0 and w.max()<=1.000001 and j.min()>=0 and j.max()<len(bones)
            assert 'WEIGHTS_1' not in a and p.get('mode',4)==4
            used.update(skin['joints'][i] for i in np.unique(j[w>0]))
            deviation=max(deviation,float(np.max(abs(w.sum(1)-1))))
            ind=arr(p['indices'])
            assert ind.max()<n and len(ind)%3==0
            count+=n
            tris+=len(ind)//3
            for vec in [coords,ind,j,w]:hashes.update(vec.tobytes())
            morphs=p.get('targets',[])
            assert len(morphs)==len(mesh.get('extras',{}).get('targetNames',[]))
            for t in morphs:
                d=arr(t['POSITION'])
                assert d.shape==coords.shape and abs(d).max()>1e-7
                for acc in t.values():assert len(arr(acc))==n
                hashes.update(d.tobytes())
                targets+=1
    assert deviation<1e-5 and len(used)>=18
    groups={}
    for g in v['blendShapeMaster']['blendShapeGroups']:
        assert g['presetName'] not in groups
        groups[g['presetName']]=len(g['binds'])
        for b in g['binds']:
            assert 0<=b['mesh']<len(meshes) and 0<=b['index']<len(meshes[b['mesh']]['extras']['targetNames']) and 0<b['weight']<=100
        assert g['presetName']!='unknown'
    assert all(groups[k] for k in ['a','i','u','e','o','blink','blink_l','blink_r','joy','angry','sorrow','fun'])
    return dict(bytes=size,sha256=hashlib.sha256(buf).hexdigest(),geometry=hashes.hexdigest(),bones=bones,weighted=len(used),vertices_by_primitive=count,triangles=tris,morphs_by_primitive=targets,meshes=len(meshes),max_weight_sum_error=deviation,expressions=groups)
if __name__=='__main__':
    report=validate(Path(sys.argv[1]))
    print(report)
    Path(sys.argv[2]).write_text(json.dumps(report,indent=1))
