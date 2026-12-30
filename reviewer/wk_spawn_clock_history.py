"""Actual spawn request integration, independent prediction snapshots and four corrupt restores."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_spawn_clock_probe import *
def replay(seed,n):
    issues={};stats=Counter();hashes={m:hashlib.sha256()for m in 'RAB'}
    plan,cs=start()
    for c in cs.values():setup(c,plan)
    for j in range(4*n):
        sample=fixture(seed,REQUEST,j)
        for m,c in cs.items():
            restore(c,sample)
            observation=run(c,REQUEST,j)
            if m=='R':
                baseline=observation;check_rate(REQUEST,sample,observation,snapshot(c),stats)
            elif observation!=baseline:issues.setdefault('request'+m,[j,different(baseline,observation)])
            hashes[m].update(repr(observation).encode())
        stats['request']+=1
    for h in (SLOW,ONCE):
        for j in range(n):
            raw,values,provider=fixture(seed,h,j)
            b=bytearray(raw)
            for at,t in ((0x63a0,0),(0x639c,0x20),(0x122c,0),(0x1524,fbits(.5))):
                put(b,ACT+at,t)
            put(b,E+0x5648,0)
            put(b,ACT+0x1364,get(b,slot(2)+0x4d8)^0x10000)  # Same slot, stale generation.
            b[CODE+96+16:CODE+96+48]=instruction(0,0)+instruction(100,1)
            state=bytes(b),(fbits(1.),*values[1:]),dict(provider,motion=0,selection=0,change_rate=False)
            put(b,ACT+0x1524,fbits(.875))
            prediction=bytes(b),(fbits(.25),*values[1:]),state[-1]
            for m,c in cs.items():
                restore(c,state);before=snapshot(c)
                clean=run(c,h,j);direct_end=snapshot(c)
                restore(c,prediction);guessed=run(c,h,j);after=snapshot(c)
                restore(c,before);fixed=run(c,h,j)
                check(clean==fixed and guessed!=fixed and direct_end==snapshot(c),'correction failed '+m)
                stats['corrected']+=1
                tests=[('miss_flag',ACT+(0x63a0 if h==SLOW else 0x122c)),('miss_time',CTX+0x10),('miss_rate',None)]
                if h==SLOW:tests.append(('miss_handle',ACT+0x1364))
                history=[clean,guessed,fixed]
                for label,address in tests:
                    restore(c,before)
                    if address is None:c.v.mem_write(c.addr[SCALE],word(after[1][0]))
                    else:c.write(DATA+address,after[0][address:address+4])
                    wrong=run(c,h,j)
                    check(wrong!=clean and (wrong[3]!=clean[3] or wrong[4]!=clean[4]),'missed '+label+' '+m)
                    history.append(wrong);stats[label]+=1
                if m=='R':reference_history=history
                elif history!=reference_history:issues.setdefault(hex(h)+m,j)
                hashes[m].update(repr(history).encode())
    return dict(summary=dict(roots=3,cases=6*n,windows=2*n,invocations=sum(c.calls for c in cs.values()),failures=len(issues)),
        differences=issues,hashes={k:v.hexdigest()for k,v in hashes.items()},expected=hashes['R'].hexdigest(),history=stats)
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
