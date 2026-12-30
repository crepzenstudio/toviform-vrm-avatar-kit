"""New original modular designs. No private geometry or images used."""
import math
from mathutils import Vector
def lock(g,name,points,radii,material,col):
    # tapered elliptical strands along cubic sample path, tangent frames; all one head joint.
    V=[Vector(p) for p in points];N=22;K=18;verts=[];faces=[]
    for j in range(N+1):
        t=j/N;a=(1-t)**3*V[0]+3*(1-t)**2*t*V[1]+3*(1-t)*t*t*V[2]+t**3*V[3]
        tangent=(-3*(1-t)**2*V[0]+(3*(1-t)**2-6*t*(1-t))*V[1]+(6*t*(1-t)-3*t*t)*V[2]+3*t*t*V[3]).normalized()
        u=tangent.cross(Vector((0,1,0))).normalized()
        if u.length<.1:u=tangent.cross(Vector((1,0,0))).normalized()
        v=tangent.cross(u).normalized()
        width=(.29+.71*math.sin(math.pi*(.10+.90*t))**.65)*(1-.52*t)
        if j==N:width=.035
        for k in range(K):
            th=math.tau*k/K;verts.append(tuple(a+u*(radii[0]*width*math.cos(th))+v*(radii[1]*width*math.sin(th))))
    for j in range(N):
        for k in range(K):
            a=j*K+k;b=j*K+(k+1)%K;faces.append((a,b,b+K,a+K))
    faces.extend([tuple(reversed(range(K))),tuple(N*K+k for k in range(K))])
    g['mesh'](name,verts,faces,material,col,'head')
def artist_hair(g,hv):
    # Original flowing sweep, tied at nape. Parted cap stays behind face.
    import modules
    M=g['M'];col=g['haircol'];ell=g['ell']
    modules.hair(g,'crop',.20)
    for ob in list(col.objects):
        if ob.name.startswith('Hair | short fringe'):g['bpy'].data.objects.remove(ob,do_unlink=True)
    for i,(start,end) in enumerate([
        ((.128,-.030,1.760),(-.253,-.217,1.433)),
        ((.073,-.077,1.785),(-.293,-.174,1.475)),
        ((.020,.010,1.794),(-.318,-.107,1.502)),
        ((-.045,.100,1.775),(-.320,.005,1.459)),
        ((.168,-.019,1.746),(.279,-.135,1.460)),
        ((.220,.066,1.719),(.303,.005,1.415))
    ]):
        s=Vector(start);e=Vector(end);d=e-s
        p1=s+Vector((d.x*.33,-.10,.035));p2=e+Vector((-d.x*.32,-.018,.085))
        lock(g,'Hair | sculpted sweep %02d'%i,[s,p1,p2,e],(.113*(1+.15*hv),.083),M['hair'],col)
    # A contained rear tied tuft, visible in silhouette but not touching torso.
    ell('Hair | nape gather',(0,.245,1.278),(.102,.083,.109),M['hair'],col,'head',.87)
    ell('Hair | tie',(0,.292,1.258),(.062,.052,.045),M['sole'],col,'head',.79)
    lock(g,'Hair | ponytail',[(0,.296,1.265),(.015,.361,1.239),(.070,.366,1.150),(.049,.337,1.12)],(.102,.087),M['hair'],col)
