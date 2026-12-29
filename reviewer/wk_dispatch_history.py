"""Use a shared callback object across all routes. Rewind the caller-visible
state, not the modeled callee. No external I/O, clock or rendering claims."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_dispatch_probe import *

def want(initial,obj,state,order,params):
    # Compute the state update from the initial input, independent of all images.
    b=bytearray(initial);owner=get(b,obj+0x5c-DATA)
    event=get(b,obj+0x60-DATA);out=[]
    for a,(first,second,_) in zip(order,params):
        route=20+ROOTS.index(a)
        events=[]
        if a==SPECIAL:
            val=get(b,state+0x44-DATA)
            events.extend([('read',obj+0x5c,4),('read',owner+4,4),('read',state+0x44,4),
                          ('write',state+0x4c,4,val)])
            put(b,state+0x4c-DATA,val)
        events.extend([('read',obj+0x60,4),('service',obj,event,first,second,route,get(b,state+0x4c-DATA))])
        out.append(encode(bytes(b),events,0))
    return out


def step(c,a,obj,state,params,j):
    first,second,reply=params
    c.state=state;c.reply=reply;c.log=[];c.trace=[]
    c.begin=c.addr[a];c.end=c.begin+c.sizes[a]
    ret=c.call(a,obj,edx=reply^MASK,args=(first,second),limit=64,clobber=j)
    return encode(c.read(DATA,SIZE),c.log,ret)


def history(seed,n):
    plan,cpus=start()
    for c in cpus.values():setup(c)
    r=keyed(seed,'shared_event_history')
    digests={m:hashlib.sha256()for m in cpus};oracle=hashlib.sha256()
    stats=Counter();errors={};mid=9
    for i in range(n):
        # An incorrect prediction fires route 23 one call too early.
        seedbuf,obj,state,_,_,_,_=scenario(r,(i%4)+4,SPECIAL,23)
        index=state+0x4c-DATA
        if get(seedbuf,index)==get(seedbuf,index-8):put(seedbuf,index,get(seedbuf,index)^1)
        initial=bytes(seedbuf);routes=[a for a in ROOTS if a!=SPECIAL]
        r.shuffle(routes);routes.insert(10+i%8,SPECIAL)
        params=[(r.getrandbits(32),r.getrandbits(32),r.getrandbits(32)|1)for _ in routes]
        direct=want(initial,obj,state,routes,params)
        prediction=want(initial,obj,state,[SPECIAL],[params[mid]])[0]
        for xval in [*direct,prediction,*direct[mid:]]:oracle.update(xval)
        for m,c in cpus.items():
            # Each image saves and restores only its own measured state.
            c.write(DATA,initial)
            saved=None
            for j,a in enumerate(routes):
                if j==mid:saved=c.read(DATA,SIZE)
                obs=step(c,a,obj,state,params[j],i+j)
                if obs!=direct[j]:errors.setdefault(m,dict(window=i,phase='direct',index=j,offset=mismatch(obs,direct[j])))
                digests[m].update(obs)
            final=c.read(DATA,SIZE)
            c.write(DATA,saved);stats['rewound']+=1
            pred=step(c,SPECIAL,obj,state,params[mid],i+55)
            if pred!=prediction or pred==direct[mid]:errors.setdefault(m,dict(window=i,phase='prediction'))
            digests[m].update(pred)
            wrong=c.read(DATA,SIZE)
            check(wrong[index:index+4]!=saved[index:index+4],'missing speculative write')
            # Deliberately restore everything except the pending field.
            c.write(DATA,saved[:index]+wrong[index:index+4]+saved[index+4:])
            missed=step(c,routes[mid],obj,state,params[mid],i+61)
            check(missed!=direct[mid]and c.log[-1][-1]!=get(saved,index),'undetected omitted pending field')
            stats['omitted_pending_detected']+=1
            c.write(DATA,saved)
            for j in range(mid,len(routes)):
                obs=step(c,routes[j],obj,state,params[j],i+j+77)
                if obs!=direct[j]:errors.setdefault(m,dict(window=i,phase='corrected',index=j,offset=mismatch(obs,direct[j])))
                digests[m].update(obs)
            check(final==c.read(DATA,SIZE),'post-rollback state change')
            stats['corrected']+=1
    count=sum(c.calls for c in cpus.values())
    check(count==n*3*(18+2+9),'call inventory')
    return dict(summary=dict(cases=n,roots=len(ROOTS),windows=n,invocations=count,failures=len(errors)),
        history=stats,expected=oracle.hexdigest(),hashes={m:x.hexdigest()for m,x in digests.items()},
        differences=errors,model=SERVICE_MODEL,additional_credit=0)

if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
