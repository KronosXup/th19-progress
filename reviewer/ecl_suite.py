"""The original operand suite, plus an independently observed scheduler using its own driver.
All registered addresses must be exercised. Operand tests are unchanged apart from delegating 56B4E0."""
import sys
sys.path[:0]=['/judge','/libpy']
from ecl_probe import *
import ecl_lifetimes as scheduler
def test(seed,n):
    plan,cpus=start();obs={};errors={};total=0;paths=Counter()
    for c in cpus.values():setup(c)
    for h,row in plan['procedures'].items():
        if h==hex(scheduler.SCHEDULE):continue
        address=int(h,16);r=keyed(seed,h);src=base(r);ref=hashlib.sha256();tracks={m:hashlib.sha256()for m in cpus};counts=Counter();bad=0
        for j in range(n):
            before,params,response,expected,events,ans,kind=sample(r,j,address,src)
            counts[kind]+=1;paths[kind]+=1;total+=1;want=record(expected,events,ans);ref.update(want)
            for m,c in cpus.items():
                c.response=response;c.write(A,before);value=invoke(c,address,params)
                result=c.read(A,SIZE);dat=record(result,c.trace,value if ans!=None else None);tracks[m].update(dat)
                if dat!=want or c.outside:
                    bad+=1
                    errors.setdefault(h,{}).setdefault(m,dict(sample=j,case=kind,offset=mismatch(expected,result),actual=value,expected=ans,observed=c.trace[:],events=events,escape=c.outside[:3]))
                    c.outside.clear()
        blocks={}
        for m,c in cpus.items():
            p=c.addr[address];length=row['length']if m=='R'else c.img.procs[p][0][1]
            related={BRIDGES[address]} if address in BRIDGES else {0x436a40}if address in (0x56beb0,0x56bf30)else set()
            valid=[(c.addr[k],plan['procedures'][hex(k)]['length']if m=='R'else c.img.procs[c.addr[k]][0][1])for k in related]
            valid+=[(PORT+16*i,1)for i in range(2,6)]
            check(all(any(q<=z and z+w<=q+nn for q,nn in [(p,length)]+valid)for z,w in c.blocks),'unexpected code outside '+h+' '+m+' '+str([hex(z)for z,w in c.blocks if not any(q<=z and z+w<=q+nn for q,nn in [(p,length)]+valid)][:3]))
            seen=sorted((z-p,w)for z,w in c.blocks if p<=z<p+length);check(seen,'no paths')
            c.blocks.clear();blocks[m]=seen
        models=row['details'].get('models',[])
        obs[h]=dict(cases=n,failures=bad,models=models,paths=counts,expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in tracks.items()},blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=total,roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(z['failures']for z in obs.values()),paths=paths),observations=obs,differences=errors)

def combined(seed,operands,scripts):
    original=test(seed,operands)
    extension=scheduler.exercise(seed,scripts)
    old=original['observations'];added=extension['observations']
    check(not (old.keys()&added.keys())and old.keys()|added.keys()==load('plan')['procedures'].keys(),'missing root')
    stats=added[hex(scheduler.SCHEDULE)]['stats']
    check(stats['releases']>0 and stats['main_finished']>0 and stats['skipped']>0,'unreached cleanup')
    s={k:sum(v['summary'][k]for v in [original,extension])for k in ('roots','cases','invocations','failures')}
    return dict(summary=s,observations=old|added,differences=original['differences']|extension['differences'],parts=[original['summary'],extension['summary']])
if __name__=='__main__':print(json.dumps(combined(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
