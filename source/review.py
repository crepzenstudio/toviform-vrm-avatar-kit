import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'upstream/character-engine/poc09'))
from addon import enable
from motion import apply,position,R
root=enable()
args=sys.argv[sys.argv.index('--')+1:]
model=Path(args[1]).resolve();dst=Path(args[2]).resolve();mode=args[3];dst.mkdir(exist_ok=True,parents=True)
if model.suffix=='.vrm':
    for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
    assert bpy.ops.import_scene.vrm(filepath=str(model))=={'FINISHED'}
else:
    bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False)
# The importer creates two unskinned default cubes in this Linux build.
# Verify they're not VRM meshes and remove them from the review stage only.
if model.suffix=='.vrm':
    for ob in list(bpy.context.scene.objects):
        if ob.type=='MESH' and ob.name.startswith('Cube'):
            assert not any(m.type=='ARMATURE' for m in ob.modifiers), 'Exported cube detected'
            assert ob.name.startswith('Cube') and len(ob.data.vertices)==8, ob.name
            bpy.data.objects.remove(ob,do_unlink=True)
S=bpy.context.scene;C=bpy.context;rig=next(o for o in S.objects if o.type=='ARMATURE')
vr=rig.data.vrm_addon_extension.vrm0
# Blender imported morph target names can differ; use exact group mapping.
groups={g.preset_name:g for g in vr.blend_shape_master.blend_shape_groups}
def expression(label):
    for o in S.objects:
        if o.type=='MESH' and o.data.shape_keys:
            for k in list(o.data.shape_keys.key_blocks)[1:]:k.value=0
    if label:
        for b in groups[label].binds:
            o=bpy.data.objects[b.mesh.mesh_object_name];o.data.shape_keys.key_blocks[b.index].value=b.weight
    C.view_layer.update()
def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
# Local rendering stage only; never save it over masters.
bpy.ops.object.camera_add();cam=C.object;S.camera=cam;cam.data.type='ORTHO'
def view(az=0,target=.9,sc=2.1):
    a=math.radians(az);cam.location=(4*math.sin(a),-4*math.cos(a),target+.27);aim(cam,(0,0,target));cam.data.ortho_scale=sc
def area(n,pos,energy,color,size):
    data=bpy.data.lights.new(n,'AREA');data.energy=energy;data.color=color;data.shape='DISK';data.size=size;o=bpy.data.objects.new(n,data);S.collection.objects.link(o);o.location=pos;aim(o,(0,0,.94))
area('Key',(-3,-4,5),425,(1,.99,.96),4)
area('Soft fill',(3,-3,2.4),230,(.90,.96,1),3.5)
area('Edge',(1,2.5,3.3),350,(.94,.98,1),2.4)
S.world=bpy.data.worlds.new('Neutral studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.20,.22,.25,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.35
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.012));ground=C.object;ground.name='Review ground'
m=bpy.data.materials.new('Studio | mist');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.185,.205,.225,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.83;ground.data.materials.append(m)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=20;S.cycles.use_denoising=False;S.render.resolution_percentage=100;S.render.resolution_x=640;S.render.resolution_y=740;S.view_settings.view_transform='Standard';S.view_settings.look='None'
S.render.image_settings.file_format='PNG';S.render.film_transparent=False
def render(k):
    S.render.filepath=str(dst/(k+'.png'));bpy.ops.render.render(write_still=True)
def pose(label):
    q,drop,shift=position(label)
    # Adapt stress pose offsets to smaller legs; restrict wrist rotation.
    if label=='sit':drop=-.19
    if label=='walk':drop*=.65;shift*=.8
    apply(rig,q,drop,shift)
    C.view_layer.update()
    # Plant the lowest actual evaluated shoe on ground for visual comparison.
    if label not in ('bind','sit'):
        dg=C.evaluated_depsgraph_get()
        feet=[o.evaluated_get(dg) for o in S.objects if o.type=='MESH' and ('shoe' in o.name or 'toe plate' in o.name)]
        if feet:
            low=min((ob.matrix_world@v.co).z for ob in feet for v in ob.data.vertices)
            apply(rig,q,drop-low+.002,shift);C.view_layer.update()
if mode=='base':
    for label,az in [('front',0),('threequarter',32),('back',180)]:
        pose('stand');expression(None);view(az,.92,2.06);render(label)
elif mode=='stress':
    S.render.engine='BLENDER_WORKBENCH'
    sh=S.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_specular_highlight=True
    sh.background_type='WORLD';S.world.color=(.19,.21,.23)
    S.render.resolution_x=480;S.render.resolution_y=480
    for label in ['bind','stand','raise','elbow','waist','sit','walk']:
        pose(label);expression('joy' if label=='raise' else None);view(22,.9 if label!='sit' else .70,2.18);render('pose-'+label)
    for label in ['neutral','a','i','u','e','o','blink','blink_l','blink_r','joy','sorrow','angry','fun']:
        pose('stand');expression(label if label!='neutral' else None);view(0,1.43,.83);render('face-'+label)
elif mode=='demo':
    S.render.engine='BLENDER_WORKBENCH';sh=S.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';S.world.color=(.19,.21,.23)
    S.render.resolution_x=480;S.render.resolution_y=540;S.render.fps=12
    view(18,.93,2.04)
    def blendpose(a,b,t):
        from mathutils import Matrix
        a0=position(a)[0];b0=position(b)[0]
        return {n:a0.get(n,Matrix.Identity(3)).to_quaternion().slerp(b0.get(n,Matrix.Identity(3)).to_quaternion(),t).to_matrix() for n in set(a0)|set(b0)}
    for i in range(48):
        t=i/12
        u=max(0,min(1,(t-.25)/.65,(3.4-t)/.65));u=u*u*(3-2*u)
        q=blendpose('stand','raise',u)
        q['leftLowerArm']=q['leftLowerArm']@R('Y',10*math.sin(5*t)*u)
        q['head']=R('Z',5*math.sin(t*2))@R('X',3*math.sin(t*3))
        apply(rig,q,0,0);C.view_layer.update()
        expression('joy' if u>.6 else None)
        # Smoothed independent face lane; do not mix conflicting eye/mouth morphs.
        if u>.6:
            for b in groups['joy'].binds:bpy.data.objects[b.mesh.mesh_object_name].data.shape_keys.key_blocks[b.index].value=b.weight*min(1,(u-.6)/.4)
        elif 18<=i<=20 or 43<=i<=45:
            k=(1-abs((i-(19 if i<30 else 44))))*.9
            for b in groups['blink'].binds:bpy.data.objects[b.mesh.mesh_object_name].data.shape_keys.key_blocks[b.index].value=b.weight*k
        C.view_layer.update();render(f'frame-{i:03}')
elif mode=='modular':
    S.render.engine='BLENDER_WORKBENCH';sh=S.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';S.world.color=(.19,.21,.23)
    S.render.resolution_x=600;S.render.resolution_y=720
    pose('stand');expression(None);view(0,.92,2.1);render('front')
    pose('stand');expression(None);view(35,.92,2.1);render('threequarter')
    pose('stand');expression(None);view(170,.92,2.1);render('back')
    pose('raise');expression('joy');view(20,.92,2.1);render('raise-joy')
elif mode=='variant':
    pose('stand');expression(None);view(27,.92,2.06);render('threequarter')
else:raise ValueError(mode)
print('RIG_IMPORT',model.name,len(rig.data.bones),len(groups),list(groups))
