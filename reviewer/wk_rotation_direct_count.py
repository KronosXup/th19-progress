"""Independent direct calls for cuatro distinct entries. Full renderer/replay instrumentation stays in the separate supplemental probe."""
import sys
sys.path[:0]=['/judge','/libpy']
import spin_probe as s
import finder_probe as f
from bare import check,start
from collections import Counter
from hashlib import sha256
import json
def direct(seed,n):
    results={}; issues={}; actual={}; per_image={}
    for h in (s.ANGLES,s.PREA,s.SELECT,f.PLACE):
        key=hex(h); plan,cpus=start()
        hud=h==f.PLACE
        paths=Counter();dig={m:sha256() for m in cpus};wr={m:sha256() for m in cpus}
        for c in cpus.values():
            (f.configure if hud else s.init)(c,plan)
        before={m:c.calls for m,c in cpus.items()}
        done=0
        for j in range(n):
            if hud: case=f.H.fixture(seed,j,h)
            else: data,q=s.fixture(seed,j,h)
            row={}
            for m,c in cpus.items():
                last=c.calls
                if hud:
                    buf,trace=f.H.execute(c,h,case)
                    if m=='R':
                        check(buf==case[1],'retail projection')
                        paths.update(case[-1])
                    row[m]=(buf,trace);dig[m].update(buf+repr(trace).encode())
                else:
                    s.reload(c,data,q); z=s.single_step(c,h,j)
                    if m=='R':s.validate(data,q,h,z,paths)
                    row[m]=z;dig[m].update(s.quads.digest(z));wr[m].update(repr(z[-1]).encode())
                check(c.calls==last+1,'fixture made extra root calls')
            for m in 'AB':
                if row[m]!=row['R']:
                    diff=issues.setdefault(key,{}).setdefault(m,dict(first_case=j,total=0))
                    diff['total']+=1
            done+=1
        per_image[key]={m:c.calls-before[m] for m,c in cpus.items()}
        check(done==n and all(v==done for v in per_image[key].values()),'invocation balance')
        actual[key]=done;blocks={}
        for m,c in cpus.items():
            if hud: blocks[m]=c.seen(h,c.n)
            else:
                hit=sorted(c.steps[h]);seen={a+i for a,b in hit for i in range(b)}
                blocks[m]=dict(covered=len(seen),pdb=c.size[h],body=plan['procedures'][key]['length'],blocks=hit)
        hashes={m:d.hexdigest() for m,d in dig.items()}
        results[key]=dict(cases=done,blocks=blocks,models=['finite transforms and trigonometric library boundary'] if hud else ['material device endpoints','candidate portable trig'],failures=len(issues.get(key,{})),hashes=hashes,expected=hashes['R'],paths=paths,same_observed_blocks=blocks['A']==blocks['B']==blocks['R'])
        if not hud:results[key]['writes']={m:d.hexdigest() for m,d in wr.items()}
    return dict(summary=dict(cases=sum(actual.values()),roots=len(actual),invocations=sum(sum(r.values()) for r in per_image.values()),failures=len(issues)),observations=results,differences=issues,measured_calls=per_image)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))

