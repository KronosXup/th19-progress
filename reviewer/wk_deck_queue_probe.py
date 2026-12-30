"""Actual lookup, reservation, creation, callbacks and small numeric programs, plus the card list.
Only the existing OS and process heap boundaries of feedback_probe are used."""
import sys
sys.path[:0]=['/judge','/libpy']
from feedback_probe import *
FIND,FILL=0x4e09b0,0x4e0ee0
EFFECT,HANDLE,FLAT,PLACED=0x40fee0,0x410000,0x40ff30,0x40ff60
RESERVE=0x40ff90
HEADS=(FIND,FILL,HANDLE,EFFECT,FLAT,PLACED)
SERVICES={EFFECT:['process heap','OS thread and lock'],FLAT:['OS thread and lock'],PLACED:['OS thread and lock']}
MENU=DATA+0x80
WATCH=DATA+0x2000
LINKS=DATA+0x2200
NBYTES=0x5800
GOOD=0x87650005
STALE=0x87660005

def prepare(c,a):
    if a in (FIND,FILL):
        addr=c.addr[0x5d1a80]
        protect(c,addr,4);c.v.mem_write(addr,word(WATCH))
        c.v.hook_del(c.hook);c.bad=[]
        def write(v,ty,p,n,value,u):
            if STACK-65536<=p and p+n<=STACK:return
            if not(MENU<=p and p+n<=MENU+0x17bc):c.bad.append([p,n])
        c.v.hook_add(UC_HOOK_MEM_WRITE,write)
    elif a in (EFFECT,HANDLE):configure(c)
    else:setup(c)
    c.entry=None;c.reserve=[];c.output_at=[];c.created=[]
    def see(v,p,n,t):
        sp=v.reg_read(SP)
        if t==a:c.entry=sp
        elif t==RESERVE:c.reserve.append(v.reg_read(CX))
        elif t==DISPATCH:c.output_at.append(get(c.read(sp+4,4))-c.entry)
        elif t==CREATE:
            out,file,num,pos,angle,layer,opts,pointer=struct.unpack('<8I',c.read(sp+4,32))
            c.created.append((v.reg_read(CX),num,pos,angle,layer,opts,pointer))
    for t in (a,RESERVE,DISPATCH,CREATE):
        p=c.addr[t];c.v.hook_add(UC_HOOK_CODE,see,t,begin=p,end=p)
    c.n=load('plan')['procedures'][hex(a)]['length'] if c.mode=='R'else c.img.procs[c.addr[a]][0][1]
    p=c.addr[a];c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
    return c
