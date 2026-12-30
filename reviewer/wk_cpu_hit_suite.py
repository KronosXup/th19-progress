"""In one build, replay the former 28 roots, probe two forecasting methods and
call the movement controller through all three original dispatch tables."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_cpu_targets_history as previous
import wk_cpu_threat_probe as hazard
import wk_cpu_prediction_probe as forecast
import wk_cpu_main_probe as movement
from collections import Counter
def parent(seed,n):
    plan,cs=start();stats=Counter();counts=Counter();errors={};root=movement.ROOT;h=hex(root)
    hooks={};hashes={m:hashlib.sha256()for m in cs}
    for m,c in cs.items():
        movement.configure(c,plan)
        hooks[m]=hazard.track(c,plan['procedures'][h],root)
    for j in range(n):
        fx=movement.fixture(seed,j)
        for table in movement.TABLES:
            for m,c in cs.items():
                movement.install(c,table,fx)
                got=movement.operation(c,j)
                hashes[m].update(repr(got).encode())
                if m=='R':
                    orig=got;stats['table_'+hex(table)]+=1
                    if got[0]==4:stats['blocked']+=1
                else:
                    d=movement.diff(orig,got)
                    if d:
                        counts[m]+=1;errors.setdefault(m,dict(index=j,table=hex(table),delta=d))
    for m in errors:errors[m]['count']=counts[m]
    blocks={m:hazard.endtrack(c,root,*hooks[m])for m,c in cs.items()}
    for m,c in cs.items():
        check(blocks[m]['covered']==len(c.cover),'actual parent extent')
    if n>=96:
        check(stats['blocked']and all(cs['R'].path[hex(k)]for k in movement.CALLS),'incomplete decision paths')
    row=dict(cases=n*3,failures=sum(counts.values()),blocks=blocks,
        extent='Reference instruction span, candidate PDB bound including jump tables. Only executed bytes contribute coverage.',
        same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=stats,
        expected=hashes['R'].hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
        events={m:c.path for m,c in cs.items()},os=cs['R'].os,
        models=['Only the reference thread id and uncontended SRW lock services are substituted. No CPUHit selection, movement, geometry, or timer result is supplied.'])
    return dict(summary=dict(roots=1,invocations=9*n,cases=3*n,failures=row['failures']),
        observations={h:row},differences={h:errors}if errors else {})
def run(seed,prior,n,turns,cursors,decisions,large,targets,tests,frames):
    old=previous.run(seed,prior,n,turns,cursors,decisions,large)
    parts=(old,hazard.probe(seed,targets),forecast.sample(seed,tests),parent(seed,frames))
    obs={};counts=Counter();issues={}
    for q in parts:
        check(not obs.keys()&q['observations'].keys(),'duplicate address')
        obs.update(q['observations']);issues.update(q['differences'])
        counts.update({k:q['summary'][k]for k in ('roots','cases','invocations','failures')})
    check(obs.keys()==load('plan')['procedures'].keys()and counts['roots']==len(obs),'uncovered entries')
    return dict(summary=counts,observations=obs,differences=issues,prior=old,parts=[q['summary']for q in parts])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
