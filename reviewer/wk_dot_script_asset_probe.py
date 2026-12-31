"""Actual offset resolver and original shared file read interface. Bounded synthesized file bytes; no real archive access."""
import sys,json,struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x546000;READ=0x4d6760;BUF=DATA+0x1000;RESULT=DATA+0x8000;NAME=DATA+0x9000;STUB=DATA+LIMIT-0x1000
def setup(c,control=False):
    c.events=[];c.cover=set();c.writes=[];c.calls_read=0;c.calls_wrapper=0;c.root=c.addr[ROOT]
    c.v.mem_protect(STUB,4096,UC_PROT_READ|UC_PROT_EXEC)
    if c.mode!='R':
        slot=c.img.symbols['_read_encoded_file'];p=slot&~4095
        check(not c.img.code(slot) and not c.img.code(p+4095),'actual file callback data')
        c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.v.mem_write(slot,word(STUB))
    def wrapper(u,a,n,_):
        c.calls_wrapper+=1
        sp=u.reg_read(SP)
        # Native original and compiled Store::read receive the actual shared register ABI.
        args=(u.reg_read(CX),u.reg_read(DX),get(c.read(sp+4,4)))
        check(args==(NAME,0,0),'actual three-argument register ABI '+str(args))
    c.v.hook_add(UC_HOOK_CODE,wrapper,begin=c.addr[READ],end=c.addr[READ])
    def service(u,a,n,_):
        sp=u.reg_read(SP)
        if c.mode=='R':name,size,mode=u.reg_read(CX),u.reg_read(DX),get(c.read(sp+4,4))
        else:name,size,mode=(get(c.read(sp+4+4*k,4))for k in range(3))
        check((name,size,mode)==(NAME,0,0),'actual file read endpoint')
        c.events.append((c.read(name,64).split(b'\0')[0].hex(),size,mode,c.available));c.calls_read+=1
        u.reg_write(AX,BUF if c.available else 0);u.reg_write(SP,sp+4);u.reg_write(IP,get(c.read(sp,4)))
    a=c.addr[READ] if c.mode=='R'else STUB
    c.v.hook_add(UC_HOOK_CODE,service,begin=a,end=a)
    def covered(u,a,n,_):c.cover.update(range(a-c.root,a-c.root+n))
    n=93 if c.mode=='R'else c.img.procs[c.root][0][1]
    c.v.hook_add(UC_HOOK_CODE,covered,begin=c.root,end=c.root+n-1)
    def wrote(u,k,a,n,v,_):
        if BUF-16<=a<BUF+0x1010 or RESULT<=a<RESULT+32:c.writes.append((a,n,v&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,wrote)
def direct(seed,n,control=False):
    _,cs=start();rng=keyed(seed,'script-offsets');dig={m:hashlib.sha256()for m in cs};bad={};phases=Counter()
    for c in cs.values():setup(c,control)
    for j in range(n):
        available=j%11!=0;count=j%41;raw=bytearray(rng.randbytes(0x1000));struct.pack_into('<HH',raw,0,rng.randrange(65536),count)
        # Negative sentinels are preserved and zero is a valid relative address.
        vals=[rng.choice((-2147483648,-65537,-2,-1,0,1,15,113,332,0xeff,2147483647))for _ in range(40)]
        for k,x in enumerate(vals):put(raw,0xf0+4*k,x)
        expected=raw.copy();writes=[]
        if available:
            for k,x in enumerate(vals[:count]):
                if x>=0:put(expected,0xf0+4*k,BUF+0x190+x);writes.append((BUF+0xf0+4*k,4,(BUF+0x190+x)&MASK))
        phases['missing'if not available else 'ready']+=1;phases['zero_count']+=int(count==0)
        red=rng.randbytes(32);name=('synthetic-%d.asset'%j).encode()+b'\0';retguard=rng.randbytes(28);ref=None
        desired=(0 if available else MASK,word(BUF if available else 0)+retguard,red[:16]+bytes(expected)+red[16:],[(name[:-1].hex(),0,0,available)],[(RESULT,4,BUF if available else 0)]+writes)
        for m,c in cs.items():
            c.available=available;c.events.clear();c.writes.clear();c.blocks.clear()
            c.write(BUF-16,red[:16]+raw+red[16:]);c.write(RESULT,word(0xf15e28d0)+retguard);c.write(NAME,name+bytes(64-len(name)))
            v=c.call(ROOT,args=(RESULT,NAME),clobber=j,limit=10000)
            got=(v,c.read(RESULT,32),c.read(BUF-16,0x1020),c.events.copy(),c.writes.copy())
            if m=='R':
                check(got==desired,('independent original oracle',j));ref=got
            elif got!=ref:
                b=bad.setdefault(m,dict(n=0,first=j));b['n']+=1
            dig[m].update(repr(got).encode())
    hs={m:d.hexdigest()for m,d in dig.items()};bs={m:dict(body=93 if m=='R'else c.img.procs[c.root][0][1],covered=len(c.cover),coverage=sorted(c.cover))for m,c in cs.items()}
    ev={m:dict(wrapper=c.calls_wrapper,endpoint=c.calls_read)for m,c in cs.items()}
    if not control:check(not bad and len(set(hs.values()))==1 and all(v['body']==v['covered']==93 for v in bs.values())and all(v==dict(wrapper=n,endpoint=n)for v in ev.values()),('actual result',bad,bs))
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(v['n']for v in bad.values())),observations={hex(ROOT):dict(cases=n,expected=hs['R'],hashes=hs,blocks=bs,same_observed_blocks=bs['R']==bs['A']==bs['B'],actual_events=ev,paths=dict(phases),failures=sum(v['n']for v in bad.values()),models=['Original file read + true compiled Store::read register ABI and terminal read callback; valid initialized resource, signed offsets, whole synthetic allocation and write sequence.'])},differences={hex(ROOT):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