def artist_wardrobe(g,style,fit):
    M=g['M'];ell=g['ell'];cap=g['capsule'];col=g['wardrobe'];body=g['body'];tw=g['torso_weights'];w=1+.07*fit
    # Geometry not textures: knit collar, lapels, panels, sleeve seams.
    ell('Torso | undershell',(0,0,.80),(.225,.146,.211),M['skin'],body,exponent=.74,weightfn=tw)
    ell('Trousers | pelvis shell',(0,0,.579),(.225,.152,.095),M['bottom'],col,'hips',.71)
    ell('Neck',(0,0,1.08),(.108,.100,.113),M['skin'],body,'neck')
    if style=='artist':
        ell('Knit | inner shell',(0,0,.82),(.235,.164,.236),M['sole'],col,exponent=.74,weightfn=tw)
        ell('Knit | high collar',(0,0,1.063),(.127,.12,.086),M['sole'],col,'neck',.77)
        for x in (-.069,-.046,-.023,0,.023,.046,.069):
            ell('Knit | subtle rib',(x,-.166+.005*abs(x)/.069,.81),(.007,.006,.149),M['sole'],col,weightfn=tw)
        for k in (-1,1):
            ell('Jacket | side panel '+str(k),(k*.137,.006,.818),(.133*w,.181,.245),M['top'],col,exponent=.64,weightfn=tw)
            ell('Jacket | lapel '+str(k),(k*.093,-.180,.931),(.038,.016,.112),M['top'],col,'chest',.69,rotation=k*.35)
            ell('Jacket | flap '+str(k),(k*.177,-.167,.734),(.061,.016,.023),M['top'],col,'spine',.56)
            ell('Jacket | snap '+str(k),(k*.107,-.195,.895),(.013,.009,.013),M['metal'],col,'chest')
        # Pendant and delicate cable on the front, no copied insignia.
        for k in (-1,1):cap('Necklace | chain '+str(k),(k*.075,-.126,1.025),(0,-.187,.884),.004,.004,M['trim'],col,'chest')
        ell('Necklace | pendant',(0,-.186,.867),(.021,.008,.025),M['metal'],col,'chest',.85)
    elif style=='collared_shirt':
        ell('Shirt | fitted body',(0,0,.817),(.251*w,.173,.237),M['top'],col,exponent=.75,weightfn=tw)
        for k in (-1,1):
            ell('Shirt | fold collar '+str(k),(k*.071,-.128,1.011),(.062,.04,.058),M['top'],col,'chest',.62,rotation=k*.52)
        ell('Shirt | placket',(0,-.174,.817),(.025,.012,.178),M['top'],col,weightfn=tw)
        for z in (.935,.857,.779,.701):ell('Shirt | button',(0,-.190,z),(.010,.007,.010),M['trim'],col,weightfn=tw)
        ell('Shirt | pocket',(-.133,-.168,.877),(.050,.012,.055),M['top'],col,'chest',.63)
    for side,k in [('left',1),('right',-1)]:
        b=lambda n:side+n
        ell(side+' shoulder joint',(.25*k,0,1.00),(.104*w,.105,.105),M['top'],col,b('Shoulder'))
        cap(side+' sleeve upper',(.26*k,0,1.),(.50*k,0,1.),.098,.088,M['top'],col,b('UpperArm'))
        ell(side+' elbow joint',(.51*k,0,1.),(.083,.083,.083),M['top'],col,b('LowerArm'))
        cap(side+' sleeve forearm',(.515*k,0,1.),(.71*k,0,1.),.087,.073,M['top'],col,b('LowerArm'))
        ell(side+' cuff',(.725*k,0,1.),(.031,.078,.076),M['top'],col,b('LowerArm'),.73)
        ell(side+' cuff button',(.726*k,-.078,1.0),(.009,.006,.009),M['metal'] if style=='artist' else M['trim'],col,b('LowerArm'))
def footwear(g,style,k,side):
    M=g['M'];ell=g['ell'];cap=g['capsule'];col=g['wardrobe'];b=lambda n:side+n
    if style=='boots':
        ell(side+' shoe shaft',(.145*k,0,.181),(.107,.114,.119),M['shoes'],col,b('Foot'),.71)
        ell(side+' shoe collar',(.145*k,0,.26),(.112,.123,.024),M['shoes'],col,b('Foot'),.61)
        for j,z in enumerate([.126,.155,.184]):ell(side+' shoe buckle '+str(j),(.145*k,-.108,z),(.06,.011,.009),M['sole'],col,b('Foot'),.68)
    elif style=='sneakers':
        for i in range(3):
            ell(side+' shoe lace '+str(i),(.145*k,-.093-i*.023,.185-i*.009),(.066,.012,.009),M['trim'],col,b('Foot'),.65)
        ell(side+' shoe heel patch',(.145*k,.116,.12),(.071,.016,.050),M['trim'],col,b('Foot'),.65)
def proportions(g,r):
    # Transform mesh & each morph and mapped bones consistently, never edit original.
    if r==0:return
    bpy=g['bpy'];rig=g['rig'];C=g['C'];neck=1.15
    headscale=1-.23*r;bodyscale=1+.11*r;slim=1-.10*r
    def headp(co):return (co.x*headscale,co.y*headscale,neck*bodyscale+(co.z-neck)*headscale)
    def bodyp(co):return (co.x*slim,co.y*slim,co.z*bodyscale)
    for ob in list(g['S'].objects):
        if ob.type!='MESH':continue
        ishead=(ob.vertex_groups.get('head') is not None)
        fn=headp if ishead else bodyp
        if ob.data.shape_keys:
            for key in ob.data.shape_keys.key_blocks:
                for v in key.data:v.co=fn(v.co)
        for v in ob.data.vertices:v.co=fn(v.co)
    C.view_layer.objects.active=rig
    bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for bone in rig.data.edit_bones:
        fn=headp if bone.name=='head' else bodyp
        bone.head=fn(bone.head);bone.tail=fn(bone.tail)
    bpy.ops.object.mode_set(mode='OBJECT');C.view_layer.update()
