"""Actual tagged data, allocator headers and recursive integer arrays.
The external provider and the separate general deep-clone entry are explicit call boundaries."""
import sys
sys.path[:0]=['/judge','/libpy']
from wide_root_checks import *
STORE,DIMS,INIT,READ=0x43a480,0x43a5b0,0x43a670,0x449140
CLONE,TREE=0x439350,0x448b40
LEAVES=(0x439e60,0x439e50,0x439e70,0x439e10)
SUBS=(STORE,DIMS,CLONE,TREE,CLEAR,0x43b070,*LEAVES)
AREAS=tuple(MEM+n for n in (0xc00,0x1000,0x1400,0x1800,0x1c00))
VALUES=b'bokilfdDchsz*?'
WIDTH={ord(k):n for k,n in zip('bokilfd',[1,1,2,4,8,4,8])}
EXTRA=MEM+0x340
def sample(seed,h,j):
    r=keyed(seed,hex(h)+'-'+str(j))
    b=bytearray(r.randbytes(SIZE))
    write(b,P1,VT);write(b,P2,VT);write(b,VT,0,0,TAKE,GIVE)
    typ=VALUES[j%len(VALUES)]
    deg=(0,0,1,2,0,3,1,0)[j//len(VALUES)%8]
    counts=EXTRA if j%13 else 0
    payload=OLD if j%17 else 0
    copy=(j//len(VALUES)//2)%2
    write(b,EXTRA,0 if j%7==4 else 2,1,3,5)
    if h==DIMS:
        deg=j%5
        args=(counts,deg)
    elif h==INIT:
        if j>=224:
            deg=(0,0,0,1,2)[j//14%5];copy=1
        args=(payload,typ,j&255,deg,counts,copy)
    elif h==STORE:
        write(b,X+40,deg)
        b[X-MEM+36]=typ;args=(payload,)
    elif h==READ:
        typ=ord('i')if j%6 else ord('o')
        b[X-MEM+36]=typ
        deg=j//3%4
        count=(0,1,2)[j%3]
        rows=(count,1,2);write(b,EXTRA,*rows)
        write(b,X+24,OLD,count,EXTRA if deg>1 or j&4 else 0);write(b,X+40,deg)
        if deg>1:
            for i in range(count):
                child=RIGHT+0x80*i
                write(b,OLD+4*i,child)
                if deg==3:write(b,child,child+32)
        args=()
    return bytes(b),args

def establish(c,h,plan):
    setup(c);c.entry=h
    def visit(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        def args(count):return struct.unpack('<'+'I'*count,c.read(sp+4,4*count))
        if k==CLONE:
            q,dest,depth=args(3)
            check(cx==X and dest==X+24 and depth==0 and get(c.read(dest,4))==0,'clone precondition')
            c.trace.append(('clone',q,dest,depth))
            v.reg_write(SP,sp+16);v.reg_write(IP,get(c.read(sp,4)))
        elif k==TREE:
            dest,q,lengths,kind,rank,level=args(6)
            check(STACK-65536<=cx<STACK,'local converter')
            c.trace.append(('tree',dest,q,lengths,kind&255,rank,level))
        elif k==CLEAR:c.trace.append(('zero',*args(3)))
        elif k==0x43b070:c.trace.append(('request',*args(1)))
        else:
            check(cx==X,'unexpected storage receiver')
            c.trace.append((k,*args(1 if k==STORE else 2 if k==DIMS else 0)))
    for role in SUBS:
        a=c.addr[role];c.v.hook_add(UC_HOOK_CODE,visit,role,begin=a,end=a)
    c.width={STORE:209,DIMS:131,INIT:165,READ:88}[h]
    if c.mode!='R' and h==DIMS:c.width=c.img.procs[c.addr[DIMS]][0][1]
    def changed(v,k,p,n,value,_):
        if MEM<=p and p+n<=MEM+SIZE:c.stores.append((p,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,changed)
def run_call(c,h,fixture,j,cursor=0):
    data,args=fixture
    c.entry=h;c.log=[];c.outer=[];c.trace=[];c.stores=[];c.available=iter(AREAS[cursor:])
    border=word(0xbad644cc)*4
    c.write(MEM-16,border+data+border)
    ret=c.call(h,X,edx=j,args=args,clobber=j,limit=100000)
    check(not c.outer and c.read(MEM-16,16)==c.read(MEM+SIZE,16)==border,'storage overflow '+str(c.outer[:2]))
    if c.mode=='R':check(get(c.read(0,4))==MASK,'exception restore')
    return c.read(MEM,SIZE),ret if h==READ else None,tuple(c.trace),tuple(c.log),tuple(c.stores)
def blocks(c,h):
    start=c.addr[h];n=c.width
    own=sorted((q-start,v)for q,v in c.blocks if start<=q<start+n)
    check(all(q+v<=n for q,v in own),'trailing code')
    check(all(c.img.code(q)or q==TAKE for q,v in c.blocks),'unexpected code page')
    return dict(blocks=own,covered=len({i for v,l in own for i in range(v,v+l)}),body=n)
def pack(r):return r[0]+repr(r[1:]).encode()
def diverge(r,s):
    where=[]
    for k,(a,b)in enumerate(zip(r,s)):
        if a==b:continue
        if k==0:
            i=mismatch(a,b);where.append([k,i,a[i:i+8].hex(),b[i:i+8].hex()])
        elif k==1:where.append([k,a,b])
        else:
            i=next((j for j,(m,n)in enumerate(zip(a,b))if m!=n),min(len(a),len(b)))
            where.append([k,i,a[i:i+2],b[i:i+2]])
    return where
def verify(h,s,r,stats):
    b,args=s;data,result,trace,logs,stores=r
    stats.update(q[0]if isinstance(q[0],str)else hex(q[0])for q in trace)
    taken=[t for t in logs if t[0]=='take']
    check(len(logs)==len(taken)*3,'allocation route')
    for j,(_,p,n,addr)in enumerate(taken):
        check(addr==AREAS[j]and p==P1 and at(data,addr)==n-8 and at(data,addr+4)==p and
              at(data,addr+8)*4+12==n,'invalid allocation headers')
    stats['allocations']+=len(taken)
    if h==READ:
        check([t[0]for t in trace[:4]]==list(LEAVES),'accessor order')
        rank=at(b,X+40);tag=b[X-MEM+36];count=at(b,X+28)
        active=tag==105 and rank>0
        if not active:check(not result and not taken,'inactive tree')
        else:
            stats['rank'+str(rank)]+=1
            check(bool(result)==(rank>1 or count!=0),'empty leaf')
            def traverse(src,dst,level):
                width=at(b,EXTRA+4*level)
                if level+1==rank:
                    if not width:check(dst==0,'zero leaf')
                    else:check(region(data,dst,width*4)==region(b,src,width*4),'wrong data')
                else:
                    for i in range(width):traverse(at(b,src+i*4),at(data,dst+i*4),level+1)
            traverse(OLD,result,0)
    elif h==DIMS:
        src,rank=args
        check(at(data,X+40)==(rank if src else 0),'dimension count')
        if src and rank>1:
            check(at(data,X+32)==AREAS[0]+12 and region(data,AREAS[0]+12,4*rank)==region(b,src,4*rank),'dimension copy')
        else:check(at(data,X+28)==(at(b,src)if src else 0),'inline size')
    elif h==INIT:
        ptr,tag,sub,rank,sizes,copy=args
        if tag!=42 and (not sizes or not ptr and at(b,sizes)):
            tag=42;sub=rank=ptr=sizes=copy=0;stats['reset']+=1
        check(data[X-MEM+36:X-MEM+38]==bytes([tag,sub])and at(data,X+40)==(rank if sizes else 0),'tag or rank')
        check(trace[0]==(DIMS,sizes,rank),'extent call')
        if not copy or (ptr and tag in WIDTH and not at(data,X+40)):
            check(trace[-1]==(STORE,ptr),'missing store')
        elif ptr and (tag in WIDTH or tag in b'Dchsz'):check(trace[-1][0]=='clone','no copy dispatch')
    elif h==STORE:
        ptr=args[0];tag=b[X-MEM+36]
        if not ptr or at(b,X+40)or tag in b'Dchsz':check(at(data,X+24)==ptr,'reference slot')
        elif tag in WIDTH:
            check(region(data,X+16,WIDTH[tag])==region(b,ptr,WIDTH[tag]),'numeric payload')
            stats['numeric']+=1
        else:check(b==data,'default write')
def measure(seed,n,roots):
    obs={};diff={};calls=0
    for h in roots:
        plan,cs=start()
        for c in cs.values():establish(c,h,plan)
        stats=Counter();hashes={m:hashlib.sha256() for m in cs}
        for j in range(n):
            s=sample(seed,h,j)
            for m,c in cs.items():
                r=run_call(c,h,s,j);hashes[m].update(pack(r))
                if m=='R':baseline=r;verify(h,s,r,stats)
                elif r!=baseline:
                    q=diff.setdefault(hex(h),{}).setdefault(m,dict(n=0,first=j,diff=diverge(baseline,r)))
                    q['n']+=1
        coverage={m:blocks(c,h)for m,c in cs.items()}
        ds={m:v.hexdigest()for m,v in hashes.items()}
        models=[]if h==STORE else ['virtual allocation provider']
        if h==INIT:models.append('general deep copy call boundary')
        obs[hex(h)]=dict(cases=n,failures=sum(q['n'] for q in diff.get(hex(h),{}).values()),hashes=ds,expected=ds['R'],paths=stats,
           blocks=coverage,same_observed_blocks=coverage['R']==coverage['A']==coverage['B'],models=models)
        calls+=sum(c.calls for c in cs.values())
    return dict(observations=obs,differences=diff,summary=dict(roots=len(roots),cases=len(roots)*n,invocations=calls,failures=sum(q['failures']for q in obs.values())))
def direct(seed,n):return measure(seed,n,(DIMS,INIT,READ))
if __name__=='__main__':print(json.dumps(measure(sys.argv[1],int(sys.argv[2]),(STORE,)if len(sys.argv)>3 else(DIMS,INIT,READ))))
