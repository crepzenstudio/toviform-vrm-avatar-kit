"""Original toy figure, no source character geometry. Blender + VRM Addon 4.10.8."""
import bpy, math, json, sys, hashlib
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE/'upstream/character-engine/poc09'),str(HERE/'upstream/character-engine/distribution/toviform')]
sys.path.insert(0,str(HERE))
from modular_spec import validate
import modules,personal_styles
from addon import enable
from motion import apply,position,R
from weights import ramp
root=enable() # exact pinned upstream addon ZIP check
args=sys.argv[sys.argv.index('--')+1:]
recipe=validate(json.loads(Path(args[1]).read_text()))
name=recipe['name']; kit_mode=len(args)>3 and args[3]=='kit';assert not kit_mode,'Personal build only; v0.2 modular kit is separate'; out=Path(args[2]).resolve(); out.mkdir(parents=True,exist_ok=True)
assert not (out/(name+'.blend')).exists() and not (out/(name+'.vrm')).exists()
C=bpy.context; S=C.scene
for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
for co in list(bpy.data.collections):
    if not co.objects: bpy.data.collections.remove(co)
def collection(n):
    c=bpy.data.collections.new(n);S.collection.children.link(c);return c
body=collection('01 Body | Modular shells');facecol=collection('02 Face | Expression morphs');haircol=collection('03 Hair | Separate sculpt');wardrobe=collection('04 Wardrobe | Replaceable');rigcol=collection('00 Humanoid')
cols=recipe['colors']; shapes=recipe['shapes']; selected=recipe['modules']; fit=recipe['fit']
defaults={'skin':'#D99A70','hair':'#44313B','eyes':'#202C38','top':'#288E89','bottom':'#263D58','shoes':'#EFE5CB'}
def lin(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def rgb(hex):return tuple(lin(int(hex[i:i+2],16)/255) for i in (1,3,5))
def mat(n,h,rough=.55):
    m=bpy.data.materials.new(n);m.use_nodes=True;c=(*rgb(h),1);m.diffuse_color=c
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.25
    return m
M={k:mat(k.title(),cols.get(k,v)) for k,v in defaults.items()}
M.update(ink=mat('Mouth | ink','#321F2C',.7),glint=mat('Eye highlight','#FFF5E6',.4),trim=mat('Porcelain trim','#E9E1D0'),metal=mat('Brass clasp','#E6AD67',.37),sole=mat('Shoe outsole','#343E48'))
# Named 21-bone standard humanoid; no private character geometry.
rigdata=bpy.data.armatures.new('ToviForm Humanoid');rig=bpy.data.objects.new('ToviForm Rig',rigdata);rigcol.objects.link(rig);rig.show_in_front=True
C.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
bones={}
def bone(key,h,t,parent=None):
    b=rigdata.edit_bones.new(key);b.head=h;b.tail=t
    if parent:b.parent=bones[parent]
    bones[key]=b
bone('hips',(0,0,.58),(0,0,.72))
bone('spine',(0,0,.72),(0,0,.87),'hips')
bone('chest',(0,0,.87),(0,0,1.04),'spine')
bone('neck',(0,0,1.04),(0,0,1.15),'chest')
bone('head',(0,0,1.15),(0,0,1.74),'neck')
for side,k in [('left',1),('right',-1)]:
    r=[(.065*k,0,1.00),(.25*k,0,1.00),(.51*k,0,1.00),(.74*k,0,1.00),(.89*k,0,1.00)]
    for i,n in enumerate(['Shoulder','UpperArm','LowerArm','Hand']):bone(side+n,r[i],r[i+1], 'chest' if i==0 else side+['Shoulder','UpperArm','LowerArm'][i-1])
    r=[(.145*k,0,.59),(.145*k,0,.36),(.145*k,0,.145),(.145*k,-.09,.075),(.145*k,-.19,.075)]
    for i,n in enumerate(['UpperLeg','LowerLeg','Foot','Toes']):bone(side+n,r[i],r[i+1], 'hips' if i==0 else side+['UpperLeg','LowerLeg','Foot'][i-1])
bpy.ops.object.mode_set(mode='OBJECT')
def mesh(n,verts,faces,material,col,bonekey=None,weightfn=None):
    me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(n,me);col.objects.link(ob);me.materials.append(material)
    for p in me.polygons:p.use_smooth=True
    if bonekey:
        ob.vertex_groups.new(name=bonekey).add(list(range(len(verts))),1.0,'REPLACE')
    else:
        assert weightfn
        groups={}
        for i,v in enumerate(verts):
            ww=weightfn(v);assert abs(sum(ww.values())-1)<1e-6
            for k,w in ww.items():
                if w<=0:continue
                if k not in groups:groups[k]=ob.vertex_groups.new(name=k)
                groups[k].add([i],w,'REPLACE')
    ob.parent=rig;mod=ob.modifiers.new('Humanoid Skin','ARMATURE');mod.object=rig
    return ob
def transfer(ob,n,material,col,bonekey=None,weightfn=None):
    # Bake geometry into common world-space drawing coordinates then skin.
    verts=[tuple(ob.matrix_world@v.co) for v in ob.data.vertices];faces=[tuple(p.vertices) for p in ob.data.polygons]
    bpy.data.objects.remove(ob,do_unlink=True)
    return mesh(n,verts,faces,material,col,bonekey,weightfn)
def ell(n,center,scales,material,col,b=None,exponent=1.0,rotation=0,weightfn=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=center)
    ob=C.object;ob.rotation_euler[1]=rotation
    for v in ob.data.vertices:
        for j in range(3):v.co[j]=math.copysign(abs(v.co[j])**exponent,v.co[j])*scales[j]
    C.view_layer.update()
    return transfer(ob,n,material,col,b,weightfn)
def capsule(n,a,b,r1,r2,material,col,bonekey,depth=1.0):
    a,b=Vector(a),Vector(b);d=b-a;mid=(a+b)/2
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=mid)
    ob=C.object;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    for v in ob.data.vertices:
        z=v.co.z;rr=r1*(1-z)/2+r2*(1+z)/2;v.co.x*=rr;v.co.y*=rr*depth;v.co.z=math.copysign(abs(z)**.57,z)*(d.length/2+.035)
    C.view_layer.update();return transfer(ob,n,material,col,bonekey)
