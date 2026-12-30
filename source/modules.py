"""Independent, original geometric style modules. No external meshes or model generation.
All model geometry created through the base engine mesh factory; common joints, local head
surface and skin weights remain authoritative. New modules can be added without changing rig/face.
"""
import math
from mathutils import Vector
def wardrobe(g,style,fit):
 M=g['M'];ell=g['ell'];capsule=g['capsule'];wardrobe=g['wardrobe'];body=g['body'];tw=g['torso_weights']
 w=1+.10*fit
 # Every outfit uses the base underwear/hip safety shell. No legacy jacket is drawn for alternatives.
 ell('Torso | undershell',(0,0,.80),(.225,.146,.211),M['skin'],body,exponent=.74,weightfn=tw)
 ell('Trousers | pelvis shell',(0,0,.579),(.245,.167,.095),M['bottom'],wardrobe,'hips',.71)
 ell('Neck',(0,0,1.08),(.108,.100,.113),M['skin'],body,'neck')
 if style=='jacket':
  ell('Jacket | rounded shell',(0,-.006,.82),(.268*w,.181*w,.245),M['top'],wardrobe,exponent=.71,weightfn=tw)
  ell('Hem | band',(0,-.008,.63),(.247*w,.179*w,.047),M['bottom'],wardrobe,'hips',.73)
  ell('Collar | ring',(0,0,1.015),(.139,.134,.040),M['trim'],wardrobe,'chest',.82)
  ell('Jacket zip',(0,-.188*w,.825),(.009,.011,.147),M['trim'],wardrobe,weightfn=tw)
  ell('Jacket pull',(0,-.205*w,.913),(.030,.013,.022),M['metal'],wardrobe,'chest',.8)
  ell('Pocket patch',(-.137*w,-.177*w,.81),(.063,.013,.046),M['trim'],wardrobe,'spine',.70)
 elif style=='hoodie':
  ell('Hoodie | loose body',(0,-.006,.802),(.283*w,.195*w,.253),M['top'],wardrobe,exponent=.67,weightfn=tw)
  # Hood is a soft collar shape behind/below head; actual three pieces visible in side/back.
  ell('Hood | folded back',(0,.125,1.021),(.177,.143,.113),M['top'],wardrobe,'chest',.68)
  for k in (-1,1):
   ell('Hood | seam '+str(k),(k*.115,.006,1.012),(.071,.108,.052),M['top'],wardrobe,'chest',.84)
   capsule('Drawstring '+str(k),(k*.060,-.169*w,.989),(k*.048,-.202*w,.873),.008,.008,M['trim'],wardrobe,'chest')
   ell('Drawstring tip '+str(k),(k*.048,-.202*w,.865),(.011,.010,.023),M['metal'],wardrobe,'chest',.67)
  ell('Kangaroo pouch',(0,-.181*w,.726),(.174*w,.047,.080),M['top'],wardrobe,'spine',.56)
  ell('Hoodie ribbed hem',(0,0,.622),(.259*w,.182*w,.046),M['top'],wardrobe,'hips',.66)
 elif style=='overalls':
  ell('T-shirt base',(0,0,.819),(.263*w,.179*w,.244),M['trim'],wardrobe,exponent=.70,weightfn=tw)
  ell('Bib overalls | lower body',(0,-.004,.664),(.252*w,.188*w,.112),M['bottom'],wardrobe,'hips',.75)
  ell('Bib | front',(0,-.17*w,.815),(.185*w,.041,.148),M['bottom'],wardrobe,exponent=.57,weightfn=tw)
  for k in (-1,1):
   ell('Suspender front '+str(k),(k*.137*w,-.155*w,.937),(.031,.037,.115),M['bottom'],wardrobe,'chest',.61,rotation=k*.13)
   ell('Suspender back '+str(k),(k*.113*w,.143*w,.941),(.029,.041,.116),M['bottom'],wardrobe,'chest',.65,rotation=-k*.27)
   ell('Bib buckle '+str(k),(k*.139*w,-.201*w,.878),(.026,.014,.025),M['metal'],wardrobe,'chest',.64)
  ell('Bib pocket',(0,-.208*w,.787),(.102,.018,.055),M['top'],wardrobe,'spine',.60)
  ell('Collar',(0,0,1.025),(.131,.125,.039),M['trim'],wardrobe,'chest',.84)
 elif style=='puffer_vest':
  ell('Long-sleeve base',(0,0,.82),(.256*w,.172*w,.244),M['trim'],wardrobe,exponent=.71,weightfn=tw)
  # Three overlapping short independent padded bands with continuous torso weights.
  for i,z in enumerate([.686,.814,.941]):
   ell('Padded vest panel '+str(i),(0,0,z),(.279*w,.203*w,.079),M['top'],wardrobe,exponent=.63,weightfn=tw)
  ell('Vest stand collar',(0,0,1.025),(.143,.135,.047),M['top'],wardrobe,'chest',.71)
  ell('Vest zipper',(0,-.208*w,.818),(.008,.009,.177),M['trim'],wardrobe,weightfn=tw)
  ell('Zip pull',(0,-.222*w,.915),(.018,.009,.023),M['metal'],wardrobe,'chest')
 elif style=='tee':
  ell('Tee | shell',(0,0,.82),(.261*w,.178*w,.244),M['top'],wardrobe,exponent=.75,weightfn=tw)
  ell('Crew neckline',(0,0,1.025),(.136,.129,.028),M['trim'],wardrobe,'chest',.86)
  ell('Tee | chest badge',(-.125,-.168*w,.893),(.047,.014,.040),M['trim'],wardrobe,'chest',.7)
 else:raise ValueError(style)
 # Sleeve profiles plus garments share the same humanoid bones but change geometry/coverage.
 for side,k in [('left',1),('right',-1)]:
  b=lambda n:side+n
  short=style in ('tee','overalls')
  sleeve=M['trim'] if style in ('overalls','puffer_vest') else M['top']
  r=1+.10*fit+(.08 if style=='hoodie' else 0)
  ell(side+' shoulder joint',(.25*k,0,1.00),(.112*r,.114*r,.114*r),sleeve,wardrobe,b('Shoulder'))
  if short:
   capsule(side+' short sleeve',(.26*k,0,1.0),(.39*k,0,1.0),.103*r,.097*r,sleeve,wardrobe,b('UpperArm'))
   ell(side+' sleeve edge',(.405*k,0,1.0),(.024,.099*r,.097*r),M['trim'],wardrobe,b('UpperArm'),.68)
   capsule(side+' bare upper arm',(.400*k,0,1.0),(.50*k,0,1.0),.083,.076,M['skin'],body,b('UpperArm'))
   ell(side+' elbow joint',(.51*k,0,1.0),(.076,.076,.076),M['skin'],body,b('LowerArm'))
   capsule(side+' bare forearm',(.515*k,0,1.0),(.74*k,0,1.0),.080,.063,M['skin'],body,b('LowerArm'))
  else:
   capsule(side+' sleeve upper',(.26*k,0,1.0),(.50*k,0,1.0),.104*r,.092*r,sleeve,wardrobe,b('UpperArm'))
   ell(side+' elbow joint',(.51*k,0,1.0),(.082*r,.086*r,.086*r),sleeve,wardrobe,b('LowerArm'))
   capsule(side+' sleeve forearm',(.515*k,0,1.0),(.71*k,0,1.0),.092*r,.081*r,sleeve,wardrobe,b('LowerArm'))
   ell(side+' cuff',(.725*k,0,1.0),(.034,.084*r,.083*r),M['trim'],wardrobe,b('LowerArm'),.72)
