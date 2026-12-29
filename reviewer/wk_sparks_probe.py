"""Compare the complete effect call, object publication and release, retaining chronological storage evidence."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_actor_probe as actor
import spawn_check as S
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
ANGLE,SIZE,REVERSE=0x54bf50,0x54bd90,0x54da60
TAKE,NEW,CTOR,DEFAULT,ALLOC,TWEEN=0x4cacd0,0x4633bd,0x406f30,0x404cf0,0x4d6b50,0x4044b0
EFFECTS=(ANGLE,SIZE,REVERSE)
OWNER,SIDES,ACTORS=actor.OWNER,actor.SIDES,actor.ACTORS
PANEL=actor.PANEL
TEMPLATE=DATA+0x62000
RES=DATA+0x51000
HEAP=DATA+0x67300
WIDTH=0x634
EXT=[(OWNER,0x130),(SIDES,120),*((a+0x6410,0x50)for a in actor.POOLS),(ACTORS,0x1000),
     (PANEL,0x1a00),(RES,0x80),(TEMPLATE,WIDTH),(HEAP-32,WIDTH+64)]
RNG=[S.RNG1,S.RNG4]
def single_float(x):return single(fbits(x))
PI=single_float(3.141592653589793)
def wrap(x):
    for unused in range(34):
        if abs(x)<=PI:return x
        x=single_float(x+(-2. if x>0 else 2.)*PI)
    return x
def direction(before,root):
    s=before[4 if root==REVERSE else 5]
    ran=get(s,4)*48271%2147483647%get(s,16)
    heading=single(get(before[9],0x70))
    angle=single_float(single_float(PI/180)*20.)
    den=single_float(single_float(get(s,16))/2.-1.)
    offset=single_float(single_float(single_float(single_float(ran)/den)-1.)*angle)
    h=wrap(single_float(heading+offset))
    if root==REVERSE:h=wrap(single_float(h+PI))
    return fbits(h)
def make_world(seed,j,root):
    rows,globals_,_,_,data=S.seed_state(seed,j,S.CREATE)
    rows=list(map(bytearray,rows));r=keyed(seed,'effect/'+str(root)+'/'+str(j))
    prior,env=actor.fixture(r,j,actor.FADE)
    focus,dynamic,_,_,_=env
    more={a:bytearray(prior[a]if a in prior else r.randbytes(n))for a,n in EXT}
    template=S.ORIGINALS-S.ORIGIN+data['chosen']*S.WIDTH
    more[TEMPLATE][:]=rows[3][template:template+WIDTH]
    put(more[TEMPLATE],0x28,142)
    put(rows[3],0x210,TEMPLATE-142*WIDTH)
    put(rows[3],S.SCRIPTS-S.ORIGIN+142*4,S.CODE)
    who=more[OWNER];panel=more[PANEL];g=more[SIDES]
    source=(get(who,0x124)-SIDES)//60
    for i in range(2):
        put(g,i*60+40,RES+64*i)
        put(more[RES],64*i+16,S.ORIGIN if i==source else 0)
        put(more[RES],64*i+24,0)
    # Active animation in slot five, allocation head in slot four.
    slot=S.mark(5)
    put(who,0x14,get(rows[0],slot+0x4d8))
    put(rows[0],slot+0x604,2 if j%2 else 0);put(rows[0],slot+0x570,PANEL)
    put(panel,0x1928+12,0)
    heading=(0.,-0.,PI,-PI,PI*5,-PI*6,PI*99,-PI*99,r.uniform(-49.,49.))[j%9]
    put(who,0x70,fbits(heading))
    if root==TAKE:
        if j%6==0:
            put(rows[1],4,0);put(rows[1],16,S.FREES)
        else:
            h=S.mark(4)
            if j%6 in (1,2):put(rows[0],h+0x640,0)
            if j%6 in (1,4):put(rows[0],h+0x63c,0)
    return tuple(map(bytes,rows))+tuple(bytes(more[a])for a,n in EXT)+(S.LOCK_INIT,),globals_,(focus,dynamic,0,HEAP,0)
def protect(c,p,n):
    check(p>=c.img.code_end,'global outside data')
    c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
def setup(c,plan,roots):
    S.setup(c)
    c.g=c.addr[SIDES+48]-48;c.lock=c.addr[actor.LOCK];c.mutex[c.lock]=2
    protect(c,c.g,120);protect(c,c.lock,48)
    c.regions+=[(c.g if a==SIDES else a,n)for a,n in EXT]+[(c.lock,48)]
    c.ticket=c.arena=None
    if c.mode!='R':
        c.ticket=c.img.symbols['_actor_heap'];c.arena=c.img.symbols['_arena']
        for p in (c.ticket,c.arena):protect(c,p,12);c.regions.append((p,12))
    c.ops=[];c.rng=[];c.cold=[];c.cold_calls=[];c.ctor=False;c.vmsteps=[]
    c.lens={};c.touched={}
    def rootblock(v,p,n,root):
        start=c.addr[root];check(p>=start and p+n<=start+c.lens[root],'root block bounds')
        c.touched[root].add((p-start,n))
    for h in roots:
        p=c.addr[h];size=plan['procedures'][hex(h)]['length']if c.mode=='R'else c.img.procs[p][0][1]
        c.lens[h]=size;c.touched[h]=set()
        c.v.hook_add(UC_HOOK_BLOCK,rootblock,h,begin=p,end=p+size-1)
    def write(v,k,p,n,x,extra):
        if STACK-65536<=p and p+n<=STACK or p==0:return
        if any(a<=p and p+n<=a+48 for a in c.mutex):return
        if c.mode!='R'and (c.ticket<=p and p+n<=c.ticket+12 or c.arena<=p and p+n<=c.arena+12):return
        if c.g<=p<c.g+120:p=p-c.g+SIDES
        if c.addr[S.SPEED]<=p<c.addr[S.SPEED]+4:p=p-c.addr[S.SPEED]+S.SPEED
        for a in RNG:
            if c.addr[a]<=p<c.addr[a]+24:p=p-c.addr[a]+a;break
        if p>=HEAP and p+n<=HEAP+WIDTH and c.ctor:
            c.cold.append((p-HEAP,n,x&((1<<(n*8))-1)))
        else:c.ops.append((p,n,x&((1<<(n*8))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
    def calls(v,p,n,k):
        sp=v.reg_read(SP);obj=v.reg_read(CX)
        a=get(c.read(sp+4,4));b=get(c.read(sp+8,4))
        def external(value):
            target=get(c.read(sp,4));check(c.img.code(target),'native service caller')
            v.reg_write(SP,sp+4);v.reg_write(AX,value);v.reg_write(IP,target)
        if k==S.NEXT:
            index=next(i for i,x in enumerate(RNG)if obj==c.addr[x])
            b0=c.read(obj,24);c.rng.append((index,get(b0,4)*48271%2147483647%get(b0,16)))
        elif k==TWEEN:c.callsites.append(('tween',obj,a,b,*struct.unpack('<2I',c.read(get(c.read(sp+12,4)),8)),*struct.unpack('<2I',c.read(get(c.read(sp+16,4)),8))))
        elif k==actor.FADE:c.callsites.append(('finish',obj))
        elif k==actor.LOOK:c.callsites.append(('actor',obj,a))
        elif k==actor.RELEASE:c.callsites.append(('release',obj))
        elif k==actor.CALLBACK:c.callsites.append(('callback',a,b))
        elif k==actor.FREE:
            check(c.live and not c.frees and c.focus==a and c.read(c.lock+40,8)==word(41)+word(1),'wrong free')
            c.live=0;c.frees=1;c.callsites.append(('free',a))
            if c.mode=='R':external(0)
        elif k==ALLOC:
            check(get(c.read(obj,4))==c.addr[0x5a7220],'PMR resource')
            c.callsites.append(('allocate',a,b))
        elif k==NEW:
            check(not c.used and a==WIDTH and c.read(c.lock+40,8)==word(41)+word(1),'unexpected request')
            c.used=a;c.callsites.append(('new',a))
            if c.mode=='R':external(HEAP)
        elif k==CTOR:
            check(c.used==WIDTH and obj==HEAP,'constructor owner')
            c.ctor=True;c.callsites.append(('construct',obj))
        elif k==DEFAULT:
            if c.ctor:c.cold_image=c.read(HEAP,WIDTH)
            c.ctor=False;c.callsites.append(('defaults',obj))
        elif k==0x465370 and c.ctor:c.cold_calls.append(('fill',a-HEAP,b,get(c.read(sp+12,4))))
    for h in (S.NEXT,TWEEN,actor.FADE,actor.LOOK,actor.RELEASE,actor.CALLBACK,actor.FREE,ALLOC,NEW,CTOR,DEFAULT,0x465370):
        if h in c.addr:
            p=c.addr[h];c.v.hook_add(UC_HOOK_CODE,calls,h,begin=p,end=p)
def rebase(c,rows,inward):
    result=list(rows)
    for i in (0,4):result[9+i]=actor.adjust(c,EXT[i][0],rows[9+i],inward)
    return tuple(result)
def restore(c,rows,globals_,env):
    c.focus,c.live,c.frees,base,c.used=env
    check(base==HEAP and not c.held,'restore bounds')
    state=rebase(c,rows,True)
    if c.mode!='R':
        state+=(word(c.focus)+word(c.live)+word(c.frees),word(HEAP)+word(WIDTH)+word(c.used))
    S.start_frame(c,state,globals_)
    c.ctor=False;c.cold.clear();c.cold_calls.clear();c.cold_image=None;c.ops.clear();c.rng.clear();c.os.clear()
def invoke(c,root,j):
    cx=S.POOL if root==TAKE else OWNER
    args=()if root==TAKE else (j,j^MASK,0,142)
    ret=c.call(root,ecx=cx,args=args,clobber=j,limit=180000)
    check(not c.ctor and not c.bad and not c.held and c.read(0,4)==word(MASK),'bad write or stack '+str(c.bad[:3]))
    check(c.read(c.addr[S.ANM],4)==word(S.POOL) and all(c.read(k,48)==S.LOCK_INIT for k in c.mutex),'unbalanced globals')
    if c.mode!='R':
        check(c.read(c.ticket,12)==word(c.focus)+word(c.live)+word(c.frees),'native actor ledger')
        check(c.read(c.arena,12)==word(HEAP)+word(WIDTH)+word(c.used),'native animation ledger')
    rows=rebase(c,tuple(c.read(p,n)for p,n in c.regions[:10+len(EXT)]),False)
    state=(c.focus,c.live,c.frees,HEAP,c.used)
    cold=(c.cold_image,tuple(c.cold_calls),tuple(sorted({i for p,n,_ in c.cold for i in range(p,p+n)})))
    return (rows,ret,state,tuple(c.callsites),tuple(c.rng),tuple(c.ops),cold)
def check_effect(seed,j,h,before,env,x,stats):
    rows,ret,st,trace,draws,writes,ctor=x
    ob,tab,g,bank=rows[:4];owner=rows[9];target=env[0];obj=S.mark(4);old=S.mark(5)
    check(ret==get(before[9],0xac) and not ctor[0] and not st[-1],'return or allocation')
    tags=Counter(e[0]for e in trace)
    for tag in ('create','take','template','run','position','attach','finish'):check(tags[tag]==1,'missing '+tag)
    check(('create',S.ORIGIN,142,OWNER+0x54,direction(before,h),MASK,0)in trace,'issued parameters '+str(trace[:8]))
    gen=((get(before[2])+1)&65535)or 1
    check(get(g)==gen and get(ob,obj+0x4d8)==gen<<16|4 and ob[obj+0x644]==1,'allocation identity')
    check(get(bank,0x238)==(get(before[3],0x238)+1)&MASK,'counter')
    check(draws[0][0]==int(h!=REVERSE),'first stream')
    for idx in (0,1):
        stream=bytearray(before[idx+4]);s=get(stream,4)
        for sid,value in draws:
            if sid==idx:
                s=(48271*s)%2147483647;check(value==s%get(stream,16),'generator')
                put(stream,4,s);put(stream,20,s)
        check(rows[4+idx]==stream,'generator state')
    if h in (REVERSE,SIZE):
        colors=draws[-(4 if h==REVERSE else 3):]
        check(all(i==int(h==SIZE) for i,_ in colors),'color stream')
        rgb=[64+(colors[2][1]&63),64+(colors[1][1]&(63 if h==REVERSE else 127)),127+(colors[0][1]&127)]
        if h==REVERSE:rgb.append(96+(colors[3][1]&63))
        check(ob[obj+0x4ac:obj+0x4ac+len(rgb)]==bytes(rgb),'channels')
        if h==SIZE:
            q=obj+0x1f8
            check(ob[q:q+16]==struct.pack('<4f',1.,1.,3.,3.)and ob[q+32:q+40]==struct.pack('<2f',1.,1.)and
                  get(ob,q+60)==20 and get(ob,q+64)==0,'transition')
            check(('tween',S.ptr(4)+0x1f8,20,0,*map(fbits,(1.,1.,3.,3.)))in trace,'transition arguments')
    finished=bool(before[9][0x114]);dynamic=env[1] and not finished
    if finished:
        check(owner==before[9]and not tags['release']and st==env,'repeat')
    else:
        check(get(owner,0xdc)==0 and get(owner,0x9c)==2 and get(owner,0x5c)==fbits(.1),'completion')
        check(('release',target)in trace and get(rows[13],target-ACTORS+0x90)==0 and not get(rows[13],target-ACTORS+0x14)&1,'release')
        check(ob[old+0x614:old+0x620]==owner[0x54:0x60]and get(ob,old+0x454)==1,'signal')
        check(tags['free']==st[2]==int(dynamic)and tags['callback']==int(bool(j%2)),'release path')
    heading=single(get(before[9],0x70))
    stats['source'+str((get(before[9],0x124)-SIDES)//60)]+=1;stats['target'+str(int(bool(get(before[9],0xdc)&0xf0000)))]+=1
    stats['repeat'if finished else 'freed'if dynamic else'pool']+=1
    stats['upper'if heading>PI else 'lower'if heading<-PI else 'normal']+=1;stats['large']+=int(abs(heading)>70.*PI)
    stats['draws']+=len(draws);stats['callback']+=tags['callback']
def check_take(seed,j,h,before,env,x,stats):
    rows,p,state,trace,draws,writes,cold=x
    check(not draws and before[2:17]==rows[2:17],'nonlocal storage')
    if get(before[1],4)==0:
        stats['empty']+=1
        check(p==HEAP and state==(*env[:-1],WIDTH) and before[:2]==rows[:2],'fallback')
        check(trace==(('take',),('allocate',WIDTH,4),('enter',2),('new',WIDTH),('leave',2),('construct',HEAP),('defaults',HEAP)),'allocation order '+str(trace))
        want=bytearray(WIDTH);touched=set(range(WIDTH))
        for off in (0x45e,0x582):
            want[off:off+2]=before[17][32+off:34+off];touched.difference_update([off,off+1])
        check(cold==(bytes(want),tuple(('fill',k,0,64)for k in (0x3d4,0x414,0x5b4)),tuple(sorted(touched))),'cold constructor')
        check(rows[17][:32]==before[17][:32] and rows[17][-32:]==before[17][-32:]and get(rows[17],32+0x4dc)==65535,'end guards and sentinel')
    else:
        check(p==S.ptr(4)and trace==(('take',),)and not cold[0]and state==env,'pool take')
        ob,free=map(bytearray,before[:2]);o=S.mark(4);prev=get(ob,o+0x63c);nxt=get(ob,o+0x638)
        has_owner=get(ob,o+0x640)
        if has_owner and get(free,16)==p+0x634:put(free,16,prev)
        if nxt:put(ob,nxt-S.POOL+8,prev)
        if prev:put(free,4,nxt)
        for d in [0x638,0x63c,0x640,0x564,0x568]:put(ob,o+d,0)
        put(ob,o+0x4dc,get(ob,o+0x648));ob[o+0x644]=1
        for off in (0x50c,0x52c,0x53c):ob[o+off:o+off+16]=word(S.POOL)+bytes(12)
        check((ob,free)==rows[:2]and before[17:]==rows[17:],'node and occupancy')
        stats['owned'if has_owner else'bare']+=1;stats['last'if not nxt else'next']+=1;stats['first'if not prev else'prev']+=1
def pack(x):
    return hashlib.sha256(b''.join(x[0])+repr(x[1:]).encode()).digest()
def delta(x,y):
    body=[(i,mismatch(a,b))for i,(a,b)in enumerate(zip(x[0],y[0]))if a!=b]
    parts=[i for i in range(1,len(x))if x[i]!=y[i]]
    i=next((i for i,(a,b)in enumerate(zip(x[5],y[5]))if a!=b),min(len(x[5]),len(y[5])))
    return dict(areas=body,parts=parts,first=i,reference=x[5][i:i+3],observed=y[5][i:i+3],order_only=not body and parts==[5])
def direct(seed,n,mode='direct'):
    plan,cpus=start();obs={};diff={}
    roots=(TAKE,)if mode=='take'else EFFECTS if mode=='effects'else (TAKE,*EFFECTS)
    for c in cpus.values():setup(c,plan,roots)
    for h in roots:
        key=hex(h);stats=Counter();diagnostic={};expected=hashlib.sha256()
        hashes,writes,cold_w=({m:hashlib.sha256()for m in cpus}for _ in range(3))
        for j in range(n):
            before,g,env=make_world(seed,j,h)
            for m,c in cpus.items():
                restore(c,before,g,env);z=invoke(c,h,j)
                if m=='R':
                    (check_take if h==TAKE else check_effect)(seed,j,h,before,env,z,stats)
                    baseline=z;expected.update(pack(z));order=tuple(c.cold)
                if tuple(c.cold)!=order:
                    k=next((i for i,(a,b)in enumerate(zip(order,c.cold))if a!=b),min(len(c.cold),len(order)))
                    t=diagnostic.setdefault(m,dict(n=0,first=j,at=k,ref=order[k:k+2],other=c.cold[k:k+2]));t['n']+=1
                if z!=baseline or tuple(c.cold)!=order:
                    t=diff.setdefault(key,{}).setdefault(m,dict(n=0,j=j,first=delta(baseline,z)));t['n']+=1
                hashes[m].update(pack(z));writes[m].update(repr(z[5]).encode());cold_w[m].update(repr(c.cold).encode())
        blocks={}
        for m,c in cpus.items():
            hits=sorted(c.touched[h]);blocks[m]=dict(body=c.lens[h],blocks=hits,covered=len({i for k,l in hits for i in range(k,k+l)}))
        obs[key]=dict(cases=n,paths=stats,models=['SRW locks, native allocation and release'],expected=expected.hexdigest(),
          hashes={m:r.hexdigest()for m,r in hashes.items()},writes={m:r.hexdigest()for m,r in writes.items()},diagnostic=diagnostic,
          cold_writes={m:r.hexdigest()for m,r in cold_w.items()},failures=len(diff.get(key,{})),blocks=blocks,
          same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=n*len(roots),roots=len(roots),invocations=sum(c.calls for c in cpus.values()),failures=len(diff)),
        differences=diff,observations=obs)


def history(seed,n):
    plan,cpus=start();counts=Counter();paths=Counter()
    for c in cpus.values():setup(c,plan,(TAKE,*EFFECTS))
    signatures={m:hashlib.sha256()for m in cpus}
    def next_step(c,j):
        c.callsites.clear();c.draws.clear();c.rng.clear();c.ops.clear();c.os.clear()
        return invoke(c,TAKE,j)
    for i in range(n):
        j=3*(i//2)+1+i%2
        root=EFFECTS[i%3];alt=EFFECTS[(i+1)%3]
        start0,globals_,env=make_world(seed,j,root)
        for m,c in cpus.items():
            restore(c,start0,globals_,env)
            # Each CPU takes a snapshot of its own state, including live list membership.
            owned=rebase(c,tuple(c.read(p,n)for p,n in c.regions[:10+len(EXT)]),False)
            globals0={a:c.read(c.addr[a],len(v))for a,v in globals_.items()}
            own_env=(c.focus,c.live,c.frees,HEAP,c.used)
            check(owned==start0 and globals0==globals_ and own_env==env,'initial snapshot')
            a=invoke(c,root,j)
            if m=='R':check_effect(seed,j,root,owned,own_env,a,paths)
            b=next_step(c,j+1)
            check(b[1]==S.ptr(6),'second pool slot')
            restore(c,owned,globals0,own_env)
            wrong=invoke(c,alt,j)
            prediction=next_step(c,j+1)
            check(wrong[0]!=a[0] and prediction[0]!=b[0],'indistinguishable prediction')
            restore(c,owned,globals0,own_env)
            corrected=invoke(c,root,j)
            check(corrected==a and next_step(c,j+1)==b,'correction')
            counts['corrected']+=1
            restore(c,a[0],globals0,a[2])
            check(next_step(c,j+1)==b,'midpoint replay')
            counts['midpoint']+=1
            observed=[pack(z)for z in (a,b,wrong,prediction)]
            for label,indices in [('omitted_rng',(4 if root==REVERSE else 5,)),('omitted_generation',(2,)),('omitted_free_list',(0,1))]:
                partial=list(owned)
                for k in indices:partial[k]=a[0][k]
                restore(c,partial,globals0,own_env)
                z=invoke(c,root,j)
                check(z[0]!=a[0] and z[5]!=a[5],'undetected '+label)
                observed.append(pack(z));counts[label]+=1
            if m=='R':wanted=observed
            check(observed==wanted,'history difference '+m+' '+str(i))
            signatures[m].update(b''.join(observed))
    hashes={m:q.hexdigest()for m,q in signatures.items()}
    return dict(summary=dict(roots=4,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),history=counts,
                paths=paths,differences={},expected=hashes['R'],hashes=hashes)
if __name__=='__main__':
    routine=history if sys.argv[3]=='history'else direct
    print(json.dumps(routine(sys.argv[1],int(sys.argv[2]),*sys.argv[3:]) if routine==direct else history(sys.argv[1],int(sys.argv[2]))))
