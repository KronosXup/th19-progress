"""Selector rollback on each CPU independently, including disappearing and reappearing references.
Every step checks the whole image and every handle lookup, not just visible flags."""
import sys
sys.path[:0]=['/judge','/libpy']
from panels_probe import *
def verify(seed,n):
    plan,cpus=start();expect=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():configure(c)
    r=keyed(seed,'selection-snapshots');counts=Counter();errors={}
    for j in range(n):
        b,table,children=family(r,j);red=r.randbytes(32)
        initial=bytearray(b)
        put(initial,TILES,0x10000);put(initial,OBJ+0x578,0x4000+j)
        for c in cpus.values():load_region(c,BASE,initial,red)
        def chain(sequence,baseline,branch):
            state=baseline
            for i,a in enumerate(sequence):
                state,lookup,_=expectation(state,table,children,a)
                want=record(state,lookup);expect.update(want)
                for m,c in cpus.items():
                    perform(c,a,j+i);got=record(observed(c,BASE,len(state),red),c.lookups)
                    hashes[m].update(got)
                    if got!=want:errors.setdefault(m,dict(window=j,action=hex(a),offset=mismatch(got,want),path=branch))
            return state
        before=chain([PANEL,PAIR if j&1 else HIDE,OVERLAY],initial,'prepare')
        saved={m:observed(c,BASE,len(before),red)for m,c in cpus.items()}
        actions=[ALL,HIDE_PANEL,PAIR,HIDE,OVERLAY,PANEL]
        direct=chain(actions,before,'authoritative')
        for m,c in cpus.items():load_region(c,BASE,saved[m],red)
        wrong=chain([CLEAR,HIDE_PANEL,ALL],before,'prediction')
        check(wrong!=direct,'prediction did not diverge')
        expected,lookup,_=expectation(before,table,children,ALL)
        for m,c in cpus.items():
            predicted=observed(c,BASE,len(before),red)
            for label,off,size in [('omitted_handles',TILES,40),('omitted_objects',OBJ,STRIDE*10)]:
                broken=bytearray(saved[m]);broken[off:off+size]=predicted[off:off+size]
                load_region(c,BASE,broken,red);perform(c,ALL,j)
                got=observed(c,BASE,len(before),red)
                check(got!=expected,'undetected partial restoration '+label)
                if label=='omitted_handles':check(c.lookups!=lookup,'should have detected the lost handles')
                counts[label]+=1
            load_region(c,BASE,saved[m],red)
        restored=chain(actions,before,'corrected')
        for m,c in cpus.items():
            check(restored==direct==observed(c,BASE,len(before),red),'final state diverged')
            counts['restored']+=1
    check(all(v==3*n for v in counts.values()) and len(counts)==3,'incomplete controls')
    check({v.hexdigest()for v in hashes.values()}=={expect.hexdigest()} and not errors,'differing steps')
    return dict(summary=dict(cases=n,windows=n,roots=7,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
        checks=counts,expected=expect.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},differences=errors)
if __name__=='__main__':print(json.dumps(verify(sys.argv[1],int(sys.argv[2]))))