def hair(g,style,hv):
 M=g['M'];mesh=g['mesh'];ell=g['ell'];col=g['haircol'];W,D,H,Z,exp=(g[k] for k in ('W','D','H','Z','exp'))
 # Style-specific continuous scalp cap with different outline, not color/morph only.
 settings={'sweep':(1.94,.85,.12,.025,.032),'crop':(1.76,.82,.04,.017,.016),'bob':(2.25,1.37,.12,.042,.035),'buns':(1.97,1.10,.08,.021,.025),'curls':(1.92,1.03,.09,.038,.044)}
 back,rise,wave,pad,top=settings[style];factor=1+.05*hv
 verts=[];faces=[];N=64;K=20
 for j in range(K+1):
  for i in range(N):
   a=math.tau*i/N
   f=max(0,-math.sin(a));lim=back-rise*f+wave*f*math.sin(2*a+.6)
   t=.001+(lim-.001)*j/K;sx=math.sin(t)*math.cos(a);sy=math.sin(t)*math.sin(a);sz=math.cos(t)
   verts.append((math.copysign(abs(sx)**exp,sx)*(W+pad)*factor,math.copysign(abs(sy)**exp,sy)*(D+pad)*factor,Z+math.copysign(abs(sz)**exp,sz)*(H+top)*factor))
 for j in range(K):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;faces.append((a,b,b+N,a+N))
 faces.append(tuple(reversed(range(N))))
 mesh('Hair '+style+' | scalp',verts,faces,M['hair'],col,'head')
 if style=='sweep':
  ell('Hair | sweeping crest',(-.086,-.048,1.707+.027*hv),(.218*(1+.12*hv),.201,.104*(1+.27*hv)),M['hair'],col,'head',.84,-.22)
  ell('Hair | side curl',(.171,-.079,1.653+.014*hv),(.136,.168,.125*(1+.20*hv)),M['hair'],col,'head',.85,.46)
 elif style=='crop':
  for i,(x,y,z,s) in enumerate([(-.14,-.08,1.679,.102),(-.025,-.095,1.72,.117),(.106,-.066,1.69,.095)]):
   ell('Hair | short fringe '+str(i),(x,y,z+.012*hv),(s,.125,.047*(1+.28*hv)),M['hair'],col,'head',.77,-.25)
 elif style=='bob':
  for k in (-1,1):
   ell('Hair | jaw-length side '+str(k),(k*(W-.038),-.022,1.38),(.101*(1+.1*hv),.192,.251*(1+.10*hv)),M['hair'],col,'head',.83,k*.13)
   ell('Hair | curtain bang '+str(k),(k*.151,-.115,1.680),(.152,.136,.105),M['hair'],col,'head',.79,k*.39)
 elif style=='buns':
  for k in (-1,1):
   ell('Hair | bun base '+str(k),(k*.235,.055,1.718),(.129,.123,.092),M['hair'],col,'head',.85)
   ell('Hair | round bun '+str(k),(k*.281,.074,1.744+.02*hv),(.14*(1+.12*hv),.136,.137*(1+.14*hv)),M['hair'],col,'head')
   ell('Hair | parted fringe '+str(k),(k*.119,-.11,1.654),(.145,.151,.075),M['hair'],col,'head',.85,k*.29)
 elif style=='curls':
  # Intentional smooth sculpted chunky curls, not strands/particle simulation.
  for i in range(8):
   a=math.tau*i/8
   ell('Hair | curl rim '+str(i),(.229*math.cos(a),.154*math.sin(a),1.65+.025*hv),(.115,.110,.104*(1+.17*hv)),M['hair'],col,'head',.87,a*.4)
  for i,(x,y) in enumerate([(-.103,-.041),(.092,-.042),(0,.108)]):
   ell('Hair | curl crown '+str(i),(x,y,1.745+.02*hv),(.127,.123,.109*(1+.17*hv)),M['hair'],col,'head',.91)
