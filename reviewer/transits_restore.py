"""Correct both a prediction before the draw and a prediction during interpolation.
Each CPU keeps its own actor, request, manager, two streams and progress. As negative
controls, skip restoring an active RNG or the curve clock and demand observable divergence."""
import sys
sys.path[:0]=['/judge','/libpy']
from transits_probe import *
import transits_probe as tr
SINK=DATA+0x71000
def snapshot(c):
    return tuple(c.read(p,n)for p,n in c.regions)+ (c.read(INBOX,84),c.read(SINK,12))
def restore(c,s,omit=None):
    check(len(s)==len(c.regions)+2,'bad snapshot size')
    for i,(p,n) in enumerate(c.regions):
        if i!=omit:c.v.mem_write(p,s[i])
    c.write(INBOX,s[-2]);c.write(SINK,s[-1])
    c.callsites.clear();c.draws.clear();c.bad.clear();c.seq.clear();c.extra.clear()
    check(all(x==y for i,(x,y)in enumerate(zip(snapshot(c),s))if i!=omit),'incomplete restore')
def safe(c):
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'out of bounds')
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'unreleased guard')
def boot(c,a,case,j):
    place(c,case);c.write(SINK,bytes(12))
    return snapshot(c)
def direct(c,a,case,j):
    out=procedure(c,a,j,case)
    path=OBJ+0xb8 if a!=ROUTE else ptr(4 if case['kind']else 5)+0x90
    n=get(c.read(path+80,4))
    check(n>0 and n<=180 and get(c.read(path+84,4))==8,'path not created')
    return trace_hash(out),path,n
def step(c,path,speed):
    c.v.mem_write(c.addr[SPEED],word(fbits(speed)))
    c.regions.append((SINK,12))
    try:out=c.call(TRAVEL,path,args=(SINK,),limit=90000)
    finally:c.regions.pop()
    safe(c)
    check(out==SINK,'incorrect vector return')
    return c.read(path,88)+c.read(SINK,12)
def run_path(c,a,case,j):
    base=boot(c,a,case,j);truth,path,n=direct(c,a,case,j);started=snapshot(c)
    rng4=started[5]!=base[5]
    check(started[4]!=base[4],'short draw did not advance')
    restore(c,base)
    # Predict different positions and tangents while keeping the same legal side and branch.
    changed=bytearray(case['data']);off=4 if a==ROUTE else 0
    put(changed,off,fbits(single(get(changed,off))+9.5))
    if a!=ROUTE:put(changed,0x4c,int(not get(changed,0x4c)))
    other=dict(case,data=bytes(changed));c.write(INBOX,changed)
    predicted,_,_=direct(c,a,other,j)
    check(predicted!=truth,'prediction invisible')
    actual=[]
    for omit in ([4,5]if rng4 else [4]):
        restore(c,base,omit=omit)
        check(snapshot(c)[omit]!=base[omit],'inactive negative control')
        check(c.call(a,OBJ,args=(INBOX,),clobber=j,limit=300000)==0,'negative test call')
        safe(c)
        wrong=snapshot(c)
        check(wrong[omit]!=started[omit],'missing stream not detected')
        actual.append(sha(wrong[omit]))
    restore(c,base)
    replay,same,limit=direct(c,a,case,j)
    check(same==path and n==limit and truth==replay and snapshot(c)==started,'entry correction')
    # Advance through all phases using the real vector interpolator. In the middle, insert a
    # different speed history and verify that reapplying the true inputs repairs it.
    hashes=hashlib.sha256(truth+predicted+repr(actual).encode())
    key=n//2
    for _ in range(key):hashes.update(step(c,path,1.))
    middle=snapshot(c);control=b''.join(step(c,path,1.)for _ in range(3));end=snapshot(c)
    restore(c,middle)
    other=b''.join(step(c,path,2.)for _ in range(3))
    check(other!=control,'speed change invisible')
    clock=c.read(path+60,20)
    restore(c,middle);c.v.mem_write(path+60,clock)
    lost=b''.join(step(c,path,1.)for _ in range(3))
    check(lost!=control,'missing clock invisible')
    restore(c,middle)
    replayed=b''.join(step(c,path,1.)for _ in range(3))
    check(replayed==control and end==snapshot(c),'clock repair failed')
    hashes.update(control+other+lost+replayed)
    for _ in range(n-key-3):hashes.update(step(c,path,1.))
    check(c.read(SINK,12)==c.read(path+12,12)and not get(c.read(path+80,4)),'terminal value')
    check(get(c.read(path+64,4))==n,'duration lost')
    return hashes.digest(),rng4,n
def run(seed,windows):
    plan,cpus=start();totals=Counter();hs={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():init(c)
    choices=[*ARCS,ROUTE]
    for j in range(windows):
        a=choices[j%len(choices)]
        case=sample(seed,j,a)
        for m,c in cpus.items():
            try:got=run_path(c,a,case,j)
            except Exception as e:raise ValueError((hex(a),m,j,str(e),str(c.bad)[:102]))from e
            if m=='R':want=got
            check(want==got,'different path')
            hs[m].update(got[0]);totals['omitted_rng4']+=int(got[1])
            for key in ['omitted_rng1','omitted_clock','restored_entry','restored_path','wrong_position','wrong_speed']:totals[key]+=1
        totals['steps']+=want[2];totals[hex(a)]+=1;totals['side_'+str(case['side'])]+=1
    check(totals['omitted_rng4']>0 and all(totals[hex(a)]for a in choices),'coverage')
    v={k:g.hexdigest()for k,g in hs.items()}
    return dict(summary=dict(windows=windows,cases=windows,roots=len(choices)+1,invocations=sum(c.calls for c in cpus.values()),failures=0,
        additional_credit=0),expected=v['R'],hashes=v,history=totals,differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
