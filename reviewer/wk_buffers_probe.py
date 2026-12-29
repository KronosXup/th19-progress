"""Exercise the four additions to the existing pair-update TU on separate real CPU states."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ,UC_MEM_WRITE
STEP,SUM,I32,I64,QUAD,GRID=0x4018c0,0x430620,0x43f2b0,0x43f3c0,0x4c92d0,0x505940
MGR=0x9000000
TALLY=MGR+0x64c0f64
END=MGR+0x80c0f68
AREA=(END&~4095)-4096
BLOCK=TALLY&~4095
SRC=DATA+0x1000
SELF=DATA+0x100
LIMIT=0x13000

def setup(c):
    for p,n in [(AREA,8192),(BLOCK,4096)]:c.v.mem_map(p,n,UC_PROT_READ|UC_PROT_WRITE)
    c.valid=[];c.region=None;c.writes=[];c.count=0;c.reads=set();c.bad=[]
    def access(v,kind,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if kind==UC_MEM_WRITE:
            if not any(a<=p and p+n<=b for a,b in c.valid):c.bad.append((p,n))
            if c.target==STEP:c.writes.append((p,n,value&MASK))
        elif c.target==SUM:
            if c.region[0]<=p and p+n<=c.region[1]:
                c.count+=n;c.reads.update(range(p,p+n))
            else:c.bad.append((p,n))
        elif c.region and c.region[0]<=p and p+n<=c.region[1]:c.reads.update(range(p,p+n))
        elif c.target in (I32,I64):c.bad.append((p,n))
    c.v.hook_add(UC_HOOK_MEM_WRITE|UC_HOOK_MEM_READ,access)
def reset(c,h,valid=(),source=None):
    c.target=h;c.valid=valid;c.region=source;c.count=0;c.writes.clear();c.reads.clear();c.bad.clear()

def vectors(r,j,a):
    data=bytearray(r.randbytes(LIMIT))
    if a==QUAD:
        amount=(167,168,169,170,172,175,208,424,704,1200)[j%10]
        can=amount>168;src=SRC+4*(j%4)
        initial=bytearray(r.randbytes(8192));prior=bytearray(r.randbytes(4096))
        ptr=END-amount;k=j%4;now=(MASK,0,1,r.getrandbits(32))[k]
        put(initial,END-AREA,ptr);put(prior,TALLY-BLOCK,now)
        done=initial.copy();stats=prior.copy()
        if can:
            for index,which in enumerate([0,1,2,1,2,3]):
                p=ptr-AREA+28*index;d=src-DATA+28*which
                done[p:p+28]=data[d:d+28]
            put(done,END-AREA,ptr+168);put(stats,TALLY-BLOCK,now+1)
        if not can and j%2:src=0x26000000
        allowed=[(TALLY,TALLY+4),(END,END+4),(ptr,ptr+168)]if can else []
        return dict(ecx=MGR,args=(src,)),[(DATA,data),(AREA,initial),(BLOCK,prior)],bytes(data+done+stats)+word(not can),allowed,(src,src+112)if can else None,['accepted'if can else'rejected','n'+str(amount)]
    nr=(-5,-1,0,1,2,3,4,7,8)[j%9];nc=(-4,0,1,2,5,7,13)[j//9%7];live=nr>1 and nc>0
    source=SRC+4*(j%3) if live or not j%2 else 0x26000000
    index=DATA+0x2800
    for delta,value in ((0,nr),(4,nc),(16,index),(20,source)):put(data,SELF-DATA+delta,value)
    dst=[]
    for i in range(nr-1):
        p=DATA+0x3000+i*0x600;target=DATA+0x9000+0x1000*i+4*(j%3)
        put(data,index-DATA+4*i,p);put(data,p+0x570-DATA,target);dst.append(target)
    out=data.copy();allowed=[]
    if live:
        for i,adr in enumerate(dst):
            for col in range(nc):
                for row in (0,1):
                    source_off=source-DATA+28*((i+row)*nc+col)
                    base=adr-DATA+(col*2+row)*28
                    out[base:base+28]=data[source_off:source_off+28]
            allowed.append((adr,adr+56*nc))
    return dict(ecx=SELF),[(DATA,data)],bytes(out),allowed,(source,source+28*nr*nc)if live else None,['live' if live else 'skipped']
def boundary(bits):
    low=-(1<<(bits-1));high=~low
    seq={0,1,-1,low,high,low+1,high-1}
    for i in range(bits):
        for sign in (-1,1):
            for k in (-2,-1,0,1,2):
                x=sign*((1<<i)+k)
                if low<=x<=high:seq.add(x)
    for x in (255,-255,65535,-65535):seq.update(range(x-4,x+5))
    return [(v,t)for v in sorted(seq)for t in (0,1,2,255)]
def width(x,tag):
    if tag and abs(x)<=65535:return 1+(x!=0)+(abs(x)>255)
    code=x*2 if x>=0 else ~x*2+1
    return tag+max(1,(code.bit_length()+6)//7)
def direct(seed,n):
    plan,cpus=start();obs={};problems={}
    for c in cpus.values():setup(c)
    for a in (STEP,SUM,I32,I64,QUAD,GRID):
        h=hex(a)
        if h not in plan['procedures']:continue
        r=keyed(seed,'addresses/'+h)
        ref=hashlib.sha256();stats=Counter();hashes={m:hashlib.sha256()for m in cpus};failed=0
        def compare(m,got,expect,j,good):
            nonlocal failed
            hashes[m].update(got)
            if got!=expect or not good:
                failed+=1
                issue=problems.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,at=mismatch(got,expect),memory_contract=good)))
                issue['n']+=1
        times=(n*8 if a in (I32,I64)else n)
        if a in (I32,I64):bits=32 if a==I32 else 64;edge=boundary(bits)
        for j in range(times):
            if a==STEP:
                fixed=[0,1,2,48270,48271,48272,0x7ffffffe,0x7fffffff,0x80000000,0xfffffffd,0xfffffffe,MASK]
                s=fixed[j] if j<len(fixed)else r.getrandbits(32)
                b=bytearray(r.randbytes(256));put(b,48,s);obj=DATA+48
                for c in cpus.values():c.write(DATA,b)
                for k in range(4):
                    s=(s*48271)%2147483647;put(b,48,s)
                    want=bytes(b)+word(s);ref.update(want)
                    for m,c in cpus.items():
                        reset(c,a,[(obj,obj+4)]);v=c.call(a,ecx=obj,clobber=j*4+k)
                        compare(m,c.read(DATA,len(b))+word(v),want,j*4+k,not c.bad and c.writes==[(obj,4,s)])
                stats['draws']+=4
            elif a in (I32,I64):
                val,flag=edge[j]if j<len(edge)else(r.randrange(-(1<<(bits-1)),1<<(bits-1)),r.choice((0,0,1,1,2,255)))
                tag=flag|(r.getrandbits(24)<<8)
                args=(val&MASK,tag)if bits==32 else (val&MASK,val>>32,tag)
                want=word(width(val,flag));ref.update(want)
                stats[str(flag)]+=1;stats['edge']+=int(j<len(edge))
                for m,c in cpus.items():
                    reset(c,a);out=c.call(a,ecx=MASK,args=args,clobber=j)
                    compare(m,word(out),want,j,not c.bad)
            elif a==SUM:
                lengths=[*range(-8,53),0x317,0x318,0x319,0x2537,0x2538,0x2539,0x25000]
                nbytes=lengths[j]if j<len(lengths)else r.choice((0x318,0x2538,r.randrange(4096)))
                count=max(0,nbytes-8);p=SRC+j%32
                payload=r.randbytes(count) if j%4 in (2,3)else bytes([(j%2)*255])*count
                b=r.randbytes(24)+payload+r.randbytes(16)
                want=b+word(sum(payload));ref.update(want);stats['read']+=count
                stats['small']+=nbytes==0x318;stats['large']+=nbytes==0x2538
                for m,c in cpus.items():
                    c.write(p-16,b);reset(c,a,(),(p+8,p+8+count));out=c.call(a,ecx=p,args=(nbytes,),limit=max(20000,count*20),clobber=j)
                    compare(m,c.read(p-16,len(b))+word(out),want,j,not c.bad and c.count==count==len(c.reads))
            else:
                request,buffers,want,valid,source,paths=vectors(r,j,a)
                ref.update(want);stats.update(paths)
                for m,c in cpus.items():
                    reset(c,a,valid,source)
                    for p,b in buffers:c.v.mem_write(p,bytes(b))
                    v=c.call(a,**request,clobber=j)
                    got=b''.join(c.read(p,len(b))for p,b in buffers)+(word(v)if a==QUAD else b'')
                    compare(m,got,want,j,not c.bad and c.reads==(set(range(*source))if source else set()))
        blocks={m:c.seen(a,load('retail' if m=='R'else m)['observed'][hex(c.addr[a])]['n'])for m,c in cpus.items()}
        obs[h]=dict(cases=times*(4 if a==STEP else 1),failures=failed,paths=stats,models=[],expected=ref.hexdigest(),
                    hashes={m:q.hexdigest()for m,q in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=sum(v['cases']for v in obs.values()),invocations=sum(c.calls for c in cpus.values()),
                failures=sum(v['failures']for v in obs.values())),observations=obs,differences=problems)

def integer_clients(c,seed,j,kind):
    # Route the existing unmodified caller frame to this image only at the
    # observed direct call. No callee inputs or results cross CPU instances.
    import wk_stream_chain as boundary_test
    rng=keyed(seed,'types/'+str(j)+'/'+hex(kind))
    bits=32 if kind==I32 else 64
    val=rng.randrange(-(1<<(bits-1)),1<<(bits-1))
    if j%3==0:val=(0,-1,1,-255,255,65535,65536,-65536)[j//3%8]
    raw=val&((1<<bits)-1)
    flag=j%256
    blob=bytearray(rng.randbytes(boundary_test.N));where=144
    blob[where+36]=ord('i' if kind==I32 else 'l')
    offset=where+16 if j&1 else 680
    put(blob,where+24,0 if j&1 else boundary_test.BASE+offset)
    put(blob,where+40,0)
    blob[offset:offset+bits//8]=raw.to_bytes(bits//8,'little')
    saved=boundary_test.SAVED_VALUES;sp=boundary_test.SP0
    v=boundary_test.prepare(c,blob,saved)
    v.mem_write(sp,word(STOP)+word(boundary_test.BASE+where)+word(flag)+word(0x44119977))
    args=(raw,flag)if bits==32 else(raw&MASK,raw>>32,flag)
    site=0x43fb01 if bits==32 else 0x43fb1c
    boundary_test.reach(c,0x43fa10,kind)
    top=v.reg_read(SP)
    check(top==sp-16-4*(1+len(args)) and c.visits[-1]==(site,5) and
          c.read(top,4+4*len(args))==word(site+5)+b''.join(map(word,args))and
          v.reg_read(CX)==boundary_test.BASE+boundary_test.CTX,'dispatch ABI')
    check(all(any(p==a for p,_ in c.visits)for a in (0x439e70,0x439e10,0x439e50)),'type accessors missing')
    actual_saved=tuple(v.reg_read(k)for k in SAVED)
    boundary_test.reach(c,c.addr[kind],site+5)
    check(tuple(v.reg_read(k)for k in SAVED)==actual_saved and v.reg_read(SP)==sp-16 and
          all(c.addr[kind]<=p and p+w<=c.addr[kind]+c.lens[kind]for p,w in c.visits),'integer return ABI')
    boundary_test.reach(c,site+5,STOP)
    check(v.reg_read(SP)==sp+12 and tuple(v.reg_read(k)for k in SAVED)==saved and
          c.read(sp+12,4)==word(0x44119977)and not c.stores and c.read(boundary_test.BASE,len(blob))==blob,'frame return')
    return word(width(val,flag)),word(v.reg_read(AX))
def history(seed,count):
    import wk_stream_chain as frame
    plan,cpus=start();r=keyed(seed,'historical-step')
    totals=Counter();truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():setup(c);reset(c,STEP)
    for j in range(count):
        init=r.randrange(1,2147483647)
        b=r.randbytes(256)
        pre=paint(b,0,init)
        def advance(c,k):
            results=[]
            for i in range(k):
                reset(c,STEP,[(DATA,DATA+4)])
                val=c.call(STEP,ecx=DATA,clobber=j*10+i)
                check(not c.bad and c.writes==[(DATA,4,val)],'single state write')
                results.append(word(val)+c.read(DATA,256))
            return results
        expected=[]
        for _ in range(6):
            init=(48271*init)%2147483647
            expected.append(word(init)+paint(b,0,init))
        truth.update(b''.join(expected))
        for m,c in cpus.items():
            c.write(DATA,pre);direct_run=advance(c,6);check(direct_run==expected,'seed check')
            c.write(DATA,pre);prefix=advance(c,2);saved=c.read(DATA,256)
            advance(c,3);check(advance(c,4)!=direct_run[2:],'stale PRNG');totals['omitted_seed']+=1
            c.write(DATA,saved);correct=prefix+advance(c,4)
            check(correct==direct_run,'PRNG correction');totals['corrected']+=1;hashes[m].update(b''.join(correct))
    plan,cpus2=start()
    for m,c in cpus2.items():
        frame.load_callers(c,cpus2['R'].img)
        c.lens={a:load('retail'if m=='R'else m)['observed'][hex(c.addr[a])]['n']for a in (I32,I64)}
    for a in (I32,I64):
        for j in range(count):
            for m,c in cpus2.items():
                expected,actual=integer_clients(c,seed,j,a)
                check(expected==actual,'wrong integer width from true client')
                if m=='R':truth.update(expected)
                hashes[m].update(actual);totals[hex(a)]+=1
    return dict(summary=dict(roots=3,cases=count*3,windows=count,invocations=sum(c.calls for c in cpus.values())+count*6,failures=0),
                differences={},history=totals,expected=truth.hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[-1]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
