"""Actual drawing callback traversal; card-specific draw implementations are explicit service boundaries."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x4dd680;W=DATA+0x1000;N=DATA+0x2000;C=DATA+0x4000;VT=DATA+0x8000;DRAW=STOP+0x80
def wr(c,a,b):c.write(a,word(b))
def rd(c,a):return get(c.read(a,4))
def init(c):
    c.v.mem_map(STOP,4096,UC_PROT_READ|UC_PROT_EXEC);c.v.mem_write(DRAW,b"\xc3")
    c.root=c.addr[ROOT];c.cover=set();c.trace=[];c.writes=[];c.mut=0;c.idx=0
    def body(v,a,n,_):c.cover.update(range(a-c.root,a-c.root+n))
    c.v.hook_add(UC_HOOK_CODE,body,begin=c.root,end=c.root+37)
    def draw(v,a,n,_):
        obj=v.reg_read(CX);k=(obj-C)//0x100
        check(0<=k<32 and obj==C+k*0x100 and rd(c,obj)==VT,'actual virtual receiver')
        c.trace.append(k);prior=rd(c,obj+0x70);wr(c,obj+0x70,(prior+3+k)&MASK)
        node=N+0x20*k
        after=rd(c,node+4)
        if after and c.mut==1 and len(c.trace)%3==1:wr(c,node+4,rd(c,after+4))
        if after and c.mut==2 and len(c.trace)==2:wr(c,node+4,0)
        c.trace[-1]=[k,prior,rd(c,node+4)]
        v.reg_write(AX,0xbad10100|k);v.reg_write(DX,0xbaadf00d);v.reg_write(CX,0xdead0000|k)
    c.v.hook_add(UC_HOOK_CODE,draw,begin=DRAW,end=DRAW)
def case(seed,j):
    r=keyed(seed,'card-draw/'+str(j))
    count=j%17
    order=r.sample(range(32),count)
    state=bytearray(r.randbytes(0x9000))
    put(state,0x1000+0x20,N+0x20*order[0]if order else 0)
    put(state,0x8000+0x4c,DRAW)
    for i,k in enumerate(order):
        put(state,0x2000+0x20*k,C+0x100*k);put(state,0x2004+0x20*k,N+0x20*order[i+1]if i+1<count else 0)
        put(state,0x4000+0x100*k,VT)
    control=(j//17)%3
    d=bytearray(state);trace=[];p=get(d,0x1020)
    while p:
        k=(p-N)//0x20
        off=0x4000+0x100*k+0x70;prior=get(d,off);put(d,off,prior+3+k)
        noff=0x2000+0x20*k+4;after=get(d,noff)
        ix=len(trace)+1
        if after and control==1 and ix%3==1:put(d,noff,get(d,after-DATA+4))
        if after and control==2 and ix==2:put(d,noff,0)
        trace.append([k,prior,get(d,noff)]);p=get(d,noff)
    return state,d,trace,control,count
def direct(seed,n,negative=False):
    _,cs=start()
    for c in cs.values():init(c)
    outcomes={m:hashlib.sha256()for m in cs};expect=hashlib.sha256();bad={};paths=Counter()
    for j in range(n):
        before,after,want,mut,count=case(seed,j);paths[str(mut)]+=1;paths['empty'if count==0 else 'nonempty']+=1
        key=(1,bytes(after),want)
        expect.update(repr(key).encode())
        for m,c in cs.items():
            c.write(DATA,before);c.trace=[];c.mut=mut;c.blocks.clear()
            rv=c.call(ROOT,args=(W,),ecx=0x12345678,edx=0xdeadbeef,pop=0,clobber=j)
            got=(rv,c.read(DATA,len(before)),c.trace)
            if got!=key:
                if m=='R':raise ValueError('original disagrees with independent oracle')
                z=bad.setdefault(m,dict(n=0,first=j));z['n']+=1
            outcomes[m].update(repr(got).encode())
            extent=c.img.procs[c.root][0][1] if negative and m!='R' else 38
            check(all(c.root<=a<c.root+extent or a==DRAW for a,k in c.blocks),'unregistered draw endpoint')
    hashes={m:r.hexdigest()for m,r in outcomes.items()};expected=expect.hexdigest()
    blocks={m:dict(body=38,covered=len(c.cover),coverage=sorted(c.cover))for m,c in cs.items()}
    if not negative:check(not bad and set(hashes.values())=={expected}and all(b['coverage']==list(range(38))for b in blocks.values()),'full callback coverage and side effects')
    report=dict(cases=n,expected=expected,hashes=hashes,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=dict(paths),failures=sum(t['n']for t in bad.values()))
    return dict(observations={hex(ROOT):report},summary=dict(roots=1,cases=n,invocations=3*n,failures=sum(t['n']for t in bad.values())),differences={hex(ROOT):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
