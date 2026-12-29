"""Exercise DIVSS zero divisors in the second shake method.
No floating value is normalized for comparison. Negative NaNs, infinities and negative zero remain distinct bytes."""
import sys
sys.path[:0]=['/judge','/libpy']
from shifts_ieee import *
def run_edges(seed,n,original=False):
    if original:import shifts_numbers as earlier
    plan,cpus=start();a=TIMED[1];r=keyed(seed,hex(a));errors={};tally=Counter();indices=[];fails=0
    hs={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256()
    for c in cpus.values():setup(c)
    for j in range(n):
        state,q=fixture(r,j,a)
        if original:
            try:earlier.simulate(a,state,q)
            except ZeroDivisionError:pass
            else:continue
        else:
            data=bytearray(state[0]);put(data,P+0x1c,0);put(data,P+0x34,0);store(data,P+0x38,-2.5)
            put(data,P+0x20,5);put(data,P+0x24,[5,0,7][j%3])
            q=q|dict(rate=fbits([0.,.5,.125][(j//3)%3]),scale=fbits([0.,1.5,-2.,-0.][(j//9)%4]),hook=True,end=0)
            state=bytes(data),*state[1:]
        base=state[0];first=i(base,P+0x20);end=i(base,P+0x24);frac=f(base,P+0x38)
        check(not i(base,P+0x1c) and int(rnd(frac+single(q['rate'])))<0 and q['hook'],'unexpected stress input')
        tally['indefinite'if first==end else'positive_infinity'if first>end else 'negative_infinity']+=1
        tgt,ret,events,stats=simulate(a,state,q)
        check(ret==1 and sum(e[0]==NEXT for e in events)==2,'missing draws')
        tally.update(stats)
        if original:indices.append(dict(index=j,start=first,end=end,clock=frac,rate=single(q['rate']),scale=single(q['scale']),side=get(base,P+0x44),stats=stats))
        for m,c in cpus.items():
            prepare(c,state,q)
            current=invoke(c,a,q,j)
            if m=='R':prediction=pack(tgt,ret,events,current[-1]);expected.update(prediction)
            actual=pack(*current);hs[m].update(actual)
            if actual!=prediction or c.bad:
                k=mismatch(actual,prediction);fails+=1
                errors.setdefault(m,dict(j=j,difference=k,values=[x[k:k+16].hex() for x in (actual,prediction)] if k is not None else None,outside=c.bad[:2]))
                c.bad.clear()
    if original:check(indices,'expected arithmetic exception was not reached')
    for c in cpus.values():coverage(c,plan,a)
    return dict(summary=dict(cases=len(indices)if original else n,invocations=sum(c.calls for c in cpus.values()),roots=1,failures=fails,additional_credit=0),
                differences=errors,history=tally,indices=indices,hashes={m:x.hexdigest()for m,x in hs.items()},expected=expected.hexdigest())
if __name__=='__main__':print(json.dumps(run_edges(sys.argv[1],int(sys.argv[2]),len(sys.argv)>3)))
