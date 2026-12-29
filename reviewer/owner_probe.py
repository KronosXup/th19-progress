"""Direct checks of context initialization, release order and the offset returned for the payload.
The release walk must not clear the queue head. It is cleared by a separate call, as in the original."""
import sys
sys.path[:0]=['/judge','/libpy']
from ecl_lifetimes import *
INITIALIZE=0x40f220
TEARDOWN=0x40f2f0
PAYLOAD=0x40f390
EXTEND=(INITIALIZE,TEARDOWN,PAYLOAD)
def reset_fields(current):
    out=bytearray(current)
    put(out,0x1214,get(out,0x1214)&~1)
    put(out,0x10,0);put(out,0x18,-1);put(out,0x14,-1)
    put(out,0x1024,-1);put(out,0x1028,START);put(out,0x102c,0)
    for i in range(8):put(out,0x105c+i*48,0)
    put(out,12,START+16);put(out,0x101c,0);put(out,0x1020,0)
    out[HEAD:HEAD+16]=word(START+16)+bytes(12)
    return bytes(out)
def fixture(src,r,j,entry):
    state=bytearray(src);events=[]
    for offset in [12,0x10,0x14,0x18,0x1024,0x1028,0x102c,0x1214,0x101c,0x1020]:put(state,offset,r.getrandbits(32))
    for i in range(8):put(state,0x105c+48*i,r.getrandbits(32))
    active=START+frame(j%5);put(state,12,active)
    order=r.sample([1,2,3,4],j%5);nonnull=set(i for i in order if r.randrange(4)!=0)
    put(state,HEAD,START+16);put(state,HEAD+4,START+node(order[0])if order else 0)
    for k,i in enumerate(order):
        p=node(i);q=frame(i)
        put(state,p,START+q if i in nonnull else 0)
        put(state,p+4,START+node(order[k+1])if k+1<len(order)else 0)
        put(state,p+8,START+node(order[k-1])if k else START+HEAD)
        put(state,p+12,0)
        if entry==TEARDOWN:
            for ptr in ([START+q,START+p]if i in nonnull else [START+p]):
                events.extend([('enter',),('release',ptr,active),('leave',)])
    expected=reset_fields(state)if entry==INITIALIZE else bytes(state)
    ret=START+0x1230 if entry==PAYLOAD else None
    return bytes(state),expected,events,ret
def test_owners(seed,count):
    plan,cpus=start();errors={};data={}
    for c in cpus.values():init_guest(c)
    for a in EXTEND:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);stats=Counter()
        row=plan['procedures'][h];ref=hashlib.sha256();bad=0;hashes={m:hashlib.sha256()for m in cpus}
        for j in range(count):
            before,after,events,ret=fixture(src,r,j,a)
            ref.update(after+repr((events,ret)).encode());stats.update(k[0]for k in events);stats['no_calls']+=not events
            for m,c in cpus.items():
                c.trace.clear();c.write(START,before)
                rd=c.call(a,ecx=START,limit=100000,clobber=j)
                result=c.read(START,SIZE);val=rd if ret is not None else None
                check(not c.held and not c.depth and not c.escape and c.read(c.addr[LOCK],48)==CLEAN,'unbalanced context or stray write')
                hashes[m].update(result+repr((c.trace,val)).encode())
                if result!=after or c.trace!=events or val!=ret:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,offset=mismatch(after,result),wanted=events[:7],seen=c.trace[:7],ret=[ret,val]))
        blocks={}
        for m,c in cpus.items():
            start_at=c.addr[a];n=row['length'] if m=='R'else c.img.procs[start_at][0][1]
            steps=sorted((p-start_at,s)for p,s in c.blocks if start_at<=p<start_at+n)
            check(steps and all(k+s<=n for k,s in steps),'unexpected block extent')
            if a!=TEARDOWN:check(len(c.blocks)==len(steps),'unexpected transfer')
            blocks[m]=steps;c.blocks.clear()
        data[h]=dict(cases=count,failures=bad,stats=stats,models=row['details'].get('models',[]),expected=ref.hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=data,differences=errors,summary=dict(roots=len(data),cases=count*len(data),invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in data.values())))
if __name__=='__main__':print(json.dumps(test_owners(sys.argv[1],int(sys.argv[2]))))
