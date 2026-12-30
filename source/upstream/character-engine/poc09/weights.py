"""T-pose conversion and standard normalised vertex groups, in source drawing units."""
import math
from mathutils import Matrix,Vector
def ramp(x,a,b):
    u=min(1.,max(0.,(x-a)/(b-a)))
    return u*u*(3-2*u)
def blend(a,b,w):
    return {a:1-w,b:w}
def weights(section,n,x,y,z,side):
    d=abs(x)
    if section=='07':return {side+'Foot':1.}
    if section=='06' or n.startswith('leg.'):
        hip=ramp(z,3.34,4.18)
        if hip>0:
            # Keep the centre seam continuous while the thighs flex in opposite directions.
            t=ramp(x,-.29,.29)
            a=(1-hip)*(.52+.48*ramp(d,.02,.31)) if z>3.42 else (1-hip)
            return {'hips':1-a,'leftUpperLeg':a*t,'rightUpperLeg':a*(1-t)}
        if z<1.1:return blend(side+'Foot',side+'LowerLeg',ramp(z,.58,1.08))
        return blend(side+'LowerLeg',side+'UpperLeg',ramp(z,1.88,2.74))
    if n in ('Torso','Pullover','Mock neck','Ribbed hem'):
        if z<4.78:return blend('hips','spine',ramp(z,4.04,4.78))
        if z<5.5:return blend('spine','chest',ramp(z,4.78,5.46))
        if z>5.91:return blend('chest','neck',ramp(z,5.91,6.38))
        return blend('chest',side+'Shoulder',.36*ramp(d,.34,.76)*ramp(z,5.50,5.87))
    if n.startswith(('Hand.','arm.','Bell sleeve','Cuff')):
        if d>2.15:return blend(side+'LowerArm',side+'Hand',ramp(d,2.39,2.78))
        if d>1.12:return blend(side+'UpperArm',side+'LowerArm',ramp(d,1.29,2.05))
        return blend(side+'Shoulder',side+'UpperArm',ramp(d,.39,.90))
    return {'head':1.}
def skin(o):
    section=o.users_collection[0].name[:2]
    me=o.data
    n=o.name
    if section in ('01','02','03') or n=='Speech':
        o.vertex_groups.new(name='head').add(list(range(len(me.vertices))),1.,'REPLACE')
        return
    sign=1 if sum(v.co.x for v in me.vertices)>0 else -1
    if n.startswith(('Hand.','arm.','Bell sleeve','Cuff')):
        pt=Vector((sign*.69,0,5.71))
        me.transform(Matrix.Translation(pt)@Matrix.Rotation(math.radians(-sign*64),4,'Y')@Matrix.Translation(-pt))
    groups={}
    for v in me.vertices:
        if n=='Torso' and v.co.z<4.30:
            v.co.z=4.30+(v.co.z-4.30)*.27
        if n.startswith('leg.') and v.co.z>3.23:
            v.co.z=3.23+(v.co.z-3.23)*.45
        x,y,z=v.co
        side='left' if (x>0 if section=='06' or n=='Pullover' or n=='Torso' else sign>0) else 'right'
        values=weights(section,n,x,y,z,side)
        assert abs(sum(values.values())-1.)<1e-6
        for bone,w in values.items():
            if w<=0:continue
            if bone not in groups:groups[bone]=o.vertex_groups.new(name=bone)
            groups[bone].add([v.index],w,'REPLACE')
