"""Native 533660 explicit-origin viewport setup. No emulated services."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_MXCSR
from collections import Counter
H=0x533660;REGIONS=0x62c20c;SIZE=0x62ee90;SCALE=0x62eeb0
LEN=228;G=64
SCALES=(0,0x80000000,1,0x80000001,0x007fffff,0x807fffff,0x3e000000,0x3f000000,0x3f400000,0x3f800000,0x3fa00000,0x3fc00000,0x40000000,0x40200000,0x40400000,0x40800000,0xbf800000,0xc0000000,0x3eaaaaab,0x3f800008)
def f32(x):return single(fbits(x))
def setup(c):
    c.region=c.addr[REGIONS];c.wh=c.addr[SIZE];c.scale=c.addr[SCALE]
    c.writes=[];c.cover=set()
    for a,n in ((c.region-G,LEN),(c.wh,8),(c.scale,4)):
        for p in range(a&~4095,((a+n+4095)&~4095),4096):
            check(not c.img.code(p)and not c.img.code(p+4095),'actual data page')
            c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
    def writes(v,access,a,n,val,_):
        if STACK-65536<=a and a+n<=STACK:return
        check(c.region-G<=a and a+n<=c.region-G+LEN,'unexpected non-stack write '+hex(a))
        c.writes.append((a-c.region+G,n,val&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    a=c.addr[H];c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,u:c.cover.update(range(p-a,p-a+n)),None,begin=a,end=a+265)
def fixture(seed,j):
    r=keyed(seed,'viewport origin/'+str(j))
    if j<len(SCALES)*4:
        s=SCALES[j//4];w,h=[(640,480),(1281,961),(0,0),(-1,-3)][j%4]
        x,y=(-10000,20000)if j%2 else (20000,-10000)
    else:
        s=fbits(r.randrange(-65536,131072)/8192.);w,h,x,y=(r.randrange(-65536,131072)for _ in range(4))
    return (w,h,x,y,s,r.randbytes(LEN))
def oracle(f):
    w,h,x,y,s,blob=f;z=bytearray(blob)
    def place(off,vs):
        for j,v in enumerate(vs):put(z,G+off+4*j,v)
    scale=single(s);left=int(f32(-16.*scale));right=int(f32(-328.*scale));wd=int(f32(296.*scale));ht=int(f32(448.*scale))
    z[G+0x24:G+0x3c]=blob[G:G+24]
    place(0x1c,(x,y));place(0x24,(x,y,w,h));place(0x3c,(x-left,y-left,wd,ht));place(0x54,(x-right,y-left,wd,ht))
    return bytes(z)
def run_one(c,f,j):
    w,h,x,y,s,blob=f;c.v.mem_write(c.region-G,blob);c.v.mem_write(c.wh,word(w)+word(h));c.v.mem_write(c.scale,word(s))
    c.writes.clear();c.blocks.clear();before=c.calls
    c.call(H,args=(x,y),pop=2,clobber=j,limit=256)
    check(c.calls==before+1 and c.read(c.wh,8)==word(w)+word(h) and c.read(c.scale,4)==word(s),'unchanged actual inputs')
    body=c.addr[H];blocks={(p-body,n)for p,n in c.blocks}
    check(all(0<=p and p+n<=266 for p,n in blocks),'no external service')
    return c.read(c.region-G,LEN),tuple(c.writes),tuple(sorted(blocks)),c.v.reg_read(UC_X86_REG_MXCSR)
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():setup(c)
    paths=Counter();tallies={m:Counter()for m in cs};coverage={m:set()for m in cs};digits={m:hashlib.sha256()for m in cs};bad={}
    for j in range(n):
        f=fixture(seed,j);expected=oracle(f)
        bits=f[4];paths['negative_scale'if bits>>31 else'positive_scale']+=1
        if bits&0x7fffffff==0:paths['signed_zero']+=1
        elif bits&0x7f800000==0:paths['subnormal']+=1
        if f[2]<0 or f[3]<0:paths['negative_origin']+=1
        truth=None
        for m,c in cs.items():
            got,writes,blocks,flags=run_one(c,f,j);coverage[m].update(blocks)
            tallies[m]['writes']+=len(writes);tallies[m]['write_bytes']+=sum(v[1]for v in writes)
            digits[m].update(repr((got,writes,flags)).encode())
            if m=='R':
                check(got==expected,'independent viewport state formula')
                check(all(G+0x1c<=a and (a+k<=G+0x4c or G+0x54<=a and a+k<=G+0x64)for a,k,v in writes),'true writes are region fields only')
                truth=(got,writes,flags)
            elif (got,writes,flags)!=truth:
                e=bad.setdefault(m,dict(first=j,failures=0));e['failures']+=1
    blocks={m:dict(body=266,blocks=sorted(v),covered=len({i for p,n in v for i in range(p,p+n)}))for m,v in coverage.items()}
    dig={m:x.hexdigest()for m,x in digits.items()}
    obs=dict(cases=n,measured_calls={m:c.calls for m,c in cs.items()},hashes=dig,expected=dig['R'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],actual_coverage={m:len(c.cover)for m,c in cs.items()},paths=dict(paths),writes={m:dict(v)for m,v in tallies.items()},failures=len(bad),models=['Independent finite signed origin & scale formula; exact active depth copy and original preserved near/far bits, bounded global writes and MXCSR. Zero services.'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),observations={hex(H):obs},differences={hex(H):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
