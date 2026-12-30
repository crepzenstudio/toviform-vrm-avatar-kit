import sys,os,hashlib,zipfile
from pathlib import Path
import bpy,addon_utils
def enable():
    root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    z=root/'vrm.zip'
    assert hashlib.sha256(z.read_bytes()).hexdigest()=='79fac6e19b618a53636e2a1c9b29c7ba4cb2f23fd0e1a12e7d3ce76226056f45'
    with zipfile.ZipFile(z) as a:
        for n in a.namelist():
            assert not Path(n).is_absolute() and '..' not in Path(n).parts
            p=root/'addon'/n
            if not p.is_file():a.extract(n,root/'addon')
            assert p.read_bytes()==a.read(n)
    sys.path.insert(0,str(root/'addon'))
    name='VRM_Addon_for_Blender-release'
    assert addon_utils.enable(name,default_set=True,persistent=False)
    return root
if __name__=='__main__':
    enable()
    print('ops',list(bpy.ops.import_scene.vrm.get_rna_type().properties.keys()))
    import numpy as np
    for c in bpy.data.collections:
        print(c.name,len(c.objects),sum(len(o.data.vertices) for o in c.objects if o.type=='MESH'))
        if c.name[:2] not in ['01','02','04','05']:continue
        for o in c.objects:
            pts=np.array([v.co for v in o.data.vertices])
            print(o.name,[m.name for m in o.data.materials],len(pts),[m.type for m in o.modifiers],pts.min(0).round(3),pts.max(0).round(3))
            if o.name in ['Bell sleeve','arm.R','leg.L','Hand.L','Torso','Pullover']:
                for z in np.arange(pts[:,2].min()+.06,pts[:,2].max(),.22):
                    q=pts[np.abs(pts[:,2]-z)<.11]
                    if len(q):print(round(float(z),2),q.min(0)[:2].round(2),q.max(0)[:2].round(2))
    print('materials',[(m.name,[n.type for n in m.node_tree.nodes][:9] if m.node_tree else []) for m in bpy.data.materials if m.users])
    print('bones', [o.name for o in bpy.data.objects if o.type=='ARMATURE'])
