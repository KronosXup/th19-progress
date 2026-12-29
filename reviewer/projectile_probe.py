"""Whole-owner birth, through the actual 2001-slot array constructor in each CPU. No substitution of the loop."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
ROOTS=(0x40e130,0x40e250,0x40e260,0x40e2f0,0x40e300,0x40d5a0,0x40da20)
PERIOD,PAIR,CLOCK,PLACE,INSERT,SLOT,POOL=ROOTS
EXPIRE=0x40e2a0
INIT=0x406f30
CURVE=0x405100
LIST=0x40df60
QUEUE=0x40e330
ITER=0x463400
TABLE=0x5a8410
ADDRESS=0xd100000
B=ADDRESS+0x100
WIDTH=0x1088
N=2001
SIZE=0x815724
TABLE_ONE=0x8156ac
TABLE_TWO=0x8156d4
def setup(c,plan):
    c.v.mem_map(ADDRESS,0x818000,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_protect(DATA,LIMIT,UC_PROT_READ)
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK));c.v.mem_write(0x24,word(41))
    c.v.hook_del(c.hook)
    c.stray=[];c.passes=Counter();c.slots=0;c.batch=[];c.order=[]
    for j,k in enumerate(plan['anchors'][hex(TABLE)]['pointers']):
        p=c.addr[TABLE]+j*4;check(p in c.img.reloc and c.img.code(c.addr[int(k,16)])and get(c.read(p,4))==c.addr[int(k,16)],'wrong table')
    def visit(v,p,n,k):
        dest=v.reg_read(CX)
        if k==ITER:
            sp=v.reg_read(SP);first,w,count,make,end=struct.unpack('<5I',c.read(sp+4,20))
            check((make,end)==(c.addr[SLOT],c.addr[EXPIRE]),'incorrect array methods')
            c.batch.append((first-c.base,w,count))
        elif k==SLOT:
            exp=c.base+(0x60+WIDTH*c.slots if c.top==POOL else 0)
            check(dest==exp,'skipped or repeated object')
            c.slots+=1
        elif k==QUEUE:
            check(get(c.read(v.reg_read(SP)+4,4))==0,'nonempty queue head')
            c.order.append(dest-c.base)
        elif k in (INIT,LIST,CURVE):
            if c.top==SLOT:c.order.append((hex(k),dest-c.base))
            c.passes[k]+=1
    for k in (ITER,SLOT,QUEUE,INIT,LIST,CURVE):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,visit,k,begin=p,end=p)
    def bounds(v,t,p,n,val,ctx):
        if p!=0 or n!=4:c.stray.append((p,n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,bounds,begin=0,end=4095)
def generate(r,j,a):
    p=B+4*(j%16)
    size=SIZE if a==POOL else WIDTH if a==SLOT else 0x180
    memory=bytearray(r.randbytes(size+128))
    out=memory.copy();arg=dict(ecx=p)
    start=64;ret=None;stats=Counter();order=[]
    i32=lambda offset:get(memory,start+offset)
    def w(off,q):put(out,start+off,q)
    def make(off,q):put(memory,start+off,q);w(off,q)
    if a==PERIOD:
        now=r.choice([0,1,-1,-2147483647,2147483647,r.randrange(-100000,100000)])
        prev=now if j%3==0 else (now-1)
        step=r.choice([-97,-8,-4,-1,1,2,5,60,128,r.randrange(1,500)])
        make(0,prev);make(4,now);arg['args']=(step,)
        ret=int(now!=prev and now%step==0);stats['period_'+str(ret)]+=1
    elif a in (PAIR,PLACE):
        x,y=r.getrandbits(32),r.getrandbits(32)
        if j%6==0:x,y=0x80000000,0x7fc00000
        if j%6==1:x,y=0xff800000,0x7f800000
        arg['fp']=(r.getrandbits(32),x,y)
        off=0 if a==PAIR else 0x4c
        w(off,x);w(off+4,y)
        if a==PAIR:ret=p
        stats['pair_store']+=1
    elif a==CLOCK:
        raw=fbits(r.choice([-0.,0.,.75,-.75,1.5,-3.5,r.uniform(-32767,32767)]))
        n=int(single(raw))
        arg['fp']=(r.getrandbits(32),raw)
        make(16,(r.getrandbits(32)&~1)|(j&1))
        if not i32(16)&1:w(12,0);w(16,i32(16)|1)
        w(0,n-1);w(4,n);w(8,raw);stats['keep_slot'if j&1 else'reset_slot']+=1
    elif a==INSERT:
        fresh=0x60;old=0xa0;arg['args']=(p+fresh,)
        make(4,p+old if j&1 else 0);make(16,p if j&2 else p+old)
        if j%5==0:make(fresh+4,0)
        if i32(4):
            w(fresh+4,p+old);w(old+8,p+fresh);stats['linked']+=1
        else:stats['empty']+=1
        w(4,p+fresh);w(fresh+8,p);w(12,p)
        if i32(16)==p:w(16,p+fresh);stats['tail']+=1
    else:
        ret=p;slots=N if a==POOL else 1
        out[start:start+size]=bytes(size)
        def retain(off,n):out[start+off:start+off+n]=memory[start+off:start+off+n]
        if a==POOL:
            w(0,TABLE);w(4,2);retain(0x5c,4)
            for at in (TABLE_ONE,TABLE_TWO):w(at+16,p+at)
            order=[TABLE_ONE,TABLE_TWO]
        else:
            order=[(hex(INIT),0x18),(hex(CURVE),0x18+0x90),(hex(CURVE),0x18+0xe8),(hex(CURVE),0x18+0x170),
                   (hex(CURVE),0x18+0x2c4),(hex(LIST),0x6c4),(hex(CURVE),0xf4c)]
        for k in range(slots):
            q=(0x60 if a==POOL else 0)+WIDTH*k
            for at,n in [(0x18+0x45e,2),(0x18+0x582,2),(0x6a4,4),(0xae4,4),(0xf49,3)]:retain(q+at,n)
        stats['slots']=slots;stats['callback_records']=14*slots
    return p,bytes(memory),bytes(out),arg,ret,stats,order
def run(seed,n,slots,pools,only=None):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c,plan)
    for a in (ROOTS if only is None else only):
        h=hex(a);r=keyed(seed,h);times=pools if a==POOL else slots if a==SLOT else n
        want=hashlib.sha256();got={m:hashlib.sha256()for m in cpus};hooks={};bad=0;stats=Counter()
        for m,c in cpus.items():
            p=c.addr[a];length=plan['procedures'][h]['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length-1),length)
        for j in range(times):
            p,d,expected,args,ret,paths,order=generate(r,j,a);stats.update(paths)
            count=paths['slots'];calls={INIT:count,LIST:count,CURVE:5*count} if count else {}
            batch=[(0x60,WIDTH,N)]if a==POOL else[]
            proof=repr((ret,order,batch,count,sorted(calls.items()))).encode();want.update(expected);want.update(proof)
            for m,c in cpus.items():
                c.v.mem_write(p-64,d);c.base=p;c.top=a;c.batch.clear();c.slots=0;c.order.clear();c.passes.clear()
                try:value=c.call(a,**args,clobber=j,limit=20000000 if a==POOL else 70000)
                except Exception as exc:raise ValueError(str((h,m,j,c.slots,c.order[:8],c.batch[:1],str(exc))))from exc
                final=bytearray(c.read(p-64,len(d)))
                if a==POOL:
                    check(get(final,64)==c.addr[TABLE],'incorrect owner dispatch')
                    put(final,64,TABLE)
                result=repr((value if ret is not None else None,c.order,c.batch,c.slots,sorted(c.passes.items()))).encode()
                got[m].update(final);got[m].update(result)
                if expected!=final or result!=proof or c.stray or c.read(0,4)!=word(MASK):
                    pos=mismatch(expected,final)
                    errors.setdefault(h,{}).setdefault(m,dict(index=j,offset=pos-64 if pos!=None else None,expected=proof.decode(),seen=result.decode(),stray=c.stray[:4],
                        expected_diff=expected[pos:pos+12].hex()if pos else'',actual_diff=final[pos:pos+12].hex()if pos else''))
                    bad+=1;c.stray.clear()
        seen={}
        for m,c in cpus.items():c.v.hook_del(hooks[m][0]);seen[m]=c.seen(a,hooks[m][1])
        obs[h]=dict(cases=times,failures=bad,paths=stats,models=[],expected=want.hexdigest(),hashes={m:v.hexdigest()for m,v in got.items()},
              blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(roots=len(obs),cases=sum(q['cases']for q in obs.values()),invocations=sum(c.calls for c in cpus.values()),
            failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:5]),only=[int(h,16)for h in sys.argv[5:]]or None)))
