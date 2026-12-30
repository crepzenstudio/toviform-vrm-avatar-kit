"""Safe partial recipe amendment. AI maps ordinary language to a validated patch.
This script does not call an LLM, store credentials, or silently change unrelated fields.
"""
import json,sys
from pathlib import Path
from modular_spec import validate
def amend(base,patch):
    result=validate(base)
    for k,v in patch.items():
        if k in ('colors','shapes','modules'):
            if not isinstance(v,dict):raise ValueError(k)
            result[k].update(v)
        elif k in ('name','fit','proportion'):result[k]=v
        else:raise ValueError(k)
    return validate(result)
if __name__=='__main__':
    base,prompt,patch,out=map(Path,sys.argv[1:])
    result=amend(json.loads(base.read_text()),json.loads(patch.read_text()))
    if out.exists():raise FileExistsError(out)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('Prompt:',prompt.read_text(),'\nValidated recipe:',json.dumps(result))