def torso_weights(v):
    z=v[2]
    if z<.79:
        w=ramp(z,.63,.79);return {'hips':1-w,'spine':w}
    w=ramp(z,.79,.97);return {'spine':1-w,'chest':w}
(personal_styles.artist_wardrobe if selected['outfit'] in ('artist','collared_shirt') else modules.wardrobe)(globals(),selected['outfit'],fit)
for side,k in [('left',1),('right',-1)]:
    b=lambda n:side+n
    ell(side+' mitten',(.802*k,-.005,1.0),(.086,.067,.071),M['skin'],body,b('Hand'),.83)
    ell(side+' thumb',(.768*k,-.043,.96),(.041,.044,.039),M['skin'],body,b('Hand'))
    ell(side+' thigh joint',(.145*k,0,.59),(.114,.12,.108),M['bottom'],wardrobe,b('UpperLeg'))
    capsule(side+' trousers upper',(.145*k,0,.57),(.145*k,0,.36),.106,.101,M['bottom'],wardrobe,b('UpperLeg'))
    ell(side+' knee joint',(.145*k,0,.36),(.093,.099,.095),M['bottom'],wardrobe,b('LowerLeg'))
    capsule(side+' trousers lower',(.145*k,0,.36),(.145*k,0,.155),.100,.090,M['bottom'],wardrobe,b('LowerLeg'))
    ell(side+' shoe upper',(.145*k,-.05,.105),(.121,.176,.095),M['shoes'],wardrobe,b('Foot'),.70)
    ell(side+' shoe sole',(.145*k,-.05,.036),(.124,.178,.037),M['sole'],wardrobe,b('Foot'),.68)
    # Toe flex on a small distinct molded cap, 21 mapped bones, 21 used.
    ell(side+' toe plate',(.145*k,-.178,.078),(.084,.053,.047),M['shoes'],wardrobe,b('Toes'),.82)
    personal_styles.footwear(globals(),selected['footwear'],k,side)
# Sculpted head: rounded superellipse, independent fitted expressions.
W=.348*(1+.095*shapes.get('face_width',0));D=.266;H=.326;Z=1.402;exp=.83;p=2/exp
head=ell('Head | editable blank',(0,0,Z),(W,D,H),M['skin'],body,'head',exp)
def front(x,z,offset=.006):
    t=max(.0001,1-(abs(x)/W)**p-(abs(z-Z)/H)**p)
    return -D*t**(1/p)-offset
if selected['hair']=='artist_ponytail':
    ell('Nose | sculpt',(0,front(0,1.365,.011),1.365),(.022,.028,.028),M['skin'],body,'head',.92)
for k in (-1,1):
    ell('Ear '+str(k),(k*(W-.011),.005,1.385),(.070,.072,.090),M['skin'],body,'head',.87)
    ell('Ear inset '+str(k),(k*(W+.018),-.047,1.385),(.029,.023,.040),M['skin'],body,'head')
