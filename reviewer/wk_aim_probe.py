"""Two real callbacks, from the two players through RNG1 and animation lookup."""
import sys,math
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_sparks_probe as effects
from collections import Counter
from unicorn import UC_HOOK_CODE
S=effects.S
AIM,JITTER,ARC=0x54b830,0x54b9a0,0x47a500
PLAYERS=(DATA+0x70800,DATA+0x72000)
OWNER=effects.OWNER;SIDES=effects.SIDES
SIZES=(0x6a0,0x6a0)
f=effects.single_float
def prepare(c,plan):
    effects.setup(c,plan,(AIM,JITTER))
    c.angles=[]
    def angle(v,p,n,extra):
        y,x=struct.unpack('<dd',c.read(v.reg_read(SP)+4,16))
        check(math.isfinite(x)and math.isfinite(y)and f(y)==y and f(x)==x,'non-finite arc boundary')
        c.angles.append((fbits(y),fbits(x)))
    a=c.addr[ARC];c.v.hook_add(UC_HOOK_CODE,angle,begin=a,end=a)
def frame(seed,j,h,history=False):
    state,g,env=effects.make_world(seed,j,effects.SIZE)
    r=keyed(seed,'aim/'+hex(h)+'/'+str(j))
    z=list(map(bytearray,state));event=z[9];sides=z[10];pool=z[0];gen=z[4]
    who=(get(event,0x124)-SIDES)//60
    people=[bytearray(r.randbytes(n))for n in SIZES]
    for i,v in enumerate(people):
        put(sides,60*i+4,PLAYERS[i])
        for k in (0x68c,0x690):put(v,k,fbits(r.uniform(-420,420)))
    points=[(0.,0.),(-0.,0.),(0.,-0.),(-0.,-0.),(1.,0.),(-1.,0.),(-1.,-0.),(0.,1.),(0.,-1.),
            (1.,1.),(-1.,1.),(-1.,-1.),(1.,-1.),(1e-20,-1e-20),(1.e10,1.e-8),(-1.e11,1.e-6),
            (1.,f(math.sqrt(2.)-1)),(-1.,-f(math.sqrt(2.)-1))]
    if history:
        x,y,px,py=r.randint(-80,120),r.randint(-160,120),0.,0.
        px=x-1.;py=y
    elif j%29<len(points):
        x,y=points[j%29];px=py=0.
    else:x,y,px,py=(r.uniform(-600.,600.) for _ in range(4))
    for b,k,t in ((event,0x54,x),(event,0x58,y),(people[who],0x68c,px),(people[who],0x690,py)):put(b,k,fbits(t))
    stream=r.randrange(1,0x7fffffff)if history else r.choice([0,1,2,48271,0x7ffffffe,0x7fffffff,MASK,r.getrandbits(32)])
    limit=(4,5,7,13,18,100,255,256,4095,65536,0xffff00,0xffffff,0x1ffffff,0x7ffffffe,MASK)[j%15]
    put(gen,4,stream);put(gen,16,limit);put(gen,20,r.getrandbits(32))
    if h==JITTER and not history:
        sel=j%10
        current=get(pool,S.mark(5)+0x4d8)
        if sel==1:handle=0
        elif sel==2:handle=current^0x10000
        elif sel==3:handle=(current&0xffff0000)|4
        elif 4<=sel<=8:
            handle=0x531affff
            for group in range(4):
                idx=S.mark(group);head=0x714+8*(group%2)+32*(group//2)
                put(pool,head,S.ptr(group)+0x50c)
                put(pool,head+4,S.ptr(group)+0x50c)
                put(pool,idx+0x4d8,handle if group==sel-5 else handle-(group+1)*0x10000)
                put(pool,idx+0x50c,S.ptr(group));put(pool,idx+0x510,0)
        else:handle=current
        put(event,0x14,handle)
    return (tuple(map(bytes,z)),g,env,tuple(map(bytes,people)))
def restore(c,world):
    rows,g,env,pl=world;effects.restore(c,rows,g,env)
    for p,q in zip(PLAYERS,pl):c.write(p,q)
def current(c,g):
    rows=effects.rebase(c,tuple(c.read(p,n)for p,n in c.regions[:10+len(effects.EXT)]),False)
    return rows,{p:c.read(c.addr[p],len(g[p]))for p in g},(c.focus,c.live,c.frees,effects.HEAP,c.used),tuple(c.read(p,n)for p,n in zip(PLAYERS,SIZES))
def clear(c):
    c.ops.clear();c.events=[];c.os.clear();c.draws.clear();c.callsites.clear();c.rng.clear();c.cold.clear();c.cold_calls.clear();c.angles.clear()
def invoke(c,world,h,j):
    clear(c)
    result=c.call(h,ecx=OWNER,args=(j^MASK,),limit=100000,clobber=j)
    check(not c.bad and not c.held and c.read(0,4)==word(MASK) and all(c.read(p,48)==S.LOCK_INIT for p in c.mutex),'unbalanced call')
    check(get(c.read(c.addr[S.ANM],4))==S.POOL,'manager binding')
    rows,g,env,pl=current(c,world[1])
    check((g,env,pl)==world[1:],'unexpected player or ambient write')
    return rows,result,tuple(c.callsites),tuple(c.rng),tuple(c.angles),tuple(c.ops)
def expected(world,h,j,stats):
    rows,globals_,env,people=world;z=list(map(bytearray,rows))
    owner=z[9];gen=z[4];m=z[0];who=(get(owner,0x124)-SIDES)//60
    stats['side'+str(who)]+=1
    modulus=get(gen,16);new=get(gen,4)*48271%2147483647
    put(gen,4,new);put(gen,20,new)
    raw=new%modulus
    rate=f(f(f(raw)/f(f(modulus)/2.-1.))-1.)
    logs=[('next',3),('enter',1),('leave',1)];arcs=[]
    if h==AIM:
        x=f(single(get(owner,0x54))-single(get(people[who],0x68c)))
        y=f(single(get(owner,0x58))-single(get(people[who],0x690)))
        if not x and not y:
            theta=f(math.pi/2.);stats['same_position']+=1
        else:
            angle=math.atan2(y,x);theta=f(angle)
            arcs.append((fbits(y),fbits(x)));stats['atan2']+=1
            stats['quadrant'+str((int(x<0)<<1)|int(y<0))]+=1
            if not x or not y:stats['axis']+=1
            if x<0 and not y:stats['negative_zero' if fbits(y)>>31 else'positive_zero']+=1
        v=f(f(f(f(effects.PI/180.)*rate)*2.)+theta)
        stats['wrap_plus'if v>effects.PI else'wrap_minus'if v<-effects.PI else'ordinary']+=1
        put(owner,0x70,fbits(effects.wrap(v)));put(owner,0x6c,fbits(16.))
    else:
        put(owner,0x54,fbits(f(single(get(owner,0x54))+f(rate*32.))))
        hnd=get(owner,0x14);idx=hnd&0xffff;hit=None
        logs.append(('lookup',S.POOL,hnd))
        if not hnd:stats['null']+=1
        elif idx==65535:
            for group in range(4):
                if get(m,S.mark(group)+0x4d8)==hnd:hit=group;break
            stats['fallback_miss'if hit is None else'fallback'+str(hit)]+=1
        elif not m[S.mark(idx)+0x644]:stats['inactive']+=1
        elif get(m,S.mark(idx)+0x4d8)!=hnd:stats['stale']+=1
        else:hit=idx;stats['normal']+=1
        if hit is not None:
            stats['hits']+=1
            for d in (0x54,0x58):put(m,S.mark(hit)+d,fbits(2.))
    return tuple(map(bytes,z)),0,tuple(logs),((0,raw),),tuple(arcs)
def payload(z):return hashlib.sha256(b''.join(z[0])+repr(z[1:]).encode()).digest()
def delta(z,want,ops,baseline):
    k=next((i for i,(a,b)in enumerate(zip(ops,baseline))if a!=b),min(len(ops),len(baseline)))
    return dict(parts=[i for i in range(1,len(want))if z[i]!=want[i]],areas=[(i,mismatch(a,b))for i,(a,b)in enumerate(zip(z[0],want[0]))if a!=b],
       first=k,observed=ops[k:k+3],reference=baseline[k:k+3],arguments=z[4],expected=want[4],events=z[2])
def direct(seed,n):
    plan,cpus=start();obs={};bad={}
    for c in cpus.values():prepare(c,plan)
    for h in (AIM,JITTER):
        key=hex(h);stats=Counter();truth=hashlib.sha256()
        scores,writes=({m:hashlib.sha256()for m in cpus}for _ in range(2))
        for j in range(n):
            world=frame(seed,j,h);want=expected(world,h,j,stats)
            truth.update(payload(want))
            for m,c in cpus.items():
                restore(c,world);z=invoke(c,world,h,j)
                if m=='R':baseline=z[-1]
                scores[m].update(payload(z[:-1]));writes[m].update(repr(z[-1]).encode())
                if z[:-1]!=want or z[-1]!=baseline:
                    changes=delta(z[:-1],want,z[-1],baseline)
                    check(m!='R','oracle '+str((j,changes)))
                    t=bad.setdefault(key,{}).setdefault(m,dict(n=0,case=j,first=changes));t['n']+=1
        blocks={}
        for m,c in cpus.items():
            hit=sorted(c.touched[h])
            blocks[m]=dict(body=c.lens[h],blocks=hit,covered=len({i for k,w in hit for i in range(k,k+w)}))
        obs[key]=dict(cases=n,failures=len(bad.get(key,{})),models=['OS mutex/thread identity'],paths=stats,blocks=blocks,
              same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],hashes={m:s.hexdigest()for m,s in scores.items()},
              writes={m:s.hexdigest()for m,s in writes.items()},expected=truth.hexdigest())
    return dict(summary=dict(roots=2,cases=2*n,invocations=sum(c.calls for c in cpus.values()),failures=len(bad)),
        observations=obs,differences=bad)
