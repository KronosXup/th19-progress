"""Record separate input domains and traces for the launch and its scheduler.
Call the real continuation, including the Motion, animation, region and listener path."""
import sys
sys.path[:0]=['/judge','/libpy']
from launch_listener_probe import *
def direct(seed,n):
    p,cs=start();obs={};bad={}
    keys={SEND,BEGIN,TAKE,SCHEDULE}|{k for k in ARC.values()if k}
    for c in cs.values():connected(c,p,keys)
    for i,(entry,route)in enumerate(((BEGIN,20),(SEND,22))):
        h=hex(entry);hashes={m:hashlib.sha256() for m in cs};paths=Counter()
        for c in cs.values():c.covered[entry].clear()
        for j in range(n):
            fixture=request(seed,j+i*31,entry,route)
            for m,c in cs.items():
                got=play_chain(c,fixture);hashes[m].update(trace_hash(got))
                if m=='R':
                    truth=got;verify_chain(got,fixture)
                    paths.update(t[0]for t in got[1])
                    paths['source_'+str(fixture[-1]['orientation'])]+=1
                elif got!=truth:
                    row=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=j,reason=reason(truth,got)))
                    row['n']+=1
        blocks={}
        for m,c in cs.items():
            code=c.covered[entry]
            blocks[m]=dict(body=c.body[entry],blocks=sorted(code),covered=len({k for a,b in code for k in range(a,a+b)}))
        tags=list(p['procedures'][h]['details'].get('models',[]))
        if entry==SEND:tags=['Actual compiled 54E960 and active callbacks. Selected card routes, normal pool, bounded listener table, thread and lock primitives. Cleanup and unselected callbacks not covered.']
        obs[h]=dict(cases=n,failures=sum(v['n']for v in bad.get(h,{}).values()),paths=paths,
            models=tags,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
            hashes={m:r.hexdigest()for m,r in hashes.items()},expected=hashes['R'].hexdigest())
    return dict(summary=dict(cases=n*2,invocations=sum(c.calls for c in cs.values()),roots=2,
        failures=sum(v['failures']for v in obs.values())),observations=obs,differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
