"""Independent VRM reimport, expression/motion QA using actual evaluated mesh and source control."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'upstream/character-engine/poc09'))
from addon import enable
from motion import apply,position
enable();a=sys.argv[sys.argv.index('--')+1:]
p=Path(a[1]);out=Path(a[2]);assert not out.exists()
for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
assert bpy.ops.import_scene.vrm(filepath=str(p))=={'FINISHED'}
S=bpy.context.scene; C=bpy.context
rig=next(o for o in S.objects if o.type=='ARMATURE');vr=rig.data.vrm_addon_extension.vrm0
groups={g.preset_name:g for g in vr.blend_shape_master.blend_shape_groups}
objs=[o for o in S.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
assert len(rig.data.bones)==21 and len(objs)>=44 and not any(o.name.startswith('Cube') for o in objs)
head=next(o for o in objs if o.name.startswith('Head |'))
dgraph=C.evaluated_depsgraph_get();he=head.evaluated_get(dgraph)
tree=BVHTree.FromPolygons([he.matrix_world @ v.co for v in he.data.vertices],[list(i.vertices) for i in he.data.polygons])
fobjs=[o for o in objs if o.data.shape_keys]
def expr(label,t):
    for o in fobjs:
        for k in list(o.data.shape_keys.key_blocks)[1:]:k.value=0
    if label:
        for b in groups[label].binds:
            o=bpy.data.objects[b.mesh.mesh_object_name];o.data.shape_keys.key_blocks[b.index].value=b.weight*t
    C.view_layer.update()
def points(o):
    e=o.evaluated_get(C.evaluated_depsgraph_get());return [e.matrix_world@v.co for v in e.data.vertices],e
def bounds(vs):return [[min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]]
def gap(o):
    verts,e=points(o);samples=verts+[(verts[i.vertices[0]]+verts[i.vertices[1]])/2 for i in e.data.edges]
    res=[]
    for v in samples:
        hit,normal,index,dist=tree.ray_cast(Vector((v.x,-2,v.z)),Vector((0,1,0)),4)
        if hit is None:raise ValueError('No head surface '+o.name)
        res.append(hit.y-v.y)
    return min(res),max(res),len(res)
face={}
for label in groups:
    for t in (0.5,1.0) if label!='neutral' else (0.0,):
        expr(label,t)
        vv=[gap(o) for o in fobjs]
        lo=min(v[0] for v in vv);hi=max(v[1] for v in vv)
        face[f'{label}:{t}']={'min_clearance_mm':round(lo*1000,4),'max_clearance_mm':round(hi*1000,4),'samples':sum(v[2] for v in vv),'penetration':lo < -.0008}
expr(None,0)
pose_res={}
for label in ('bind','stand','raise','elbow','waist','sit','walk'):
    for t in (0.0,.25,.5,.75) if label=='walk' else (0.0,):
        q,drop,shift=position(label,t)
        if label=='sit':drop=-.19
        if label=='walk':drop*=.65;shift*=.8
        apply(rig,q,drop,shift);C.view_layer.update()
        vs=[v for ob in objs for v in points(ob)[0]]
        assert all(math.isfinite(x) for v in vs for x in v)
        pose_res[f'{label}:{t}']={'bounds':bounds(vs),'mesh_count':len(objs)}
result={'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'mesh_count':len(objs),'bone_count':len(rig.data.bones),'presets':list(groups),'face_clearance':face,'poses':pose_res,'face_penetration_conditions':sum(v['penetration'] for v in face.values()),'scope':'Mesh+edge midpoint against actual fitted head surface, 25 moderate morph conditions; sampled stress pose finite vertices; not full collision or runtime tracking QA.'}
print('RESULT',result['face_penetration_conditions'],len(face),len(pose_res));out.write_text(json.dumps(result,indent=2))
