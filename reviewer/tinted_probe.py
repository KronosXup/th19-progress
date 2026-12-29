"""Numerical point and polyline in the same ring. The path requires two unconsumed vertices.
Exercise the other five entries with the original rotation checks and expose store order separately."""
import sys
sys.path[:0]=['/judge','/libpy']
import rotated_probe as rot
from rotated_probe import *
POINT,PATH=0x4c3080,0x4c3f40
EVERY=(*rot.ALL,POINT,PATH)
ORIGIN=DATA+0x4800;POS=ORIGIN+8;PALETTE=ORIGIN+256
def generate(r,j,a):
    if a in rot.ALL:return rot.sample(r,j,a)
    st,q=rot.sample(r,j,a)
    number=1 if a==POINT else (2,3,4,6,17,21,24,r.randrange(2,26))[(j//5)%8]
    room=(0,1,4,14,30)[j%5] if a==POINT else [number,number+1,number+2,number+3,30][j%5]
    q['number']=number
    q['data']=bytearray(r.randbytes(384))
    for k in range(2*number+2):put(q['data'],4*k,fbits(r.uniform(-240.,240.)))
    q['data']=bytes(q['data'])
    return (*st[:5],word(COLORED-20*room)+word(FIRST),*st[6:]),q
def apply(c,a,q,j):
    if a in rot.ALL:return invoke(c,a,q,j)
    c.writes.clear();c.bad.clear();c.events.clear();c.answer=q['reply']
    c.write(ORIGIN,q['data'])
    if a==POINT:
        ret=c.call(a,ANM,args=(q['left'],),fp=(0x3a223344,*parameters(q)[:2]),clobber=j)
    else:ret=c.call(a,args=(q['number'],ORIGIN,POS,PALETTE),clobber=j)
    check(not c.bad and c.read(ORIGIN,len(q['data']))==q['data'] and get(c.read(c.addr[GLOBAL],4))==ANM and get(c.read(c.addr[DEVICE],4))==DEV,'numeric operation wrote unrelated data')
    return state_rot(c),ret,c.events.copy(),c.writes.copy()
def forecast(st,q,a):
    if a in rot.ALL:return rot.goal(st,q,a)
    b,meta,cache,pending,ring,cursor,flag,window=map(bytearray,st);x=ANM-DATA
    counts=Counter();events=[];changed=set()
    def store(buf,k,base,v):
        put(buf,k,v);changed.update(range(base+k,base+k+4))
    def dev(slot,*args):
        events.append((slot,(DEV,*args),summary(b[x],b[x+0xbc:x+0xd4],cache,pending,ring,get(flag)),cursor.hex(),sha(bytes(window))))
    def submit():store(b,x+0xc0,DATA,get(b,x+0xc0)+1)
    def flush():
        n=get(pending);events.append((FLUSH,n))
        if n:
            dev(89,0x144);dev(83,4,(n*2)&MASK,get(ring,4),28)
            submit();store(ring,4,RING,get(ring));store(pending,0,PENDING,0);counts['flush']+=1
    n=q['number'];p=get(cursor);at=p-FIRST
    end=p+(0 if a==POINT else (n+1)*20)
    if end>=COLORED:
        counts['capacity']+=1
        if end==COLORED:counts['exact_limit']+=1
    else:
        flush()
        data=q['data']
        for j in range(n):
            if a==POINT:vx,vy=q['coords'][:2];color=q['left']
            else:
                vx,vy=[f(single(get(data,k))+single(get(data,8+j*8+k)))for k in (0,4)]
                color=get(data,256+j*4)
            for index,val in enumerate([fbits(vx+single(get(b,x+0xcc))),fbits(vy+single(get(b,x+0xd0))),0,fbits(1.),color]):
                store(window,at+j*20+index*4,FIRST,val)
        if a==POINT and get(flag):
            flush();store(flag,0,FLAG,0);dev(57,14,0);counts['clear14']+=1
        elif a==PATH and get(flag):counts['retain14']+=1
        if cache[6]!=1:cache[6]=1;changed.add(CACHE+6)
        events.append((STAGE,2))
        if b[x]!=2:
            flush()
            for op,param in zip((5,6,2,3,4,1),STAGES[2]):dev(67,0,op,param)
            b[x]=2;changed.add(ANM);counts['stage']+=1
        dev(89,0x44)
        dev(83,1 if a==POINT else 3,1 if a==POINT else n-1,p,20)
        store(cursor,0,COLORED,p+20*n);submit();counts['draws']+=1
    return tuple(map(bytes,(b,meta,cache,pending,ring,cursor,flag,window))),0,events,changed,counts
def run(seed,n):
    previous=rot.trial(seed,n)
    plan,cpus=start();obs=previous['observations'];errors=previous['differences']
    for c in cpus.values():setup_rot(c)
    for a in (POINT,PATH):
        h=hex(a);r=keyed(seed,h);bad=0;stats=Counter()
        hs={m:hashlib.sha256()for m in cpus};stores={m:hashlib.sha256()for m in cpus};hooks={};ref=hashlib.sha256()
        for m,c in cpus.items():
            pc=c.addr[a];length=plan['procedures'][h]['length']if m=='R'else c.img.procs[pc][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=pc,end=pc+length-1),length
        for j in range(n):
            st,q=generate(r,j,a);want=forecast(st,q,a)
            stats.update(want[4]);ref.update(stamp(*want[:3]))
            for m,c in cpus.items():
                load_rot(c,st);got=apply(c,a,q,j)
                err=audit(want,got)
                if err:bad+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,**err))
                hs[m].update(stamp(*got[:3]));stores[m].update(repr(got[3]).encode())
        blocks={}
        for m,c in cpus.items():
            hook,length=hooks[m];c.v.hook_del(hook);blocks[m]=c.seen(a,length)
        obs[h]=dict(cases=n,paths=stats,models=plan['procedures'][h]['details']['models'],expected=ref.hexdigest(),hashes={m:v.hexdigest()for m,v in hs.items()},
            store_sequences={m:v.hexdigest()for m,v in stores.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=bad)
    return dict(observations=obs,differences=errors,summary=dict(roots=len(obs),cases=n*len(obs),
        invocations=previous['summary']['invocations']+sum(c.calls for c in cpus.values()),failures=sum(v['failures']for v in obs.values())))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