def accessory(g,style):
 M=g['M'];col=g['wardrobe'];ell=g['ell'];mesh=g['mesh'];front=g['front'];W=g['W'];E=g['centerX']
 if style=='none':return
 if style=='round_glasses':
  # rings conform to front analytic head surface, independently editable.
  for k in (-1,1):
   cx=k*E;cz=1.445;rx=.074;rz=.077;verts=[];faces=[];N=48;K=8
   for i in range(N):
    t=math.tau*i/N;xx=cx+rx*math.cos(t);zz=cz+rz*math.sin(t)
    for j in range(K):
     u=math.tau*j/K;x=xx+.007*math.cos(u)*math.cos(t);z=zz+.007*math.cos(u)*math.sin(t)
     verts.append((x,front(x,z,.024)+.007*math.sin(u),z))
   for i in range(N):
    for j in range(K):faces.append((i*K+j,((i+1)%N)*K+j,((i+1)%N)*K+((j+1)%K),i*K+((j+1)%K)))
   mesh('Glasses | ring '+str(k),verts,faces,M['sole'],col,'head')
  ell('Glasses | bridge',(0,front(0,1.450,.021),1.450),(.081,.010,.009),M['sole'],col,'head',.75)
 elif style=='scarf':
  ell('Scarf | collar',(0,0,1.057),(.158,.150,.051),M['metal'],col,'neck',.72)
  ell('Scarf | overlap',(.071,-.177,1.025),(.065,.061,.055),M['metal'],col,'chest',.66)
  ell('Scarf | tail',(.072,-.232,.937),(.055,.035,.105),M['metal'],col,'chest',.62,rotation=.08)
 else:raise ValueError(style)
