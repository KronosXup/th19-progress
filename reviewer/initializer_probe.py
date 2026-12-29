"""Examine two clocked transition types and complete initial states, including bytes they must leave alone.
The original memory fill and both new fill implementations execute normally. No write hook supplies a value."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
PAIR=0x4069a0
TRIPLE=0x405100
INITIAL=0x406a30
RECORD=0x406f30
VIEW=0x40c480
FILL=0x465370
ROOTS=(PAIR,INITIAL,RECORD,VIEW)
SIZE={PAIR:0x44,INITIAL:0x4d8,RECORD:0x634,VIEW:0x18c}
RESERVED={PAIR:[],INITIAL:[(0x45e,2)],RECORD:[(0x45e,2),(0x582,2)],VIEW:[(0x60,128)]}
def allowed(a):
    size=SIZE[a]
    mask=bytearray([1])*size
    for offset,width in RESERVED[a]:mask[offset:offset+width]=bytes(width)
    return {i for i,val in enumerate(mask)if val}
def inputs(r,j,a):
    p=DATA+0x100+4*(j%16)
    kind=j%5
    before=bytearray(r.randbytes(SIZE[a]+64))
    if kind in (0,1,2):before[32:-32]=bytes([0,255,0xa5][kind:kind+1])*SIZE[a]
    after=before.copy();after[32:-32]=bytes(SIZE[a])
    for off,n in RESERVED[a]:after[32+off:32+off+n]=before[32+off:32+off+n]
    events=[]
    if a==RECORD:events.append(('initial',0))
    if a in (INITIAL,RECORD):
        events.extend(('curve',k)for k in (0x90,0xe8,0x170))
        events.extend(('pair',k)for k in (0x1f8,0x23c,0x280))
        events.append(('curve',0x2c4))
        events.extend(('clear',k,0,0x40)for k in (0x3d4,0x414))
        if a==RECORD:events.append(('clear',0x5b4,0,64))
    if a==PAIR:events.append(('pair',0))
    return p,bytes(before),bytes(after),events,kind
def bind(c):
    c.trace=[];c.stray=[];c.touched=set()
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK));c.v.mem_write(0x24,word(41))
    def writes(v,k,p,n,val,extra):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if c.origin<=p and p+n<=c.origin+c.size:c.touched.update(range(p-c.origin,p-c.origin+n));return
        c.stray.append((hex(p),n))
    def calls(v,p,n,k):
        if k==FILL:
            sp=v.reg_read(SP);dest,value,w=struct.unpack('<III',c.read(sp+4,12))
            c.trace.append(('clear',dest-c.origin,value,w))
        elif k==INITIAL:
            if c.a!=INITIAL:c.trace.append(('initial',v.reg_read(CX)-c.origin))
        else:c.trace.append(('curve'if k==TRIPLE else'pair',v.reg_read(CX)-c.origin))
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    for k in [TRIPLE,PAIR,FILL,INITIAL]:
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,calls,k,begin=p,end=p)
def run(seed,n):
    plan,cpus=start();errors={};obs={}
    for c in cpus.values():bind(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h);expected=hashlib.sha256();digests={m:hashlib.sha256()for m in cpus}
        coverage=allowed(a);stats=Counter();failure=0
        for j in range(n):
            p,src,want,events,kind=inputs(r,j,a)
            payload=want+word(p)+repr(events).encode();expected.update(payload)
            stats.update(ev[0]for ev in events);stats['fill_'+str(kind)]+=1
            for m,c in cpus.items():
                c.origin=p;c.size=SIZE[a];c.a=a;c.trace.clear();c.touched.clear()
                c.write(p-32,src)
                concrete=c.call(a,p,edx=(j*0x134f73)&MASK,clobber=j,limit=80000)
                out=c.read(p-32,len(src));observed=out+word(concrete)+repr(c.trace).encode();digests[m].update(observed)
                if observed!=payload or c.stray or c.touched!=coverage or c.read(0,4)!=word(MASK):
                    failure+=1
                    errors.setdefault(h,{}).setdefault(m,dict(case=j,begin=p,first=mismatch(want,out),returns=[p,concrete],events=c.trace.copy(),expected=events,
                        missing=sorted(coverage-c.touched)[:8],extra=sorted(c.touched-coverage)[:8],escaped=c.stray[:4]))
                    c.stray.clear()
        seen={}
        for m,c in cpus.items():
            def length(k):
                if m!='R':return c.img.procs[c.addr[k]][0][1]
                return 346 if k==FILL else plan['procedures'][hex(k)]['length']
            deps=[]if a in (PAIR,VIEW)else[TRIPLE,PAIR,FILL]+([INITIAL]if a==RECORD else[])
            seen[m]=c.seen(a,length(a),[(k,length(k))for k in deps])
        obs[h]=dict(cases=n,paths=stats,failures=failure,models=[],bytes_written=len(coverage),untouched=RESERVED[a],expected=expected.hexdigest(),
              hashes={m:x.hexdigest()for m,x in digests.items()},blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(cases=n*len(ROOTS),roots=len(ROOTS),invocations=sum(c.calls for c in cpus.values()),failures=sum(e['failures']for e in obs.values())),
        observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