personal_styles.artist_hair(globals(),shapes.get('hair_volume',0)) if selected['hair']=='artist_ponytail' else modules.hair(globals(),selected['hair'],shapes.get('hair_volume',0))
# Fitted eye, mouth and brow patches use actual analytic head surface, not whole-face distortion.
exprmap={k:[] for k in ['Neutral','A','I','U','E','O','Blink','Blink_L','Blink_R','Joy','Sorrow','Angry','Fun']}
def discpoints(cx,cz,rx,rz,curve=0,offset=.007):
    a=[(cx,front(cx,cz,offset),cz)]
    for j in range(1,4):
        r=j/3
        for i in range(48):
            ang=math.tau*i/48;xx=r*rx*math.cos(ang);zz=r*rz*math.sin(ang)+curve*(xx/rx)**2
            x=cx+xx;z=cz+zz;a.append((x,front(x,z,offset),z))
    return a
df=[(0,1+i,1+(i+1)%48) for i in range(48)]
for j in range(2):
    for i in range(48):
        a=1+j*48+i;b=1+j*48+(i+1)%48;df.append((a,a+48,b+48,b))
def addkey(ob,label,pts,alias=None):
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis')
    key=ob.shape_key_add(name=label);key.data.foreach_set('co',np.array(pts,dtype=np.float32).ravel())
    exprmap[label].append((ob,label))
    if alias:exprmap[alias].append((ob,label))
    return key
eyeH=.056*(1+.28*shapes.get('eye_opening',0)); eyeW=.035; centerX=W*.39
for side,k in [('L',1),('R',-1)]:
    x=k*centerX;z=1.444
    eye=mesh('Eye.'+side,discpoints(x,z,eyeW,eyeH),df,M['eyes'],facecol,'head')
    addkey(eye,'Blink',discpoints(x,z-.028,eyeW*1.13,.005,.006),alias='Blink_'+side)
    for label,r,dy,curve in [('Joy',.39,-.012,-.018),('Sorrow',.79,-.006,.004),('Angry',.73,0,k*.003),('Fun',1.30,.003,0)]:addkey(eye,label,discpoints(x,z+dy,eyeW,r*eyeH,curve))
    # tiny separate glint, with morphs mapped to same VRM expression
    gl=mesh('Eye glint.'+side,discpoints(x-.009,z+.018,.010,.012,offset=.010),df,M['glint'],facecol,'head')
    addkey(gl,'Blink',discpoints(x-.009,z-.027,.0008,.0008,offset=.006),alias='Blink_'+side)
    for label,r,dy in [('Joy',.20,-.012),('Sorrow',.7,-.006),('Angry',.6,-.004),('Fun',1.08,.010)]:addkey(gl,label,discpoints(x-.009,z+.018+dy,.010*r,.012*r,offset=.010))
    def brow(slope,dy=0,arch=.01):
        pp=[]
        for i in range(17):
            u=-1+2*i/16;xx=x+.058*u;zz=1.541+dy+slope*k*u+arch*(1-u*u)
            thick=.009*(.38+.62*(1-u*u))
            for sign in (-1,1):
                z0=zz+sign*thick;pp.append((xx,front(xx,z0,.010),z0))
        return pp
    bf=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(16)]
    base=.016*shapes.get('brow_angle',0)
    ob=mesh('Brow.'+side,brow(base),bf,M['hair'],facecol,'head')
    for label,sl,dy,arch in [('Joy',-.009,.015,.018),('Sorrow',-.026,-.007,.012),('Angry',.034,-.015,.002),('Fun',0,.028,.023)]:addkey(ob,label,brow(sl,dy,arch))
mouth=mesh('Mouth | visemes',discpoints(0,1.298,.058,.009,.020),df,M['ink'],facecol,'head')
vowels={'A':(.050,.047,0),'I':(.075,.014,.006),'U':(.024,.024,0),'E':(.068,.030,.006),'O':(.031,.044,0),'Joy':(.077,.024,.043),'Sorrow':(.055,.009,-.019),'Angry':(.056,.013,-.007),'Fun':(.042,.042,.008)}
for label,(rx,rz,cv) in vowels.items():addkey(mouth,label,discpoints(0,1.298,rx,rz,cv))
modules.accessory(globals(),selected['accessory'])
personal_styles.proportions(globals(),recipe['proportion'])
# Official add-on; public release metadata.
ext=rigdata.vrm_addon_extension;ext.spec_version='0.0';vr=ext.vrm0
vr.humanoid.fixup_human_bones(rig)
for b in vr.humanoid.human_bones:
    if b.bone in rigdata.bones:b.node.bone_name=b.bone