def history(seed,n):
    plan,cpus=start();stats=Counter();hist=Counter();hs={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():prepare(c,plan)
    def forward(c,start,j):
        a=invoke(c,start,AIM,j)
        mid=current(c,start[1])
        b=invoke(c,mid,JITTER,j)
        before=current(c,start[1])
        clear(c)
        h=effects.SIZE if j%2 else effects.ANGLE
        effect=effects.invoke(c,h,j)
        return (a,b,effect),mid,before
    for j in range(n):
        input0=frame(seed,j,AIM,True)
        for m,c in cpus.items():
            restore(c,input0);base=current(c,input0[1])
            check(base==input0,'world state')
            canonical,mid,before=forward(c,base,j)
            a,b,effect=canonical
            if m=='R':
                check(a[:-1]==expected(base,AIM,j,stats) and b[:-1]==expected(mid,JITTER,j,stats),'standalone expectations')
                effects.check_effect(seed,j,effects.SIZE if j%2 else effects.ANGLE,before[0],before[2],effect,stats)
            actor=base[0][9];owner=(get(actor,0x124)-SIDES)//60
            players=list(map(bytearray,base[3]))
            put(players[owner],0x68c,get(actor,0x54));put(players[owner],0x690,fbits(single(get(actor,0x58))+1.))
            pred=(*base[:3],tuple(map(bytes,players)))
            restore(c,pred);wrong,missed,_=forward(c,pred,j)
            check(get(wrong[0][0][9],0x70)!=get(a[0][9],0x70)and wrong[2][3]!=effect[3],'prediction did not affect next call')
            restore(c,base);fixed,_,_=forward(c,base,j)
            check(fixed==canonical,'bad correction');hist['corrected']+=1
            restore(c,mid);again=invoke(c,mid,JITTER,j)
            clear(c);next_effect=effects.invoke(c,effects.SIZE if j%2 else effects.ANGLE,j)
            check(again==b and next_effect==effect,'midpoint');hist['midpoint']+=1
            restore(c,base)
            c.v.mem_write(c.addr[S.RNG1],before[0][4])
            changed=invoke(c,base,AIM,j)
            check(changed[0][4]!=a[0][4],'missed random state');hist['omitted_rng1']+=1
            partial=list(mid[0]);partial[9]=paint(partial[9],0x70,get(missed[0][9],0x70))
            mixed=(tuple(partial),*mid[1:])
            restore(c,mixed)
            drift=invoke(c,mixed,JITTER,j)
            clear(c);last=effects.invoke(c,effects.SIZE if j%2 else effects.ANGLE,j)
            check(last[3]!=effect[3] and last[0]!=effect[0],'missed stale heading');hist['omitted_heading']+=1
            data=b''.join(payload(t)for t in (*canonical,*wrong,changed,drift,last))
            if m=='R':truth=data
            check(data==truth,'cross-image timing');hs[m].update(data)
    out={m:d.hexdigest()for m,d in hs.items()}
    return dict(summary=dict(cases=n,windows=n,roots=4,failures=0,invocations=sum(c.calls for c in cpus.values())),
                differences={},history=hist,paths=stats,hashes=out,expected=out['R'])
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
