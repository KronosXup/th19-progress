"""Every required byte is initialized by the tested code. Red zones, reserved bytes and call order are verified."""
import sys
sys.path[:0]=['/judge','/libpy']
from initializer_probe import *
POOL,ITEM,LIST,SHORT,LONG,CHAIN,RING,NODE=0x405060,0x414400,0x40df60,0x40de10,0x40ded0,0x40f620,0x40f6d0,0x415d20
ORDER={POOL:0x64c,ITEM:0xcf0,LIST:0x420,SHORT:0x484,LONG:0x464,CHAIN:0x46c,RING:0x460,NODE:0x3c}
OFFSETS={SHORT:0x60,LONG:0x38,CHAIN:0x2c,RING:0x3c}
def layout(a):
    gap=[];calls=[];deps=[]
    for at in {POOL:[0],ITEM:[0x14,0x648]}.get(a,[]):
        gap.extend([(at+0x45e,2),(at+0x582,2)])
        calls.extend([('record',at),('initial',at)])
        calls.extend(('curve',at+o)for o in (0x90,0xe8,0x170))
        calls.extend(('pair',at+o)for o in (0x1f8,0x23c,0x280))
        calls.append(('curve',at+0x2c4))
        calls.extend(('clear',at+o,0,64)for o in (0x3d4,0x414,0x5b4))
        deps=[RECORD,INITIAL,TRIPLE,PAIR,FILL]
    if a==POOL:gap.append((0x645,3))
    if a in OFFSETS:
        calls.append(('actions',OFFSETS[a]));deps=[LIST]
    if a==LIST:calls.append(('actions',0))
    expected=set(range(ORDER[a]))
    for p,n in gap:expected.difference_update(range(p,p+n))
    return gap,calls,deps,expected
def setup(c):
    bind(c)
    def watch(v,p,n,k):c.trace.append((k,v.reg_read(CX)-c.origin))
    for h,name in [(RECORD,'record'),(LIST,'actions')]:
        p=c.addr[h];c.v.hook_add(UC_HOOK_CODE,watch,name,begin=p,end=p)
def run_extra(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c)
    for a,size in ORDER.items():
        h=hex(a);rng=keyed(seed,h);gap,calls,deps,coverage=layout(a)
        want=hashlib.sha256();got={m:hashlib.sha256()for m in cpus};bad=0;events=Counter()
        for j in range(n):
            p=DATA+0x400+4*(j%16)
            before=bytearray(rng.randbytes(size+64))
            if j%4<2:before[32:32+size]=bytes([255 if j%4 else 0])*size
            after=before.copy();after[32:32+size]=bytes(size)
            if a==SHORT:put(after,32+0x2c,fbits(8.))
            for off,k in gap:after[32+off:32+off+k]=before[32+off:32+off+k]
            expect=bytes(after)+word(p)+repr(calls).encode();want.update(expect)
            events.update(v[0]for v in calls)
            for name,c in cpus.items():
                c.origin=p;c.a=a;c.size=size;c.trace.clear();c.touched.clear();c.write(p-32,before)
                value=c.call(a,p,edx=j,clobber=j,limit=120000)
                final=c.read(p-32,len(after));seen=final+word(value)+repr(c.trace).encode();got[name].update(seen)
                if seen!=expect or coverage!=c.touched or c.stray or c.read(0,4)!=word(MASK):
                    bad+=1
                    errors.setdefault(h,{}).setdefault(name,dict(case=j,returns=[p,value],byte=mismatch(after,final),missing=sorted(coverage-c.touched)[:6],
                        extra=sorted(c.touched-coverage)[:6],stray=c.stray[:5],expected=calls,seen=c.trace.copy()))
                    c.stray.clear()
        blocks={}
        for name,c in cpus.items():
            def length(t):
                if name!='R':return c.img.procs[c.addr[t]][0][1]
                if t==FILL:return 346
                return plan['procedures'][hex(t)]['length']
            blocks[name]=c.seen(a,length(a),[(t,length(t))for t in deps])
        obs[h]=dict(cases=n,models=[],failures=bad,untouched=gap,bytes_written=len(coverage),events=events,
            expected=want.hexdigest(),hashes={m:q.hexdigest()for m,q in got.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(s['failures']for s in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run_extra(sys.argv[1],int(sys.argv[2]))))
