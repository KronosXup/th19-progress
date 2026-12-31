"""Versioned strict native-symbol gate. Only the identity resolver changes.
Execute the immutable original full-interval gate and immutable repeated-helper gate.
"""
import sys,json,copy,contextlib,io
sys.path[:0]=['/judge','/libpy']
import inspect_bounds as frozen
import inspect_module
from native_identity import mapped,identify,rtti
from gate133 import Image,check
from pathlib import Path
def inspect():
    plan=frozen.load('plan');s=plan.get('native_entries',{})
    check(s,'explicit native cohort')
    frozen.mapped=mapped
    inspect_module.mapped=mapped
    result=frozen.inspect()
    ref=Image(Path('/reference/original.exe'))
    controls=0;identities={}
    for m in 'AB':
        img=Image(Path('/artifacts/trial'+m),'battle',m);labels,local=identify(img,plan,ref)
        identities[m]={}
        for h,v in s.items():
            a=int(h,16);q=img.symbols[v['linked_vtable']];p=local[a];t=int(v['retail_vtable'],16)
            check(labels[h]==v['symbol']and img.ptr(q+v['slot']*4)==p,'actual exact virtual slot')
            identities[m][h]=dict(symbol=labels[h],pdb=img.procs[p],rva=hex(p-img.base),retail_vtable=v['retail_vtable'],linked_vtable=hex(q),slot=v['slot'],retail_type=rtti(ref,t),linked_type=rtti(img,q))
            # Actual rejected altered identity declarations against actual PDB and vtables.
            for k,bad in [('slot',(v['slot']+1)%6),('retail_type',v['retail_type']+'wrong'),('linked_type',v['linked_type']+'wrong'),('pdb_name',v['pdb_name']+'wrong'),('symbol','?missingNativeIdentity@@YAXXZ')]:
                trial=copy.deepcopy(plan);trial['native_entries'][h][k]=bad
                try:identify(img,trial,ref)
                except ValueError:controls+=1
                else:raise ValueError('wrong native identity accepted '+h+' '+k)
    result['native_identity']=dict(roots=identities,rejected_controls=controls)
    return result
if __name__=='__main__':print(json.dumps(inspect(),allow_nan=False))