vr.first_person.first_person_bone.bone_name='head'
vr.meta.title='ToviForm Base 01 - '+name;vr.meta.author='crepZen Studio';vr.meta.version='1.0'
vr.meta.allowed_user_name='Everyone';vr.meta.commercial_ussage_name='Allow';vr.meta.license_name='Other';vr.meta.other_license_url='https://github.com/crepzenstudio/toviform-vrm-avatar-kit/blob/main/LICENSE.md'
for label,binds in exprmap.items():
    g=vr.blend_shape_master.blend_shape_groups.add();g.name=label;g.preset_name=label.lower()
    for ob,key in binds:
        b=g.binds.add();b.mesh.mesh_object_name=ob.name;b.index=key;b.weight=1.
if kit_mode:
    from modular_spec import CATALOG
    # Common rig/face/underwear stay present. Isolate generated style geometry into collections.
    def classify(n):
        if n.startswith('Hair'):return 'hair'
        if n.startswith(('Glasses','Scarf')):return 'accessory'
        if n.startswith(('Head |','Ear ','Eye','Brow.','Mouth |','Torso |','Trousers | pelvis','Neck')):return 'common'
        if any(n.endswith(' '+x) for x in ('mitten','thumb','thigh joint','trousers upper','knee joint','trousers lower','shoe upper','shoe sole','toe plate')):return 'common'
        return 'outfit'
    def install(kind,style,objects):
        col=collection(f'MODULE::{kind}::{style}')
        for o in objects:
            for c in list(o.users_collection):c.objects.unlink(o)
            col.objects.link(o)
            o.name=style+' / '+o.name
            o['ToviForm module']=f'{kind}:{style}'
        col.hide_render=col.hide_viewport=(style!=selected[kind])
        return len(objects)
    catalog={}
    for kind,style in selected.items():
        objs=[o for o in S.objects if o.type=='MESH' and not o.get('ToviForm module') and classify(o.name)==kind]
        if style!='none':catalog[f'{kind}:{style}']=install(kind,style,objs)
    for kind in CATALOG:
        for style in CATALOG[kind]:
            if style==selected[kind] or style=='none':continue
            before={o.as_pointer() for o in S.objects}
            if kind=='hair':modules.hair(globals(),style,shapes.get('hair_volume',0))
            elif kind=='outfit':modules.wardrobe(globals(),style,fit)
            else:modules.accessory(globals(),style)
            created=[o for o in S.objects if o.as_pointer() not in before]
            objs=[]
            for o in created:
                if kind=='outfit' and o.name.startswith(('Torso | undershell','Trousers | pelvis shell','Neck')):
                    bpy.data.objects.remove(o,do_unlink=True)
                else:objs.append(o)
            assert objs
            catalog[f'{kind}:{style}']=install(kind,style,objs)
    S['ToviForm selected modules']=json.dumps(selected)
    S['ToviForm catalog']=json.dumps(catalog)
    S['ToviForm kit instructions']='Toggle MODULE collections: one hair, one outfit, zero or one accessory. Safe selected VRM export via select_kit.py.'
    print('KIT CATALOG',catalog,flush=True)

# Editable geometry source, T-pose, no linked private materials/libraries.
C.view_layer.objects.active=rig;bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
S['ToviForm recipe']=json.dumps(recipe);S['Source origin']='Original procedural geometry'; S['Style modules']=json.dumps(selected)
S.render.fps=24;S.render.engine='CYCLES';S.cycles.samples=16;S.cycles.use_denoising=False
S.view_settings.view_transform='Standard';S.view_settings.look='None'
for a in C.screen.areas:
    if a.type=='VIEW_3D':
        space=a.spaces.active;space.region_3d.view_distance=3.0;space.region_3d.view_location=(0,0,.86);space.region_3d.view_rotation=Quaternion((1,0,0),math.pi/2);space.region_3d.view_perspective='ORTHO';space.shading.color_type='MATERIAL'
bpy.data.orphans_purge(do_recursive=True)
assert not bpy.data.libraries and not bpy.data.texts and not bpy.utils.blend_paths()
assert len([o for o in S.objects if o.type=='MESH'])>=44 and all(any(m.type=='ARMATURE' for m in o.modifiers) for o in S.objects if o.type=='MESH')
assert not any(o.name.startswith('Cube') for o in S.objects)
bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True)
if kit_mode:
    print('KIT BUILT',name,flush=True);sys.exit(0)
result=bpy.ops.export_scene.vrm(filepath=str(out/(name+'.vrm')),use_addon_preferences=False,armature_object_name=rig.name,export_gltf_animations=False)
assert result=={'FINISHED'} and (out/(name+'.vrm')).is_file(), result
print('BUILT',name,len(rigdata.bones),len(exprmap),flush=True)