def list_case(seed,j,a,paths):
    rand=keyed(seed,'menu/'+str(j)+'/'+str(a))
    buf=bytearray(rand.randbytes(NBYTES));p=MENU-DATA;w=WATCH-DATA;args=();ret=0
    if a==FIND:
        n=(0,1,39,17,4,9,23,37)[j%8]
        ids=[rand.randrange(13)for _ in range(39)]
        if n>=2 and j%3==0:ids[-1]=ids[n-1]=ids[1]
        item=(ids[n-1] if j%4<=1 and n else 100 if j%4==2 else rand.randrange(13))
        put(buf,p+0x304,n)
        for i,val in enumerate(ids):put(buf,p+0x308+4*i,val)
        args=(item,);want=bytearray(buf)
        if item in ids[:n]:
            ret=ids.index(item);paths['hit']+=1
            paths['duplicate']+=int(ids[:n].count(item)>1)
        else:paths['miss']+=1
    else:
        n=(0,1,17,39,64,3,511,512)[(j//2)%8];mode=j%2
        put(buf,p+0x17b8,mode);put(buf,w+0x2c,n)
        slots=list(range(n));rand.shuffle(slots)
        put(buf,w+0x20,LINKS+slots[0]*8 if slots else 0)
        values=[DATA+0x3800+k*4 for k in range(n)];rand.shuffle(values)
        for i,s in enumerate(slots):
            link=LINKS-DATA+s*8
            put(buf,link,values[i]);put(buf,link+4,LINKS+8*slots[i+1]if i+1<n else 0)
        want=bytearray(buf);put(want,p+0x3a4,n)
        for i,item in enumerate(values if mode else reversed(values)):put(want,p+0xfb8+4*i,item)
        paths['forward'if mode else'reverse']+=1;paths['full']+=int(n==512)
    paths['empty']+=int(not n)
    def play(c):
        c.write(DATA,buf);c.bad.clear()
        ret0=c.call(a,MENU,args=args,clobber=j,limit=40000)
        check(not c.bad and get(c.read(c.addr[0x5d1a80],4))==WATCH,'list write extent')
        return c.read(DATA,NBYTES)+word(ret0)
    return play,bytes(want)+word(ret)
def reserve_case(seed,j,a,paths):
    state,gl,info=generate(seed,j)
    rand=keyed(seed,'cursor-'+str(j))
    payload=rand.getrandbits(32)
    kind=info['kind'];src=QUEUE_BASE+info['at']+16
    before=list(state);b=bytearray(before[9]);b[LIVE:LIVE+4096]=bytes(4096)
    old=1023 if j%3==0 else rand.randrange(1024)
    mode=j%24
    if mode==1:old=1024
    if mode==2:old=-1
    put(b,32,old)
    stale=1024 if mode==0 else 0 if mode<3 else j%7
    for i in range(min(stale+1,1024)):
        put(b,LIVE+4*((old+1+i)%1024),STALE if i<stale else GOOD if j%2 else 0)
    before[9]=bytes(b);before=tuple(before)
    # Compute the cursor movement from the initialized ring, without running a second dispatcher.
    target=bytearray(b);index=-1;cursor=old;calls=[]
    for k in range(1024):
        prev=cursor;cursor=(cursor+1)%1024;put(target,32,cursor)
        token=get(target,LIVE+cursor*4)
        if not token:index=prev;break
        calls.append(('lookup',POOL,token))
        if token==GOOD:index=prev;break
        put(target,LIVE+cursor*4,0)
    valid=0<=index<1024;make=valid and a==EFFECT
    paths['exhausted']+=int(stale==1024);paths['invalid']+=int(old in (-1,1024))
    paths['wrap']+=int(old==1023);paths['accepted']+=int(valid)
    if make:paths['callback_'+str(kind)]+=1
    bits=((((info['generation']+1)&0xffff)or 1)<<16)|4
    if valid:put(target,LIVE+4*index,bits if make else payload)
    args=(kind,src,rand.getrandbits(32))if a==EFFECT else (payload,)
    def play(c):
        load_case(c,before,gl,info)
        c.payload.clear();c.ready.clear();c.reserve.clear();c.output_at.clear();c.created.clear()
        ret=c.call(a,QUEUE_BASE,args=args,clobber=j,limit=450000)
        check(not c.bad and not c.held and get(c.read(0,4))==MASK and
            all(c.read(p,48)==LOCK_INIT for p in c.mutex),'lock state or write violation')
        if c.arena:check(c.read(c.arena,12)==word(SCRATCH)+word(SPACE)+word(c.claims),'allocation boundary')
        after=tuple(c.read(p,n)for p,n in c.compare)
        if c.mode=='R':
            check(c.reserve==[QUEUE_BASE] and c.callsites[:len(calls)]==calls,'reservation path')
            check(ret==(index|0x80000000 if valid else 0) and after[9]==target,'ring output')
            if make:
                check(c.ready==[(INIT[kind-1],ptr(4),src,info['side'])]and c.claims==ALLOC[kind-1],'callback')
                check(c.output_at==[8] and ('service',kind,src,0)in c.callsites,'output argument reuse')
                check(get(after[0],mark(4)+0x4d8)==bits and after[0][mark(4)+0x5f8:mark(4)+0x610]==struct.pack('<6I',*CHANNELS[kind-1]),'created handle')
                check(get(after[1],4)==get(before[0],mark(4)+0x638) and len(c.created)==1,'pool advance')
                check(after[10][:16]==before[10][:16] and after[10][-16:]==before[10][-16:],'heap bounds')
            else:
                check(not c.ready and not c.claims and not c.created and not c.output_at and c.callsites==calls,'unexpected dispatch')
                check(after[:9]==before[:9]and after[10:]==before[10:],'unrelated state changed')
        return b''.join(after)+repr((c.callsites,ret,c.ready,c.payload,c.reserve,c.output_at,c.created)).encode()
    return play,None
def bank_case(seed,j,a,paths):
    state,gl,kw,r,info=seed_state(seed,j,CREATE)
    out,file,idx,point,angle,layer,opts,pointer=kw['args']
    info.update(opts=2,direct=0);extra=(j*0xfaf01213)&MASK
    if a==FLAT:
        args=(out,file,idx,layer,extra);point=angle=0
    else:
        args=(out,file,idx,point,angle,layer,extra);layer=-1
    paths['point']+=int(bool(point));paths['negative_layer']+=int(layer<0)
    def play(c):
        start_frame(c,state,gl);c.created.clear()
        v=perform(c,dict(addr=a,ecx=ORIGIN,args=args,limit=150000,clobber=j),OUTPUT)
        if c.mode=='R':
            expect(state,info,v,OUTPUT)
            check(c.created==[(ORIGIN,idx,point,angle,layer&MASK,2,0)],'real arguments')
        return trace_hash(v)+repr(c.created).encode()
    return play,None
def direct(seed,count):
    diffs={};obs={}
    for a in HEADS:
        plan,cpu=start()
        for c in cpu.values():prepare(c,a)
        h=hex(a);wanted=hashlib.sha256();actual={m:hashlib.sha256()for m in cpu};paths=Counter()
        make=list_case if a in (FIND,FILL)else reserve_case if a in (HANDLE,EFFECT)else bank_case
        for j in range(count):
            case,expected=make(seed,j,a,paths)
            for m,c in cpu.items():
                try:v=case(c)
                except Exception as err:raise ValueError((h,j,m,str(err)))from err
                if m=='R'and expected is None:expected=v
                if m=='R':wanted.update(expected)
                actual[m].update(v)
                if v!=expected:
                    d=diffs.setdefault(h,{}).setdefault(m,dict(n=0,case=j,first=mismatch(expected,v)))
                    d['n']+=1
        blocks={m:c.seen(a,c.n)for m,c in cpu.items()}
        lost=sum(d['n']for d in diffs.get(h,{}).values())
        obs[h]=dict(cases=count,failures=lost,blocks=blocks,models=SERVICES.get(a,[]),expected=wanted.hexdigest(),
            hashes={k:t.hexdigest()for k,t in actual.items()},same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=paths)
    return dict(observations=obs,differences=diffs,summary=dict(roots=6,cases=6*count,invocations=18*count,failures=sum(q['failures']for q in obs.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
