"""Strict recipe extension for independently interchangeable geometry modules."""
import sys,re,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'upstream/character-engine/distribution/toviform'))
from customize_spec import validate as base_validate
CATALOG={
'hair':['sweep','crop','bob','buns','curls','artist_ponytail'],
'outfit':['jacket','hoodie','overalls','puffer_vest','tee','artist','collared_shirt'],
'accessory':['none','round_glasses','scarf'],'footwear':['classic','boots','sneakers']}
DEFAULTS={'hair':'sweep','outfit':'jacket','accessory':'none','footwear':'classic'}
def validate(recipe):
 if not isinstance(recipe,dict) or set(recipe)-{'name','colors','shapes','modules','fit','proportion'}:raise ValueError('Unknown recipe fields')
 r=base_validate({k:v for k,v in recipe.items() if k not in ('modules','fit','proportion')})
 m=recipe.get('modules',{})
 if not isinstance(m,dict):raise ValueError('Modules must be a dictionary')
 for k,v in m.items():
  if k not in CATALOG or v not in CATALOG[k]:raise ValueError(f'Unknown module {k}:{v}')
 r['modules']={**DEFAULTS,**m}
 fit=recipe.get('fit',0)
 if type(fit) not in (int,float) or not -1<=fit<=1:raise ValueError('Fit must be between -1 and 1')
 r['fit']=fit
 proportion=recipe.get('proportion',0)
 if type(proportion) not in (int,float) or not 0<=proportion<=1:raise ValueError('Proportion must be 0..1')
 r['proportion']=proportion
 return r
