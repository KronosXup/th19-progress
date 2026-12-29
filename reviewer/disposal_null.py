"""Every side cell is initially zero. A redundant zero write is still observable."""
import sys
sys.path[:0]=['/judge','/libpy']
from shifts_probe import *
SITES={0x4dd9e0:0x5d1a80,0x4eda10:0x5d1a7c,0x4f7160:0x5d1a70,0x505e40:0x5d1a88,0x50b440:0x5d1a68,0x51fd30:0x5d1a90,0x521af0:0x5d1a6c,0x5535e0:0x5d1a84}
def run_zero(seed,n):
    plan,cpus=start();errors={};hist=Counter();fails=0;traces={}
    for c in cpus.values():
        c.touch=[]
        lo=c.addr[0x5d1a60]
        c.v.mem_protect(lo&~4095,((lo+120+4095)&~4095)-(lo&~4095),UC_PROT_READ|UC_PROT_WRITE)
        def capture(v,op,p,size,value,owner):
            if STACK-65536<=p and p+size<=STACK:return
            owner.touch.append([p-owner.addr[0x5d1a60],size,value])
        c.v.hook_add(UC_HOOK_MEM_WRITE,capture,c)
    for a,site in SITES.items():
        h=hex(a);r=keyed(seed,h)
        for j in range(n):
            side=j%2;off=site-0x5d1a60+60*side
            expected=[]if a in (0x50b440,0x51fd30)else[[off,4,0]]
            sentinel=paint(r.randbytes(120),off,0)
            for m,c in cpus.items():
                c.touch.clear();p=c.addr[0x5d1a60];c.v.mem_write(p,sentinel)
                c.call(a,ecx=side,clobber=j)
                check(c.read(p,120)==sentinel,'null cell changed state')
                if j<2:traces.setdefault(h,{}).setdefault(m,[]).append(list(c.touch))
                if m=='R':check(c.touch==expected,'incorrect observation of null branch')
                hist[m+'_no_store'if not c.touch else m+'_store']+=1
                if c.touch!=expected:
                    fails+=1
                    errors.setdefault(h,{}).setdefault(m,dict(index=j,expected=expected,writes=list(c.touch)))
    return dict(summary=dict(roots=8,cases=n*8,invocations=sum(c.calls for c in cpus.values()),failures=fails,additional_credit=0),
             history=hist,differences=errors,traces=traces)
if __name__=='__main__':print(json.dumps(run_zero(sys.argv[1],int(sys.argv[2]))))
