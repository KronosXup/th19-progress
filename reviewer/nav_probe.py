"""Independent constructor and two-pass selection review. Touch the real 30,000-row arrays.
No newly constructed state or collision selector output is copied between the CPUs."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
DISPOSE,BANK,INIT,WEIGHTED,STANDARD=0x40e5a0,0x40e640,0x40e700,0x4f8930,0x4f9810
ALL=(DISPOSE,BANK,INIT,WEIGHTED,STANDARD)
RELEASE=0x46338c
TABLE=0x5a8458
OBJECT=0xc100000
HOST=OBJECT+0x80
LARGE=0x380000
BYTES=0x36eecc
ROWS=60*30000
SECOND=HOST+4+ROWS
POSITION=HOST+0x36ee88
ENEMIES=DATA+0x1800
STRIDE=0x6a00
CAP=10
SCRIPT=0x4fa3e0
def f(n):return single(fbits(n))
def address(k):return ENEMIES+STRIDE*k
def init(c,plan):
    v=c.v
    v.mem_map(OBJECT,LARGE,UC_PROT_READ|UC_PROT_WRITE);v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    c.trace=[];c.outside=[]
    c.valid_writes=None
    ref=load('retail');check(ref['artifact']==plan['reference']and sha(Path('/accept/retail.json').read_bytes())==plan['body_record'],'incorrect retail reference')
    names=plan['anchors'][hex(TABLE)]['pointers'];check(len(names)==4,'wrong virtual table')
    for j,h in enumerate(names):
        p=c.addr[TABLE]+4*j;dst=c.addr[int(h,16)]
        check(p in c.img.reloc and get(c.read(p,4))==dst and c.img.code(dst)and (dst in c.img.starts if c.mode!='R'else h in ref['observed']and ref['observed'][h]['n']>0 and dst==int(h,16)),'incorrect callback table '+h)
    # Collect calls at the sole release boundary. The other callbacks must never be needed by this direct driver.
    def service(v,p,n,id):
        check(id==RELEASE,'unrecovered virtual path')
        sp=v.reg_read(SP);ptr,size=struct.unpack('<II',c.read(sp+4,8))
        check(ptr==HOST and size==BYTES,'incorrect storage release')
        c.trace.append(('release',ptr,size))
        v.reg_write(AX,0xa0123344);v.reg_write(DX,0x1234);v.reg_write(CX,0x455677);v.reg_write(SP,sp+4);v.reg_write(IP,get(c.read(sp,4)))
    for t in (RELEASE,SCRIPT):
        p=c.addr[t];v.hook_add(UC_HOOK_CODE,service,t,begin=p,end=p)
    def fill(v,p,n,xtra):c.trace.append(('fill',v.reg_read(CX)))
    p=c.addr[BANK];v.hook_add(UC_HOOK_CODE,fill,begin=p,end=p)
    def watch(v,k,p,n,value,xtra):
        if c.valid_writes is None or n!=4 or p not in c.valid_writes:c.outside.append((hex(p),n))
        else:c.trace.append(('pause',p,value&MASK))
    v.hook_add(UC_HOOK_MEM_WRITE,watch,begin=DATA,end=DATA+LIMIT-1)
    def watch_seh(v,k,p,n,value,xtra):
        if p or n!=4:c.outside.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,watch_seh,begin=0,end=4095)
    c.v.hook_del(c.hook)
def track(c,row,a):
    p=c.addr[a];length=row['length']if c.mode=='R'else c.img.procs[p][0][1]
    hook=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length-1)
    return hook,length
def endtrack(c,a,hook,n):
    c.v.hook_del(hook)
    return c.seen(a,n)
def construct(r,a,j):
    flag=r.getrandbits(32)&~1|j%2
    if a==DISPOSE:
        size=0xc0;ret=HOST;trace=[('release',HOST,BYTES)]if flag&1 else[];params=dict(ecx=HOST,args=(flag,))
        label='released'if flag&1 else'retained'
    elif a==BANK:
        size=ROWS+0x120;ret=HOST+4;trace=[('fill',HOST+4)];params=dict(ecx=HOST+4)
        label='single_array'
    else:
        size=BYTES+0x120;ret=HOST;trace=[('fill',HOST+4),('fill',SECOND)];params=dict(ecx=HOST);label='paired_arrays'
    d=bytearray(r.randbytes(size));out=d.copy()
    if a==BANK:out[0x84:0x84+ROWS]=bytes(ROWS)
    if a==INIT:out[0x84:0x80+BYTES]=bytes(BYTES-4)
    if a!=BANK:put(out,0x80,TABLE)
    return bytes(d),bytes(out),params,ret,trace,label
def call_init(c,a,params,d,j):
    c.v.mem_write(OBJECT,d);c.trace.clear();c.valid_writes=None
    val=c.call(a,**params,limit=2200000,clobber=j)
    out=bytearray(c.read(OBJECT,len(d)))
    if a!=BANK:
        check(get(out,0x80)==c.addr[TABLE],'wrong vtable pointer')
        # Canonicalize only the verified dispatch pointer. The 4 targets themselves were checked in init.
        put(out,0x80,TABLE)
    check(c.read(0,4)==word(MASK)and not c.outside,'exception frame/stray writes')
    return bytes(out),val,c.trace.copy()
def frame(r,a,j):
    # The two 60-byte records can refer to the same Enemy. Its delay belongs to the Enemy.
    n=j%(CAP+1);mode=j//(CAP+1)%10
    x=f(r.choice([-120.,0.,96.,r.uniform(-150,150)]));y=f(r.choice([0.,128.,180.,r.uniform(-50,460)]))
    if mode in [0,2,3,4,5,6,9]:x=0.;y=192.
    if mode==9:x=124.
    stack=bytearray(r.randbytes(0x80));put(stack,0x28,fbits(x));put(stack,0x2c,fbits(y));put(stack,0x34,n)
    records=bytearray(r.randbytes(CAP*60+64));blocks=[bytearray(r.randbytes(64))for _ in range(CAP)]
    stats=Counter();hits=[]
    for i in range(n):
        u=f(r.uniform(-160,160));v=f(r.uniform(-110,460));flags=r.getrandbits(32);lag=r.choice([-1,0,0,0,1,2,5])
        if mode==0:u,v,flags,lag=30.,160.,0,0
        if mode==1:lag=1+i
        if mode==2:u,v,flags,lag=[(-100.,192.),(100.,192.),(99.875,224.),(-99.875,224.125),(0.,-64.),(0.,-63.875)][i%6]+(0,0)
        if mode==3:u,v,flags,lag=[(64.,172.),(63.875,172.),(0.,180.),(0.,160.)][i%4]+(0x100000,0)
        if mode==4:u,v,flags,lag=0.,192.-i,0x780000,0
        if mode==5:u,v,flags,lag=(36.,176.,0x100000,0)if i==0 else(24.,176.,0,0)
        if mode==6:u,v,flags,lag=0.,210.,0,1
        if mode==9:u,v,flags,lag=(124.,144.+(i%3-1)*.125,0,0)
        k=(i//2)*2 if mode==6 else i
        if mode==6 and k!=i:stats['alias']+=1
        at=32+i*60;put(records,at,fbits(u));put(records,at+4,fbits(v));put(records,at+52,address(k))
        put(blocks[k],16,flags);put(blocks[k],28,lag)
        hits.append((u,v,k))
    expect=[b.copy()for b in blocks];trace=[];selected=0
    for relaxed in [False,True]:
        best=f(999.**2)
        for i,(u,v,k)in enumerate(hits):
            field=expect[k];flags=get(field,16);lag=signed(get(field,28))
            dx,dy=f(x-u),f(y-v);score=f(f(dx*dx)+f(dy*dy))
            if not relaxed:
                if a==WEIGHTED and flags&0x700000 and not(flags&0x80000) and abs(dx)<64.:
                    score=f(score/3.);stats['weighted']+=1
                if lag>0:
                    put(field,28,lag-1);trace.append(('pause',address(k)+0x63ac,lag-1));stats['decrement']+=1;continue
            close=score<=48.**2 and y>=f(v+16.)
            inside=abs(u)<100. and dy<256. and y>=f(v-32.)
            if not(close or inside):stats['outside']+=1;continue
            if score==best:stats['tie']+=1
            if score>=best:continue
            if not relaxed and flags&0x700000 and flags&0x80000:stats['excluded']+=1;continue
            selected=SECOND+60*i;best=score
        if selected:stats['fallback'if relaxed else'primary']+=1;break
    if not selected:stats['no_selection']+=1
    return bytes(records),bytes(stack),[bytes(b)for b in blocks],b''.join(expect),selected,trace,stats
def call_select(c,a,j,records,stack,blocks):
    c.trace.clear();c.valid_writes={address(k)+0x63ac for k in range(CAP)}
    c.v.mem_write(SECOND-32,records);c.v.mem_write(POSITION-0x28,stack)
    for j0,block in enumerate(blocks):c.write(address(j0)+0x6390,block)
    result=c.call(a,ecx=HOST,clobber=j)
    after=b''.join(c.read(address(k)+0x6390,64)for k in range(CAP))
    check(not c.outside and c.read(SECOND-32,len(records))==records and c.read(POSITION-0x28,len(stack))==stack and c.read(0,4)==word(MASK),'stray selection write')
    return after,result,c.trace.copy()
def run(seed,n,large):
    plan,cpus=start()
    for c in cpus.values():init(c,plan)
    obs={};errors={}
    for a in ALL:
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h);stats=Counter();bad=0
        total=large if a in [BANK,INIT]else n
        for c in cpus.values():
            c.v.mem_protect(OBJECT,LARGE,UC_PROT_READ if a in (STANDARD,WEIGHTED)else UC_PROT_READ|UC_PROT_WRITE)
        hooks={m:track(c,row,a)for m,c in cpus.items()}
        digest=hashlib.sha256();scores={m:hashlib.sha256()for m in cpus}
        for j in range(total):
            if a in (STANDARD,WEIGHTED):
                rec,stack,blocks,expected,ret,order,counts=frame(r,a,j);stats.update(counts)
                def invoke(c):return call_select(c,a,j,rec,stack,blocks)
            else:
                d,expected,params,ret,order,label=construct(r,a,j);stats[label]+=1
                def invoke(c):return call_init(c,a,params,d,j)
            suffix=word(ret)+repr(order).encode();digest.update(expected);digest.update(suffix)
            for m,c in cpus.items():
                try:after,value,trace=invoke(c)
                except Exception as exc:raise RuntimeError(repr((hex(a),j,m,str(exc),c.trace[:4],c.outside[:3])))from exc
                scores[m].update(after);scores[m].update(word(value)+repr(trace).encode())
                if value!=ret or trace!=order or after!=expected:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,offset=mismatch(expected,after),returns=[ret,value],trace=trace[:9],expected=order[:9]))
        seen={m:endtrack(c,a,*hooks[m])for m,c in cpus.items()}
        if n>=512 and a in [STANDARD,WEIGHTED]:
            check(all(stats[x]for x in ('decrement','tie','alias','outside','primary','fallback','excluded','no_selection')),'missing selector paths')
        obs[h]=dict(cases=total,failures=bad,paths=stats,blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'],
            models=row['details'].get('models',[]),expected=digest.hexdigest(),hashes={m:v.hexdigest()for m,v in scores.items()})
    return dict(summary=dict(roots=len(obs),cases=sum(o['cases']for o in obs.values()),invocations=sum(c.calls for c in cpus.values()),
        failures=sum(q['failures']for q in obs.values()),array_rows_per_image=3*large*30000),differences=errors,observations=obs)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
