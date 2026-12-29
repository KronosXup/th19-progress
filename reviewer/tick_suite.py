"""Exact original six-entry suite plus guarded callers in the same pair of executable images."""
import sys
sys.path[:0]=['/judge','/libpy']
from input_probe import *
import pair_events_probe as events
import tick_probe as ticks
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    check(set(plan['procedures'])=={hex(a)for a in (*IDS,*events.EXTRA,*ticks.EXTENDED)},'incomplete list')
    for c in cpus.values():guard(c)
    for a in IDS:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);bad=0;branches=Counter()
        ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
        for j in range(n):
            before,after,params,ans,kind=build_case(r,j,a,src)
            branches[kind]+=1;ref.update(after+(word(ans)if ans is not None else b''))
            for m,c in cpus.items():
                c.write(ORIGIN,before);value=c.call(a,**params,clobber=j,limit=80000)
                result=c.read(ORIGIN,SIZE)
                hashes[m].update(result+(word(value)if ans is not None else b''))
                if result!=after or (ans is not None and ans!=value)or c.bad:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,branch=kind,offset=mismatch(after,result),returned=value,wanted=ans,escaped=c.bad[:3]))
                    c.bad.clear()
        seen={}
        for m,c in cpus.items():
            def length(k):
                if m!='R':return c.img.procs[c.addr[k]][0][1]
                return 346 if k==CLEAR else plan['procedures'][hex(k)]['length']
            seen[m]=c.seen(a,length(a),[(k,length(k))for k in (PRIME,CLEAR)]if a==RESET else [])
        if a==PUSH:check({'tail_full','front_full','duplicate','tail_empty','front_empty'}<=branches.keys(),'missing queue cases')
        obs[h]=dict(cases=n,failures=bad,models=[],paths=branches,blocks=seen,expected=ref.hexdigest(),
            hashes={m:q.hexdigest()for m,q in hashes.items()},same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(observations=obs,differences=errors,summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())))

def joint(seed,n,k,tick):
    base=run(seed,n)
    extension=events.evaluate(seed,k)
    callers=ticks.run(seed,tick)
    counts=Counter(base['summary']);counts.update(extension['summary']);counts.update(callers['summary'])
    obs=base['observations']|extension['observations']|callers['observations']
    check(len(obs)==counts['roots'] and obs.keys()==load('plan')['procedures'].keys(),'missing pair event')
    q=obs[hex(events.CONSUME)]
    check(q['stats']['alloc'] and q['stats']['notify'] and all(v in q['paths']for v in ('empty_first','empty_second','too_early','inactive','other_side')),'insufficient coverage')
    for a in (ticks.PUMP,ticks.FINAL):
        check(obs[hex(a)]['stats']['restore_selection']>0,'untested backup path')
    return dict(summary=counts,observations=obs,differences=base['differences']|extension['differences']|callers['differences'],parts=[base['summary'],extension['summary'],callers['summary']])
if __name__=='__main__':print(json.dumps(joint(sys.argv[1],*map(int,sys.argv[2:]))))
