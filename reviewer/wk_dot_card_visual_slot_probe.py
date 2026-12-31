"""Real native visual-slot allocation, handle release, bank VM and list publication.
The isolated fault mode invalidates the just-issued slot before genuine lookup, and compares
the actual null-store fault, clearing and partial state without modifying code or replacing lookup.
"""
import sys,json,struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
ROOT=0x4dea70;MAN=0x10000000;OVER=DATA;BANK=OVER+0x10000;SIDE=OVER+0x20000;OWNER=OVER+0x30000;CTX=OWNER+0x100;ASSETS=OWNER+0x200;CH=OVER+0x40000;TEMPL=0x19000000
OBJ=MAN+0x754+0x64c;OLD=MAN+0x754+10*0x64c;HANDLE=0x4567000a
DATA_GLOBALS={0x5d19bc:4,0x5c3d80:4,0x62aec8:48,0x5c6418:4,0x596da0:4,0x62eeb0:4,0x62ce48:16}
CALLS={'spawn':0x4cb960,'pool':0x4cacd0,'template':0x403d90,'vm':0x4bd660,'publish':0x4cbf30,'dispose':0x4cb3d0,'tree':0x4cb710,'lookup':0x4cb8b0}
def wr(c,p,*v):c.v.mem_write(p,b''.join(word(x)for x in v))
def rd(c,p):return get(c.read(p,4))
def init(c):
    for a,n in ((0,0x1000),(MAN,0x10000),(MAN+0x64c0000,0x10000),(MAN+0x8200000,0x2000),(TEMPL,0x20000)):c.v.mem_map(a,n,UC_PROT_READ|UC_PROT_WRITE)
    for h,n in DATA_GLOBALS.items():
        a=c.addr[h]
        for p in range(a&~4095,(a+n+4095)&~4095,4096):
            check(not c.img.code(p)and not c.img.code(p+4095),'actual data only');c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.events=[];c.cover=set();c.count=Counter();c.faults=0;c.injected=False
    root=c.addr[ROOT]
    def seen(v,a,n,_):c.cover.update(range(a-root,a-root+n))
    c.v.hook_add(UC_HOOK_CODE,seen,begin=root,end=root+297)
    guard=c.addr[0x62aec8]
    def lock(v,a,n,key):
        sp=v.reg_read(SP);check(rd(c,sp+4)==guard,'actual creation guard')
        c.count[key]+=1;wr(c,guard+44,1 if key=='enter'else 0);v.reg_write(AX,0);v.reg_write(SP,sp+4);v.reg_write(IP,rd(c,sp))
    for h,k in [(0x46230c,'enter'),(0x46231d,'leave')]:c.v.hook_add(UC_HOOK_CODE,lock,k,begin=c.addr[h],end=c.addr[h])
    def hit(v,a,n,k):
        c.count[k]+=1;sp=v.reg_read(SP)
        if k=='spawn':
            check(v.reg_read(CX)==BANK,'actual bank');args=[rd(c,sp+4*j)for j in range(3,9)]
            check(args==[c.script,0,0,14,0,0],'actual spawn arguments');c.events.append((k,*args))
        elif k=='dispose':c.events.append((k,v.reg_read(CX)-SIDE,rd(c,v.reg_read(CX))))
        elif k=='lookup':
            h=rd(c,sp+4);c.events.append((k,h))
            if c.force_fault and h==c.issue and rd(c,OWNER+0x1c)==c.issue:
                check(not c.injected and rd(c,OBJ+0x4d8)==c.issue and c.read(OBJ+0x644,1)==b'\x01','actual newly issued slot before injected invalidation')
                c.v.mem_write(OBJ+0x644,b'\0');c.injected=True
                c.v.mem_protect(0,4096,UC_PROT_READ)
    for k,h in CALLS.items():
        a=c.addr[h];c.v.hook_add(UC_HOOK_CODE,hit,k,begin=a,end=a)
