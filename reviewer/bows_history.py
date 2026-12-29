"""Replay the embedded activation and every step to the endpoint. The branch using
unmasked instruction destinations must restore the mutated instruction words too."""
import sys
sys.path[:0]=['/judge','/libpy']
from bows_probe import *
import bows_probe as b
from transits_restore import step,snapshot,restore,SINK
def path(c,a,q,j):
    initial=run_one(c,a,q,j)
    offset=OBJ+(0x3c if a==LEAD else 0xb8)
    n=get(c.read(offset+80,4));check(1<=n<=160,'no duration')
    return trace_hash(initial),offset,n
def roll(c,plan,a,q,j):
    b.begin(c,a,q);c.write(SINK,bytes(12))
    base=snapshot(c)
    observed,track,n=path(c,a,q,j);start=snapshot(c)
    sensitive=q['program_case']==8 and not q['clear']
    check((start[3]!=base[3])==sensitive,'unpredicted script changes')
    restore(c,base)
    # Wrong spawn point and, for user-supplied paths, the alternate tangent source.
    msg=bytearray(q['data'])
    put(msg,0,fbits(single(get(msg,0))+11.25))
    if not q['inline']:put(msg,0x4c,int(not get(msg,0x4c)))
    alt=dict(q,data=bytes(msg));c.write(INBOX,msg);c.selected.clear()
    wrong,_,_=path(c,a,alt,j)
    check(wrong!=observed,'identical prediction')
    control=b''
    if sensitive:
        restore(c,base,omit=3);c.selected.clear()
        check(c.read(CODE,48)!=base[3][CODE-ORIGIN:CODE-ORIGIN+48],'unmasked field survived from nowhere')
        invoke(c,a,q,j)
        witness=c.read(CODE,48)
        check(witness!=start[3][CODE-ORIGIN:CODE-ORIGIN+48],'failed to spot an omitted script restore')
        control=hashlib.sha256(witness).digest()
    restore(c,base);c.selected.clear()
    replay,same,count=path(c,a,q,j)
    check(same==track and count==n and observed==replay and start==snapshot(c),'entry replay')
    seen=hashlib.sha256(observed+wrong+replay+control)
    cut=n//2
    for t in range(cut):seen.update(step(c,track,1.))
    midpoint=snapshot(c);truth=b''.join(step(c,track,1.)for _ in range(4));done=snapshot(c)
    restore(c,midpoint);late=b''.join(step(c,track,.25)for _ in range(4))
    check(truth!=late,'missed speed difference')
    restore(c,midpoint)
    corrected=b''.join(step(c,track,1.)for _ in range(4))
    check(truth==corrected and done==snapshot(c),'resume mismatch')
    seen.update(truth+late+corrected)
    for t in range(n-cut-4):seen.update(step(c,track,1.))
    check(c.read(SINK,12)==c.read(track+12,12)and get(c.read(track+80,4))==0 and get(c.read(track+64,4))==n,'missed endpoint')
    return seen.digest(),sensitive,n
def test(seed,count):
    plan,cpus=start();stats=Counter()
    for c in cpus.values():boot(c,plan)
    hashes={m:hashlib.sha256() for m in cpus}
    for a in TYPES:
        for j in range(count):
            q=setup_case(plan,seed,j,a)
            if q['paused']:
                # The stationary branch is covered separately by the full entry suite.
                stats['paused_entries']+=1
                for m,c in cpus.items():b.begin(c,a,q);run_one(c,a,q,j)
                continue
            for m,c in cpus.items():
                try:out=roll(c,plan,a,q,j)
                except Exception as e:raise ValueError((hex(a),m,j,str(e)))from e
                if m=='R':expected=out
                check(out==expected,'independent history divergence')
                hashes[m].update(out[0]);stats['omitted_script']+=int(out[1]);stats['entry_restored']+=1;stats['path_restored']+=1
            stats[hex(a)]+=1;stats['steps']+=out[2];stats['windows']+=1
    result={m:h.hexdigest()for m,h in hashes.items()}
    check(stats['windows']+stats['paused_entries']==count*len(TYPES)and stats['omitted_script']>0 and
          stats['windows']*3==stats['path_restored']==stats['entry_restored'],'coverage control')
    return dict(summary=dict(cases=count*len(TYPES),windows=stats['windows'],roots=len(TYPES)+1,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
                history=stats,expected=result['R'],hashes=result,differences={})
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
