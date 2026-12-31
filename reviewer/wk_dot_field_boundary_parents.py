"""Independent full native parent traces and actual nested boundary entry counts."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE
import wk_dot_field_boundary_reentry_fixture as reentry
import wk_dot_field_boundary_wall_fixture as wall
from wk_dot_field_boundary_probe import ROOTS
def execute(seed):
    details={};bad={}
    for label,scenario,n in [('reentry',reentry,240),('wall',wall,512)]:
        _,cs=start();dig={m:hashlib.sha256()for m in cs};nested={m:Counter()for m in cs};states={m:Counter()for m in cs}
        for m,c in cs.items():
            scenario.init(c)
            if label=='reentry':
                q=c.addr[0x625440];c.v.mem_protect(q&~4095,((q+0x22f4+4095)&~4095)-(q&~4095),UC_PROT_READ|UC_PROT_WRITE)
            for a in ROOTS:
                addr=c.addr[a]
                def hit(v,pc,n,unused,a=a,counts=nested[m]):counts[hex(a)]+=1
                c.v.hook_add(UC_HOOK_CODE,hit,begin=addr,end=addr)
        indices=list(range(n));keyed(seed,label).shuffle(indices)
        for j in indices:
            rows0={m:scenario.one(c,j)for m,c in cs.items()}
            for m,z in rows0.items():
                dig[m].update(repr(z).encode())
                if m!='R'and z!=rows0['R']:bad.setdefault(label,{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
                if label=='reentry':
                    traces,s,edge,checkdir=z;states[m]['states']+=len(traces);states[m]['offscreen']+=int(edge!=0);states[m]['checkdir']+=int(checkdir);states[m]['removed']+=int(any(x==0xffffffff for x,_,_ in s))
                else:
                    states[m]['states']+=len(z);states[m]['hit']+=int(get(z[1][1],0xae8+4*0x50+0x34)>0);states[m]['expired']+=int(z[-1][0]==1)
        details[label]=dict(cases=n,actual={m:c.calls for m,c in cs.items()},nested_calls={m:dict(v)for m,v in nested.items()},states={m:dict(v)for m,v in states.items()},digests={m:v.hexdigest()for m,v in dig.items()})
    return dict(summary=dict(roots=2,cases=sum(v['cases']for v in details.values()),invocations=sum(sum(v['actual'].values())for v in details.values()),failures=len(bad)),differences=bad,details=details,scope='Actual field frame and reflection callers. Record original and candidate nested entries separately even where one build inlines a helper.')
if __name__=='__main__':print(json.dumps(execute(sys.argv[1])))