def prepare(c,j,seed,fault):
    rng=keyed(seed,'card-visual/'+str(j));c.events.clear();c.injected=False;c.force_fault=fault;c.blocks.clear()
    for a,n in ((MAN,0x10000),(MAN+0x64c0000,0x10000),(MAN+0x8200000,0x2000),(OVER,0x60000),(TEMPL,0x20000)):c.v.mem_write(a,bytes(n))
    c.v.mem_protect(0,4096,UC_PROT_READ|UC_PROT_WRITE);wr(c,0,MASK)
    for h,v in ((0x5d19bc,MAN),(0x5c3d80,0xbb40e64e),(0x5c6418,fbits(1.)),(0x596da0,c.addr[0x5c6418]),(0x62eeb0,fbits(1.))):wr(c,c.addr[h],v)
    wr(c,c.addr[0x62aec8],0x101);wr(c,c.addr[0x62aec8]+44,0);wr(c,c.addr[0x62ce48],16,0,328,0)
    epoch=(0xffff if j%9==0 else 0x10000+(j%100) if j%9==1 else j)
    wr(c,MAN+0x8200f7c,epoch);c.issue=((((epoch+1)&0xffff)or 1)<<16)|1
    wr(c,BANK,2);wr(c,BANK+0x210,TEMPL);wr(c,MAN+0x64c0780+8,BANK);wr(c,MAN+0x710,j&1)
    for k in range(64):
        at=TEMPL+k*0x634;wr(c,at+0x18,3,2,2,k%4,k,MASK);c.v.mem_write(at+0x4b4,b'\x01')
    q=MAN+0x64c076c;node=[MAN+0x754+(k+1)*0x64c+0x634 for k in range(2)]
    wr(c,q,0,node[0],0,q,node[1])
    for k,at in enumerate(node):wr(c,at,at-0x634,node[k+1]if k==0 else 0,node[k-1]if k else q,q,0,k+1)
    code=rng.randrange(1,0x7fffffff);wr(c,OWNER+8,code);wr(c,OWNER+0x1c,0xf0f01234);wr(c,OWNER+0x5c,CTX);wr(c,CTX+4,SIDE);wr(c,CTX+0x20,ASSETS);wr(c,ASSETS+0x10,BANK)
    x,y=rng.randrange(-1000000,1000000),rng.randrange(-1000000,1000000);wr(c,SIDE+0x698,x,y);player=(0,1,2,MASK)[j%4];wr(c,SIDE+0x2070,player)
    free=j%12 if fault else j%13;child=[CH+0x1000,CH+0x2000];links=[CH+0x20,CH+0x40]
    wr(c,OLD+0x4d8,HANDLE);wr(c,OLD+0x644,1);wr(c,OLD+0x540,links[0]);wr(c,links[0],child[0],links[1]);wr(c,links[1],child[1],0)
    for k in child:wr(c,k+0x578,2)
    for k in range(12):
        at=SIDE+0x1290+k*0x128;c.v.mem_write(at,rng.randbytes(0x128));wr(c,at,0 if k==free else j%3+1)
        if k==free:wr(c,at+0xdc,(0,HANDLE,HANDLE^0x10000)[j//13%3])
    a,b=rng.randrange(-99,100),rng.randrange(-99,100);c.script=(2,6,12,17,21,23,26,30,34,37,40,46,50)[j%13]
    args=(rng.getrandbits(32),a,rng.getrandbits(32),b,c.script);p=0 if free==12 else SIDE+0x1290+free*0x128
    return args,p,code,x,y+128*(b if player else a),child,q
def run(seed,n,fault=False,control=False):
    _,cs=start()
    for c in cs.values():init(c)
    dig={m:hashlib.sha256()for m in cs};bad={};phases=Counter()
    for j in range(n):
        ref=None
        for m,c in cs.items():
            args,p,code,x,y,child,q=prepare(c,j,seed,fault)
            if fault:
                try:c.call(ROOT,ecx=OWNER,args=args,clobber=j,limit=50000)
                except ValueError as e:
                    off=c.v.reg_read(IP)-c.addr[ROOT];check('WRITE_PROT'in str(e) and off==0x10b and c.injected,'actual null sprite store fault '+str((m,j,off,e)));c.faults+=1
                else:raise ValueError('actual fault was not observed')
                ret=0x10b;check(rd(c,p+0xdc)==0,'real clearing before fault')
            else:
                ret=c.call(ROOT,ecx=OWNER,args=args,clobber=j,limit=50000)
                check(ret==p,'actual selected visual slot')
            if p:
                # Real initialized coordinates, copied card identity, and post-create position.
                check(rd(c,p)==2 and rd(c,p+0xfc)==code,'actual initialized card')
                if not control:
                    check(rd(c,p+0x70)==(x&MASK)and rd(c,p+0x74)==(y&MASK)and c.read(p+0x70,8)==c.read(p+0x78,8),'actual fixed point placement')
                if not fault:
                    check(rd(c,p+0xdc)==rd(c,OWNER+0x1c)==c.issue and rd(c,p+0x114)==0 and rd(c,OBJ+0x618)==0xc479c000,'actual allocated VM and visual phase')
                else:check(rd(c,OWNER+0x1c)==c.issue,'actual new handle published before fault')
            got=(ret,tuple(c.events),c.read(SIDE,0x2074),c.read(OWNER,0x60),tuple(c.read(k,0x634)for k in (OBJ,OLD,*child)),c.read(MAN+0x714,64),c.read(q,20),rd(c,MAN+0x8200f7c),rd(c,BANK+0x238))
            if m=='R':ref=got;phases['fault'if fault else'full'if not p else'created']+=1
            elif got!=ref:
                b=bad.setdefault(m,dict(n=0,first=j));b['n']+=1
            dig[m].update(repr(got).encode())
    hs={m:d.hexdigest()for m,d in dig.items()};bs={m:dict(body=298 if m=='R'else c.img.procs[c.addr[ROOT]][0][1],covered=len(c.cover),coverage=sorted(c.cover))for m,c in cs.items()};ev={m:dict(c.count)for m,c in cs.items()}
    if not control:check(not bad and len(set(hs.values()))==1 and bs['R']==bs['A']==bs['B']and ev['R']==ev['A']==ev['B'],'actual full state and service order')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(v['n']for v in bad.values())),observations={hex(ROOT):dict(cases=n,expected=hs['R'],hashes=hs,blocks=bs,same_observed_blocks=bs['R']==bs['A']==bs['B'],actual_events=ev,paths=dict(phases),faults={m:c.faults for m,c in cs.items()},failures=sum(v['n']for v in bad.values()),models=['Actual old object removal, allocation, VM initialization, list publication and real lookup. Lock terminal native boundary only; optional injection is explicitly a fault test, not successful gameplay.'])},differences={hex(ROOT):bad}if bad else {})
def direct(seed,n):return run(seed,n)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
