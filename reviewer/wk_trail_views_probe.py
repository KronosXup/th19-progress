"""Direct trail and coordinate samples. Keep callback and coordinate traces per root."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
import trail_position_probe as pos
import trails_probe as trails
def coverage(c,plan,a):
    p=c.addr[a]
    size=plan['procedures'][hex(a)]['length'] if c.mode=='R'else c.img.procs[p][0][1]
    pairs=sorted((pc-p,n) for pc,n in c.blocks if p<=pc<p+size)
    bytes_seen={off for k,n in pairs for off in range(k,k+n)}
    check(all(0<=v<size for v in bytes_seen),'block beyond procedure')
    return dict(body=size,blocks=pairs,covered=len(bytes_seen))
def direct(seed,n,m):
    obs={};diff={};total=0
    for module,targets,count in [(pos,[(h,None)for h in pos.ROOTS],n),(trails,[(t[3],t)for t in trails.TYPES],m)]:
        plan,cpus=start()
        for c in cpus.values():
            if module==pos:pos.prepare(c)
            else:trails.configure(c)
        for a,recipe in targets:
            h=hex(a);hashes={m:hashlib.sha256()for m in cpus};writes={m:hashlib.sha256()for m in cpus};paths=Counter()
            for c in cpus.values():c.blocks.clear()
            for j in range(count):
                case=pos.scenario(seed,a,j)if recipe is None else trails.make(seed,j,recipe)
                for mode,c in cpus.items():
                    if recipe is None:
                        result=pos.invoke(c,a,case,j)
                        if mode=='R':
                            seen=Counter(x[0]for x in result[2]);check(seen[pos.SIN]==seen[pos.COS],'angle pair')
                            paths['rotation']+=seen[pos.SIN]
                            paths['depth_'+str(max(x[1]for x in result[2]if len(x)==4))]+=1
                        seq=result[1]
                    else:
                        result=trails.run_trail(c,j,case,recipe)
                        if mode=='R':
                            paths['submitted'if case[-1]['submit']else'rejected']+=1
                            paths['parents']+=sum(x[0]==pos.COMPOSE for x in result[-1])
                            paths['sine']+=sum(x[0]==pos.SIN for x in result[-1])
                        seq=result[3]
                    hashes[mode].update(repr(result).encode());writes[mode].update(repr(seq).encode())
                    if mode=='R':reference=result
                    elif result!=reference:
                        d=diff.setdefault(h,{}).setdefault(mode,dict(first=j,n=0));d['n']+=1
            blocks={k:coverage(c,plan,a)for k,c in cpus.items()}
            values={m:x.hexdigest()for m,x in hashes.items()}
            models=list(plan['procedures'][h]['details'].get('models',[]))
            if a==pos.COMPOSE:models=['Finite parent hierarchy with numeric sine and cosine used by the screen transform.']
            check(models,'missing scope')
            obs[h]=dict(cases=count,models=models,paths=paths,blocks=blocks,hashes=values,expected=values['R'],
                same_observed_blocks=blocks['A']==blocks['B']==blocks['R'],writes={k:x.hexdigest()for k,x in writes.items()},
                failures=sum(q['n']for q in diff.get(h,{}).values()))
        total+=sum(c.calls for c in cpus.values())
    check(total==3*2*(n+m),'unsupported invocations')
    return dict(summary=dict(roots=len(obs),cases=2*(n+m),invocations=total,failures=sum(r['failures']for r in obs.values())),observations=obs,differences=diff)
def history(seed,n,m):
    first=pos.compare(seed,n);second=trails.run(seed,m)
    check(not first['differences'] and not second['differences'],'context mismatch')
    hashes={k:hashlib.sha256(bytes.fromhex(first['hashes'][k]+second['hashes'][k])).hexdigest()for k in 'RAB'}
    check(len(set(hashes.values()))==1,'inconsistent context')
    return dict(summary=dict(roots=4,cases=n*2+m*2,windows=first['summary']['rollbacks']+second['counts']['rollbacks'],
        invocations=first['summary']['invocations']+second['summary']['invocations'],failures=0),hashes=hashes,expected=hashes['R'],
        differences={},history=dict(coordinates=first['summary']['rollbacks'],trails=second['counts']['rollbacks']),coordinates=first,trails=second,additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[4]=='history'else direct)(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
