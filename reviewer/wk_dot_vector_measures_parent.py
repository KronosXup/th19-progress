"""Native parent calls distinguished from direct-observer counts."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from wk_dot_vector_measures_probe import ROOTS
import wk_dot_vector_guided_fixture as guidance
import wk_dot_vector_position_fixture as position
from collections import Counter
def run(seed):
    bad={};details={};calls=0
    for label,scenario,n in [('guidance',guidance,216),('position',position,144)]:
        _,cs=start();hits={m:Counter()for m in cs};hashes={m:hashlib.sha256()for m in cs};status=Counter()
        for m,c in cs.items():
            scenario.init(c);q=c.addr[0x625440];c.v.mem_protect(q &~4095,((q+0x22f4+4095)&~4095)-(q&~4095),UC_PROT_READ|UC_PROT_WRITE)
            roots={c.addr[h]:hex(h)for h in ROOTS}
            def hook(v,a,n,u,roots=roots,hit=hits[m]):
                if a in roots:hit[roots[a]]+=1
            c.v.hook_add(UC_HOOK_BLOCK,hook)
        indices=list(range(n));keyed(seed,label).shuffle(indices)
        for j in indices:
            row={m:scenario.one(c,j)for m,c in cs.items()}
            for m,z in row.items():
                trace,state,method,frames=z
                for frame in trace:
                    for blob in frame:hashes[m].update(blob)
                hashes[m].update(repr((state,method,frames)).encode())
                if m!='R'and z!=row['R']:
                    v=bad.setdefault(label,{}).setdefault(m,dict(first=j,failures=0));v['failures']+=1
            status['states']+=len(row['R'][0]);status['cases']+=1
        calls+=sum(c.calls for c in cs.values())
        details[label]=dict(cases=n,actual_calls={m:c.calls for m,c in cs.items()},nested={m:dict(v)for m,v in hits.items()},digests={m:v.hexdigest()for m,v in hashes.items()},observed_states=status['states'])
    return dict(summary=dict(roots=3,cases=sum(x['cases']for x in details.values()),invocations=calls,failures=len(bad)),differences=bad,details=details)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
