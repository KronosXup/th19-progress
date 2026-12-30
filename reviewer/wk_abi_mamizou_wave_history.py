"""EX Mamizou: independent boot, live frames, wrong charge, two corrections and state omissions."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_abi_mamizou_wave_probe import *
from wk_abi_exwave_history import scenario

def opening(seed,j):
    data,call=prepare(*scenario(seed,j,TARGET),seed,j)
    b=bytearray(data[0])
    for p,n in [(ROLE+0x88,0),(ROLE+0x8c,1),(ROLE+0x90,fbits(1.)),(ROLE+0x94,0),(ROLE+0x98,1),
                (METER+28,0),(METER+56,20),(METER+60,0)]:
        set4(b,p,n)
    return (bytes(b),data[1],data[2],1.,0),call

def frame_digest(c,out):
    writes=projection(out)if c.mode=='R'else out[3]
    chronology=hashlib.sha256(repr((writes,out[5])).encode()).digest()
    return digest(out)+chronology

def window(c,inputs,call,j):
    stats=Counter()
    side=load4(inputs[0],ROLE+0xcc);cost=COSTS[max(0,inputs[2])]
    c.booted=False
    restore_case(c,inputs);c.booted=True
    begin=execute(c,BOOT,dict(ecx=POOL,args=(side,),clobber=j))
    check(not begin[1]and not begin[4]and rd(c,ACTIVE+4)==0 and rd(c,FREE+4)==POOL and rd(c,SERIAL)==1,'initial pool')
    def step(state,k,wrong=False):
        before=bytearray(state[0]);charge=load4(before,METER+28)+(0 if wrong else (cost,2*cost+9,cost-1,cost+4)[k])
        set4(before,METER+28,charge);request=(bytes(before),*state[1:])
        c.write(METER+28,word(charge))
        truth=expected(request,Counter());out=execute(c,TARGET,call)
        check(not reason(truth,out),'frame drift '+str((c.mode,j,k,reason(truth,out)))[:420])
        return out[0],frame_digest(c,out)
    saved,warm=step(begin[0],0)
    check(rd(c,FREE+4)==POOL+SLOT_WIDTH and rd(c,ACTIVE+4)==POOL and rd(c,POOL+16)==1 and rd(c,SERIAL)==(side<<16|2),'first live slot')
    middle,first=step(saved,1);after,second=step(middle,2);final,third=step(after,3)
    check(load4(final[0],METER+60)==5 and load4(final[0],METER+28)==12,'live request count')
    restore_case(c,middle)
    replayed=step(middle,2)
    check(replayed==(after,second)and step(replayed[0],3)==(final,third),'midpoint')
    stats['midpoint']+=1
    restore_case(c,saved);forecast,miss=step(saved,1,True)
    check(miss!=first and forecast!=middle and forecast[1]==saved[1]and middle[1]!=saved[1],'zero-credit prediction')
    restore_case(c,saved)
    a=step(saved,1);b=step(a[0],2);d=step(b[0],3)
    check((a,b,d)==((middle,first),(after,second),(final,third)),'corrected history')
    stats['corrected']+=1
    marks=[frame_digest(c,begin),warm,first,second,third,miss]
    for name,p,size in [('rng',None,None),('quantity',ROLE+0x118,4),('elapsed',ROLE+0x88,20),
                        ('serial',SERIAL,4),('pool',POOL,0x1288c),('capacity_used',METER+60,4)]:
        if p is None:partial=(saved[0],final[1],*saved[2:])
        else:
            changed=bytearray(saved[0]);i=p-BASE
            changed[i:i+size]=final[0][i:i+size]
            partial=(bytes(changed),*saved[1:])
        check(partial!=saved,'vacuous omission '+name)
        restore_case(c,partial)
        other=step(partial,1)
        check(other[0]!=middle and other[1][32:]!=first[32:],'unobserved omission '+name)
        marks.append(other[1]);stats['omitted_'+name]+=1
    return b''.join(marks),stats
def history(seed,n):
    plan,cs=start();history=Counter()
    for c in cs.values():attach(c,plan)
    hashes={m:hashlib.sha256()for m in cs}
    for j in range(n):
        inputs,call=opening(seed,j)
        for m,c in cs.items():
            try:out,counters=window(c,inputs,call,j)
            except Exception as e:raise ValueError(str((m,j))+str(e))from e
            if m=='R':baseline=out
            check(out==baseline,'replay drift')
            history.update(counters);hashes[m].update(out)
    result={m:q.hexdigest()for m,q in hashes.items()}
    check(len(set(result.values()))==1,'different history')
    return dict(summary=dict(cases=n,windows=n,roots=1,failures=0,invocations=sum(c.calls for c in cs.values())),
        history=history,expected=result['R'],hashes=result,differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
