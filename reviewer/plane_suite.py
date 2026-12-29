"""Include the original 5 input families, servicing and checking 6 newly added entries separately."""
import sys
sys.path[:0]=['/judge','/libpy']
from interpolation_probe import *
import plane_fp as p
def run(seed,count):
    plan,cpus=start()
    for c in cpus.values():
        c.bad=[]
        c.v.hook_add(UC_HOOK_MEM_WRITE,guard,c)
    obs={};diff={}
    for h,row in plan['procedures'].items():
        if int(h,16) in p.EXTRA:continue
        a=int(h,16);r=keyed(seed,h);k=row['details']['kind']
        hashes={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256()
        paths=Counter();fails=0
        for j in range(count):
            src,out,args,span,pattern=model(r,k,j);paths[pattern]+=1;expected.update(out)
            for m,c in cpus.items():
                c.end=BASE+O+span;c.write(BASE,src);c.call(a,BASE+O,args=args,clobber=j)
                now=c.read(BASE,len(src));hashes[m].update(now)
                if now!=out or c.bad:
                    fails+=1
                    diff.setdefault(h,{}).setdefault(m,dict(case=j,first=mismatch(out,now),unexpected_writes=c.bad[:2]))
                    c.bad.clear()
        seen={m:c.seen(a,row['length'] if m=='R' else c.img.procs[c.addr[a]][0][1])for m,c in cpus.items()}
        obs[h]=dict(cases=count,models=[],failures=fails,paths=paths,image_blocks=seen,
            expected=expected.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
            same_observed_blocks=all(seen['R']['blocks']==seen[m]['blocks']for m in 'AB'))
    return dict(observations=obs,differences=diff,summary=dict(roots=len(obs),cases=len(obs)*count,invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in obs.values()),models=[]))

def joint(seed,prior,n):
    initial=run(seed,prior)
    added=p.direct(seed,n)
    obs=initial['observations']|added['observations']
    summary=Counter()
    for section in (initial,added):
        summary.update({k:section['summary'][k]for k in ('cases','roots','invocations','failures')})
    check(summary['roots']==len(obs) and obs.keys()==load('plan')['procedures'].keys(),'unobserved entries')
    return dict(summary=summary,observations=obs,differences=initial['differences']|added['differences'],parts=[initial['summary'],added['summary']])
if __name__=='__main__':print(json.dumps(joint(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
