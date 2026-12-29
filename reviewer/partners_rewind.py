"""Rollback on grid coordinates, per-satellite reset state and the animation object pool.
Each sampled tick calls the movement entry and the same 10 + 12 entries as 546ED0.
Numerical inputs are controlled deltas, not a claim about whole-game input processing."""
import sys
sys.path[:0]=['/judge','/libpy']
from partners_probe import *
def verify(seed,n):
    plan,cpus=start();r=keyed(seed,'partner-rollback');ref=hashlib.sha256();hs={m:hashlib.sha256()for m in cpus}
    counts=Counter();errors={};src=r.randbytes(SIZE)
    for c in cpus.values():setup(c)
    def one(state,params,which):
        data,trace,value,paths=model(state,kids,params);want=encode(data,trace,value);ref.update(want)
        for m,c in cpus.items():
            result=encode(*apply(c,params,red));hs[m].update(result)
            if result!=want:errors.setdefault(m,dict(window=j,branch=which,op=hex(params[0]),offset=mismatch(want,result)))
        return data
    def tick(state,velocity,which):
        dx,dy,rate=velocity
        state=one(state,(MOVE,BASE,(dx,dy),(),rate),which)
        for offset in SAT:
            state=one(state,(STEP,BASE,(BASE+offset,),(),rate),which)
        counts['model_ticks']+=1
        return state
    for j in range(n):
        initial,kids=fixture(r,j,src);data=bytearray(initial);red=r.randbytes(32)
        put(data,0x14,get(data,0x14)&~0xc2);put(data,0x2114,r.choice([0,30,33,50,80,100]));put(data,SAT[0],1)
        put(data,SAT[0]+0x11c,0);put(data,SAT[0]+0xdc,HANDLES[0]);put(data,slot(0)+0x454,MASK)
        def load(c,state,speed):c.write(BASE-16,red[:16]+state+red[16:]);c.v.mem_write(c.addr[SPEED],speed)
        for c in cpus.values():load(c,data,word(fbits(1)))
        first=(PLACE,BASE,(),(0,fbits(r.uniform(-70,70)),fbits(r.uniform(130,300))),fbits(1))
        placed=one(bytes(data),first,'place')
        saved={m:(c.read(BASE,SIZE),c.read(c.addr[SPEED],4))for m,c in cpus.items()}
        check({v[0]for v in saved.values()}=={placed},'inconsistent placement')
        moves=[(r.randrange(-490,491),r.randrange(-490,491),fbits(r.choice([0.,.5,1.,1.5])))for _ in range(4)]
        moves[0]=(128,192,fbits(1))
        direct=placed
        for vel in moves:direct=tick(direct,vel,'authoritative')
        ends={m:c.read(BASE,SIZE)for m,c in cpus.items()}
        for m,c in cpus.items():load(c,*saved[m])
        wrong=one(placed,(HIDE,BASE,(),(),fbits(1)),'predicted')
        wrong=tick(wrong,(-256,-128,fbits(.75)),'predicted')
        check(wrong!=direct,'no divergence')
        check_state=model(placed,kids,(MOVE,BASE,moves[0][:2],(),moves[0][2]))[0]
        for m,c in cpus.items():
            latest=c.read(BASE,SIZE)
            for key,p,size in [('grid',0x698,8),('pending_reset',SAT[0]+0x100,4),('interrupt',slot(0)+0x454,4)]:
                partial=bytearray(saved[m][0]);partial[p:p+size]=latest[p:p+size]
                check(partial!=placed,'control must be stale')
                load(c,partial,saved[m][1])
                failed=apply(c,(MOVE,BASE,moves[0][:2],(),moves[0][2]),red)[0]
                check(failed!=check_state,'omission went undetected '+key)
                counts[key]+=1
            load(c,*saved[m])
        replay=placed
        for vel in moves:replay=tick(replay,vel,'corrected')
        for m,c in cpus.items():
            check(c.read(BASE,SIZE)==ends[m]==replay==direct,'restoration failed')
            counts['restored']+=1
    check(not errors and all(d.hexdigest()==ref.hexdigest()for d in hs.values()),'state trace mismatch '+str(errors))
    check(counts['model_ticks']==9*n and all(counts[k]==3*n for k in ['restored','grid','pending_reset','interrupt']),'insufficient controls')
    return dict(summary=dict(roots=4,windows=n,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
        checks=counts,hashes={m:d.hexdigest()for m,d in hs.items()},expected=ref.hexdigest(),differences=errors)
if __name__=='__main__':print(json.dumps(verify(sys.argv[1],int(sys.argv[2]))))
