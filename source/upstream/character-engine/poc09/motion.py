"""Standard humanoid joint stress poses. Angles are local deltas in rest-world axes."""
import math,json
from mathutils import Euler,Vector,Matrix
def R(axis,deg):return Matrix.Rotation(math.radians(deg),3,axis)
def apply(rig,pose,drop=0,shift=0):
    for b in rig.pose.bones:
        rest=b.bone.matrix_local.to_3x3()
        b.rotation_mode='QUATERNION'
        b.rotation_quaternion=(rest.inverted()@pose.get(b.name,Matrix.Identity(3))@rest).to_quaternion()
        b.location=rest.inverted()@Vector((shift,0,drop)) if b.name=='hips' else (0,0,0)
def position(label,t=0):
    d={}
    drop=shift=0
    for side,k in [('left',1),('right',-1)]:
        d[side+'UpperArm']=R('Y',k*68)
        d[side+'LowerArm']=R('Z',-k*8)
        if label=='raise' and k==1:
            d[side+'Shoulder']=R('Y',-13)
            d[side+'UpperArm']=R('Z',-33)@R('Y',-34)
            d[side+'LowerArm']=R('Z',-21)@R('Y',-16)
        if label=='elbow':
            d[side+'UpperArm']=R('Y',k*58)
            d[side+'LowerArm']=R('Z',-k*96)
        if label=='waist':
            d['spine']=R('Z',18)
            d['chest']=R('Z',21)
            d['neck']=R('Z',-10)
            d[side+'UpperArm']=R('Y',k*51)
            d[side+'LowerArm']=R('Z',-k*41)
        if label=='sit':
            drop=-.272
            d[side+'UpperLeg']=R('Z',k*9)@R('X',-86)
            d[side+'LowerLeg']=R('X',88)
            d[side+'UpperArm']=R('X',-15)@R('Y',k*57)
            d[side+'LowerArm']=R('Z',-k*53)
            d['spine']=R('X',4)
        if label=='walk':
            a=t*math.tau+(0 if k==1 else math.pi)
            swing=math.cos(a)
            lift=max(0,-math.sin(a))
            hip=-21*swing-22*lift
            knee=6+42*lift**2+7*max(0,math.sin(a*2))
            d[side+'UpperLeg']=R('X',hip)
            d[side+'LowerLeg']=R('X',knee)
            d[side+'Foot']=R('X',-hip-knee+13*lift)
            d[side+'UpperArm']=R('X',23*swing)@R('Y',k*69)
            d[side+'LowerArm']=R('Z',-k*(13-7*swing))
            d['hips']=R('Z',-4*math.cos(t*math.tau))
            d['chest']=R('Z',10*math.cos(t*math.tau))
            d['head']=R('Z',-5*math.cos(t*math.tau))
            shift=.023*math.sin(t*math.tau)
            drop=-.04*math.cos(t*math.tau)**2
    if label=='bind':d={}
    return d,drop,shift
def preview(ctx):
    rig=ctx['rig']
    shot=ctx['shoot']
    view=ctx['view']
    mode=ctx['args'][2]
    if mode=='poses':
        for key in ('bind','stand','raise','elbow','waist','sit','walk'):
            apply(rig,*position(key))
            for az in ([0,55] if key!='bind' else [0]):
                view(az,.86 if key!='sit' else .63,1.94 if key!='sit' else 1.62)
                shot(key+str(az))
    elif mode in ['show','talk']:
        from pathlib import Path
        import bpy
        S=ctx['S']
        S.render.resolution_x=S.render.resolution_y=720
        S.render.image_settings.compression=12
        if mode=='talk':
            clip=json.loads(Path(ctx['args'][3]).read_text())['frames']
        times=[(0,'stand'),(12,'stand'),(30,'raise'),(43,'raise'),(61,'elbow'),(74,'elbow'),(91,'waist'),(106,'waist'),(128,'sit'),(146,'sit'),(169,'stand'),(176,'stand')]
        for f in range(100 if mode=='talk' else 250):
            S.frame_set(f+1)
            if mode=='talk':
                row=clip[f]
                a=row['act']
                jaw,stretch,purse=row['art']
                vowel='u' if purse>.87 else 'o' if purse>.42 else 'a' if jaw>.54 else 'i' if jaw<.29 else 'e'
                limit={'a':.88,'i':.23,'u':.34,'e':.48,'o':.62}[vowel]
                ctx['expression'](**{vowel:min(1,jaw/limit),'blink_l':a['blinkLeft'],'blink_r':a['blinkRight'],'joy':a['happy'],'sorrow':a['sad'],'angry':a['angry'],'fun':a['surprised']})
                q,drop,shift=position('stand')
                yaw,pitch,roll=row['pose']
                q['head']=Euler(tuple(math.radians(x) for x in (pitch,roll,yaw))).to_matrix()
                view(0,1.309,.885)
            else:
                blink=max([0]+[1-abs(f-i)/3 for i in [9,54,115,160,214]])
                ctx['expression'](blink=blink,joy=.47*max(0,1-abs(f-36)/34))
                if f<=176:
                    i=next(i for i in range(1,len(times)) if times[i][0]>=f)
                    (lo,la),(hi,lb)=times[i-1:i+1]
                    a,da,_=position(la)
                    b,db,_=position(lb)
                    t=(f-lo)/(hi-lo)
                    t=t*t*(3-2*t)
                    q={n:a.get(n,Matrix.Identity(3)).lerp(b.get(n,Matrix.Identity(3)),t) for n in set(a)|set(b)}
                    drop=da*(1-t)+db*t
                    shift=0
                    view(12+30*math.sin(math.pi*f/176)**2,.843+drop*.52,1.924+drop*.83)
                else:
                    t=(f-187)/30
                    q,drop,shift=position('walk',t)
                    u=min(1.,(f-176)/11)
                    u=u*u*(3-2*u)
                    start=position('stand')[0]
                    q={n:start.get(n,Matrix.Identity(3)).lerp(m,u) for n,m in q.items()}
                    drop*=u
                    shift*=u
                    view(12+46*min(1.,(f-176)/55),.845,1.94)
            apply(rig,q,drop,shift)
            if mode=='show':
                # Keep the support foot on the floor using the evaluated sole, including importer rest changes.
                bpy.context.view_layer.update()
                dg=bpy.context.evaluated_depsgraph_get()
                feet=[ob.evaluated_get(dg) for ob in S.objects if ob.name in ('Sole','Sole.001')]
                assert len(feet)==2
                low=min((ob.matrix_world@v.co).z for ob in feet for v in ob.data.vertices)
                apply(rig,q,drop-.0079-low,shift)
            for b in rig.pose.bones:
                b.keyframe_insert(data_path='rotation_quaternion',frame=f+1)
                if b.name=='hips':b.keyframe_insert(data_path='location',frame=f+1)
            for me in bpy.data.meshes:
                if me.shape_keys:
                    for key in list(me.shape_keys.key_blocks)[1:]:key.keyframe_insert(data_path='value',frame=f+1)
            cam=S.camera
            for k in ['location','rotation_euler']:cam.keyframe_insert(data_path=k,frame=f+1)
            cam.data.keyframe_insert(data_path='ortho_scale',frame=f+1)
        S.frame_end=f+1
        S.frame_start=1
        S.frame_set(1)
        S.render.filepath=str(ctx['folder']/'f_####')
        bpy.ops.render.render(animation=True)
    else:raise ValueError(mode)
