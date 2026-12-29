"""Execute actual delay queues with live numeric scripts, object creation, callbacks and locks.
Read-only observation of game code. No simulation of game objects, callbacks, state advances or random values.
Only the reference's heap call and OS thread/synchronization services are supplied at the documented boundary."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
from unicorn import UC_HOOK_MEM_READ
from collections import defaultdict
QUEUE_BASE=DATA+0x9000
QUEUE_LENGTH=0x903c
LIVE=0x24
PENDING=0x1038
SCRATCH=DATA+0x44000
SPACE=0x2000
TAKE_HEAP=0x47a4d0
CLEAR=0x465370
ALLOC_LOCK=0x62ad48
TABLE_ID=0x5ca6d0
DISPATCH=0x506940
SCHEDULE=0x505da0
GRAZE=0x549fb0
INIT=(0x4d9880,0x4daaf0,0x4da930,0x4dc010,0x4dc510,0x4dafd0)
ALLOC=(0x193c,0x31c,0x31c,0x108,0xa24,0x418)
CHANNELS=((2,2,2,2,1,1),(3,3,3,3,0,0),(3,3,3,3,0,0),(5,7,4,4,0,0),(6,8,5,5,0,0),(7,9,6,6,0,0))
CALLER=DATA+0x19000
CTX=DATA+0x31000
CNT=DATA+0x31400
DROP=DATA+0x33000
DROP_FIELD=DROP+0xff8ac
NOTIFY=0x625440
SITE=DATA+0x7000
def protect(c,p,n):
    check(p>c.img.code_end,'code protection')
    c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
def configure(c):
    setup(c)
    c.claims=0;c.payload=[];c.ready=[];c.watched=0
    c.mutex[c.addr[ALLOC_LOCK]]=2
    protect(c,c.addr[ALLOC_LOCK],48);protect(c,c.addr[NOTIFY],0x22f4)
    c.arena=None if c.mode=='R'else c.img.symbols['_arena']
    if c.arena:protect(c,c.arena,12)
    c.v.mem_map(DROP_FIELD&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(c.addr[ALLOC_LOCK],LOCK_INIT)
    c.regions.extend([(QUEUE_BASE,QUEUE_LENGTH),(SCRATCH-16,SPACE+32),(c.addr[ALLOC_LOCK],48),
                      (CTX,0x500),(DROP_FIELD,0x60),(c.addr[NOTIFY],0x22f4),(CALLER+0x14c44,4)])
    c.compare=list(c.regions)
    if c.arena:c.regions.append((c.arena,12))
    for index,a in enumerate(INIT):
        key=c.addr[TABLE_ID]+32*(index+1)
        record=c.read(key,32)
        check(record[:4]==bytes(4)and get(record,4)==c.addr[a] and record[8:]==struct.pack('<6I',*CHANNELS[index]),'unverified callback table '+str(index))
    def call(v,p,n,k):
        sp=v.reg_read(SP)
        if k==TAKE_HEAP:
            amount=get(c.read(sp+4,4));check(not c.claims and amount in ALLOC,'unexpected allocation')
            c.claims=amount;c.callsites.append(('allocate',amount))
            if c.mode=='R':
                ret=get(c.read(sp,4));check(c.img.code(ret),'unknown destination')
                v.reg_write(AX,SCRATCH);v.reg_write(SP,sp+4);v.reg_write(IP,ret)
        elif k==CLEAR:
            dest,value,amt=struct.unpack('<3I',c.read(sp+4,12))
            check(SCRATCH<=dest and dest+amt<=SCRATCH+SPACE and value==0,'buffer outside allocation')
            c.callsites.append(('clear',dest,amt))
        elif k==DISPATCH:
            check(v.reg_read(CX)==QUEUE_BASE,'unrelated queue')
            kind,data,existing=struct.unpack('<3I',c.read(sp+8,12))
            check(1<=kind<=6 and data==c.watched+16,'not the copied request')
            c.callsites.append(('service',kind,data,existing))
        elif k in INIT:
            o,data,side=struct.unpack('<3I',c.read(sp+4,12))
            check(data==c.watched+16,'unexpected initialization input')
            c.ready.append((k,o,data,side));c.callsites.append(('initialize',k,o,data,side))
    def receipt(v,access,p,n,val,arg):
        if c.watched and p<c.watched+32 and p+n>c.watched:
            c.payload.append((p-c.watched,n))
    for a in (*INIT,TAKE_HEAP,CLEAR,DISPATCH):
        p=c.addr[a];c.v.hook_add(UC_HOOK_CODE,call,a,begin=p,end=p)
    c.v.hook_add(UC_HOOK_MEM_READ,receipt,begin=QUEUE_BASE+PENDING,end=QUEUE_BASE+QUEUE_LENGTH-1)
    return c
def generate(seed,j,mode='direct'):
    state,glb,params,ret,info=seed_state(seed,j,CREATE)
    r=keyed(seed,'feedback/'+mode+'/'+str(j));info=info.copy()
    k=1+j%6 if mode=='direct'else 4
    x=list(state);bank=bytearray(x[3]);index=info['chosen']
    base=ORIGINALS-ORIGIN
    bank[base:base+WIDTH]=bank[base+index*WIDTH:base+(index+1)*WIDTH]
    put(bank,base+0x28,0);put(bank,SCRIPTS-ORIGIN,CODE);x[3]=bytes(bank)
    data=bytearray(r.randbytes(QUEUE_LENGTH))
    side=(j//6)%2 if mode=='direct'else j%2
    put(data,0x9038,side)
    for n in range(3):put(data,16+4*n,ORIGIN)
    for n in range(1024):
        put(data,LIVE+4*n,[0,0x87650005,0x87660005][(j+n)%3]if n%17==0 else 0)
        put(data,PENDING+32*n,-1)
    chosen=(j*649+3)%1024 if mode=='direct'else j%19
    at=PENDING+chosen*32
    existing=ptr(5)if mode=='direct'and (j//12)%2 else 0
    when=[-2,0,1,2,0,-1,0,0][(j//24)%8] if mode=='direct'else None
    color=r.getrandbits(32)
    if mode=='direct':
        put(data,at,k);put(data,at+4,0xdeadc0de);put(data,at+8,existing);put(data,at+12,when)
        data[at+16:at+28]=bank[INPUT-ORIGIN:INPUT-ORIGIN+12]
        put(data,at+28,color)
    else:
        for i in range(chosen):
            put(data,PENDING+32*i,1);put(data,PENDING+32*i+12,100)
    x.append(bytes(data));x.append(r.randbytes(SPACE+32));x.append(LOCK_INIT)
    aux=bytearray(r.randbytes(0x500))
    put(aux,12,DROP);put(aux,40,QUEUE_BASE);put(aux,44,CNT);put(aux,0x480,r.choice([-1,0,12,99999998,99999999]))
    pool=bytearray(0x60)
    put(pool,0x3c,0);put(pool,0x40,0)
    notice=bytearray(0x22f4)
    for i in range(12):put(notice,28+520*i,-1)
    x.extend([bytes(aux),bytes(pool),bytes(notice),word(CTX)])
    info.update(index=chosen,kind=k,side=side,delay=when,existing=existing,at=at,color=color)
    return tuple(x),glb,info
def load_case(c,x,globals_,info):
    c.watched=QUEUE_BASE+info['at'];c.claims=0
    if c.arena:x=x+(word(SCRATCH)+word(SPACE)+word(0),)
    start_frame(c,x,globals_)
def step(c,info,stage=0,graze=False):
    c.payload.clear();c.callsites.clear();c.ready.clear();c.draws.clear()
    if graze:
        c.call(GRAZE,CALLER,args=(INPUT,info['color']),clobber=stage,limit=90000)
        result=None
    else:result=c.call(SCHEDULE,QUEUE_BASE,clobber=stage,limit=850000)
    check(not c.bad and not c.held and get(c.read(0,4))==MASK,'unexpected write, lock or handler '+repr(c.bad[:3]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'unreleased mutex')
    if c.arena:check(c.read(c.arena,12)==word(SCRATCH)+word(SPACE)+word(c.claims),'bad allocator state')
    st=tuple(c.read(p,n)for p,n in c.compare)
    check(not any(off<8 and off+n>4 for off,n in c.payload),'read original source pointer after request')
    return st,tuple(c.callsites),result,tuple(c.ready),tuple(c.payload)
def digest_full(x):return hashlib.sha256(b''.join(x[0])+repr(x[1:]).encode()).digest()
def check_step(x,info,out,when):
    q=out[0][9];at=info['at'];k=info['kind'];appeared=when<=0
    check(out[2]==1 and out[0][6]==x[6],'bad status or speed')
    check(sum(t[0]=='lookup' for t in out[1])==1024,'handle coverage')
    check(len(out[3])==int(appeared),'unexpected callback count')
    check(get(out[0][0],0x710)==info['side'],'wrong pool')
    if appeared:
        check(get(q,at)==MASK,'request still live')
        check(len(out[3])==1,'multiple effects')
        fn,obj,data,side=out[3][0]
        check(fn==INIT[k-1]and obj==(info['existing']or ptr(4))and side==info['side'],'bad callback')
        off=obj-POOL
        check(out[0][0][off+0x5f8:off+0x610]==struct.pack('<6I',*CHANNELS[k-1]),'wrong channel table')
        check(get(out[0][0],off+0x570)==SCRATCH and get(out[0][0],off+0x574)==ALLOC[k-1],'wrong storage')
        check(get(out[0][1],4)==(get(x[1],4)if info['existing']else get(x[0],mark(4)+0x638)),'pool lifecycle')
        if k==4:
            check(out[0][0][off+0x614:off+0x620]==q[at+16:at+28],'position mismatch')
            check(get(out[0][10],16+0xa0)==get(q,at+28),'color mismatch')
    else:
        check(get(q,at)==k and get(q,at+12)==when-1,'unexpected decremented status')
        check(out[0][10]==x[10],'allocated early')
    check(out[0][10][:16]==x[10][:16] and out[0][10][-16:]==x[10][-16:],'heap canary')
    for stream,index in ((3,4),(4,5)):
        seq=out[1].count(('next',stream));wordbuf=bytearray(x[index])
        for _ in range(seq):
            val=get(wordbuf,4)*48271%2147483647;put(wordbuf,4,val);put(wordbuf,20,val)
        check(out[0][index]==wordbuf,'extra RNG consumption')
def check_direct(seed,count):
    plan,cpus=start()
    for c in cpus.values():configure(c)
    a=SCHEDULE;h=hex(a);row=plan['procedures'][h]
    paths=Counter();calls=Counter();digests={m:hashlib.sha256()for m in cpus}
    issues={};failures=0;blocks={};hooks={}
    for m,c in cpus.items():
        p=c.addr[a];n=row['length']if m=='R'else c.img.procs[p][0][1]
        hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+n-1)
    for j in range(count):
        x,g,q=generate(seed,j)
        observations={}
        for m,c in cpus.items():
            load_case(c,x,g,q)
            try:z=step(c,q,j)
            except Exception as e:raise ValueError(f'{m} case {j}: '+str(e)+repr(c.callsites[-9:]))from e
            observations[m]=z;digests[m].update(digest_full(z))
            if m=='R':
                check_step(x,q,z,q['delay'])
                paths['existing'if q['existing'] else 'slot']+=bool(z[3])
                paths['delayed']+=not z[3];paths[str(q['kind'])]+=bool(z[3]);calls.update(t[0]for t in z[1])
            elif z!=observations['R']:
                failures+=1;ref=observations['R']
                issues.setdefault(h,{}).setdefault(m,dict(case=j,details=q,first=reason(ref,z),same_payload=z[4]==ref[4],callback=z[3]))
    for m,c in cpus.items():
        c.v.hook_del(hooks[m]);blocks[m]=c.seen(a,row['length']if m=='R'else c.img.procs[c.addr[a]][0][1])
    hashes={m:t.hexdigest()for m,t in digests.items()}
    return dict(summary=dict(roots=1,cases=count,invocations=count*3,failures=failures,paths=paths,calls=calls),
        observations={h:dict(cases=count,failures=failures,hashes=hashes,expected=hashes['R'],models=row['details']['models'],
            image_blocks=blocks,same_observed_blocks=all(blocks[m]==blocks['R']for m in 'AB'))},original_os=cpus['R'].os,differences=issues)
if __name__=='__main__':print(json.dumps(check_direct(sys.argv[1],int(sys.argv[2]))))
