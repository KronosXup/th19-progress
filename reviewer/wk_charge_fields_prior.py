"""Replay all original charge tests from charge_probe, with the historical root order.
Run the real beam, rotation and satellite/center query checks in the same binary."""
import sys
sys.path[:0]=['/judge','/libpy']
from charge_probe import *
import wk_rotation_probe as beams
import wk_aura_seven_probe as satellite
BASELINES=['0x416f10', '0x417a10', '0x418690', '0x419550', '0x41fce0', '0x41fdc0', '0x4264d0', '0x4265b0', '0x4266d0', '0x42a1b0', '0x42a290', '0x4d44e0']
def run(seed,n,extra=False):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():init(c)
    original={k:plan['procedures'][k]for k in BASELINES}
    for h,row in ({hex(BASIC):dict(length=100)}if extra else original).items():
        a=int(h,16);r=keyed(seed,h);src=r.randbytes(SIZE)
        digest=hashlib.sha256();scores={m:hashlib.sha256()for m in cpus};bad=0;paths=Counter()
        hooks={};lens={}
        for m,c in cpus.items():
            p=c.addr[a];lens[m]=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+lens[m]-1)
        for j in range(n):
            before,params,after,ans,events,kind=(release if a in END else shape)(r,j,a,src)
            paths.update([kind]);expected=after+word(ans)+repr(events).encode();digest.update(expected)
            for m,c in cpus.items():
                c.write(BASE,before);c.valid=len(before);c.trace.clear()
                value=c.call(a,**params,clobber=j,limit=100000)
                if a==BOX:value&=255
                final=c.read(BASE,len(before))
                observed=final+word(value)+repr(c.trace).encode();scores[m].update(observed)
                if observed!=expected or c.escapes:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,kind=kind,returns=[ans,value],offset=mismatch(after,final),events=events[:3],trace=c.trace[:3],outside=c.escapes[:3]))
                    c.escapes.clear()
        seen={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);seen[m]=c.seen(a,lens[m])
        obs[h]=dict(cases=n,models=[],paths=paths,failures=bad,expected=digest.hexdigest(),hashes={m:s.hexdigest()for m,s in scores.items()},
           blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(observations=obs,differences=errors,summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(x['failures']for x in obs.values())))

def previous(seed,n,rotation,orin):
    groups=[run(seed,n),beams.direct(seed,rotation),satellite.measured(seed,orin)]
    obs={};issues={};summary=Counter()
    for group in groups:
        check(not obs.keys()&group['observations'].keys(),'duplicate observations')
        obs.update(group['observations']);issues.update(group['differences']);summary.update(group['summary'])
    check(set(obs)==set(load('plan')['procedures'])-{'0x41c9c0','0x426360'},'earlier procedures not all covered')
    return dict(observations=obs,differences=issues,summary=dict(summary))
if __name__=='__main__':print(json.dumps(previous(sys.argv[1],*map(int,sys.argv[2:]))))
