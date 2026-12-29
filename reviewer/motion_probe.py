"""Numerical motion validation. Exact binary32 results, including the copy threshold and signed zeros.
No x87/SSE routine or called method is replaced in any image."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
import math
READ,WRITE,DOT,CROSS,NORMAL,MAGNITUDE,ANGLE,SQUARE,NEAR=ROOTS=(0x40dd00,0x40dd20,0x40dd40,0x40dd60,0x40dd80,0x40ddf0,0x40e010,0x4073b0,0x4ee950)
ROOT,THETA,ZERO,DIFF=0x405000,0x407490,0x402780,0x403b00
BASE=DATA+0x200
SLOTS=0x100
DEPTH=2001
FIRST=32
SECOND=80
def f(v):return single(fbits(v))
def initialize(c):
    c.v.hook_del(c.hook);c.outside=[];c.events=[]
    def stores(v,k,p,n,value,ctx):
        if STACK-65536<=p and p+n<=STACK:return
        if not(BASE+c.write_start<=p and p+n<=BASE+c.write_end):c.outside.append((hex(p),n))
    def primitive(v,p,n,k):
        if k==ROOT:c.events.append(('root',v.reg_read(X0)&MASK))
        elif k==THETA:c.events.append(('heading',v.reg_read(X0)&MASK,v.reg_read(X0+1)&MASK))
        elif k==DIFF:c.events.append(('subtract',))
        elif k==ZERO:c.events.append(('zero',))
        elif k==SQUARE and c.test==NEAR:c.events.append(('length2',))
    c.v.hook_add(UC_HOOK_MEM_WRITE,stores)
    for k in (ROOT,THETA,ZERO,DIFF,SQUARE):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,primitive,k,begin=p,end=p)
def case(r,j,a,src):
    d=bytearray(src if a in (READ,WRITE)else src[:160])
    pos=BASE+FIRST;other=BASE+SECOND;args=dict(ecx=pos,edx=other)
    trace=[];ret=None;writable=(0,0);mark=''
    if a in (READ,WRITE):
        k=[0,2000,1,1999,r.randrange(DEPTH)][j%5];off=SLOTS+4*k
        val=r.getrandbits(32)
        put(d,off,val);after=d.copy()
        args['ecx']=BASE+SLOTS-0x813768
        if a==READ:
            dest=off if j%4==0 else FIRST;ret=BASE+dest
            put(after,dest,val);args['args']=(ret,k);writable=(dest,dest+4)
        else:
            new=val^r.getrandbits(32)if j%3 else val
            put(after,off,new);args['args']=(k,new);writable=(off,off+4)
        mark='edge'if k in (0,2000)else'interior'
    else:
        choices=[(0.,0.),(-0.,0.),(0.,-0.),(-0.,-0.),(3.,4.),(-3.,4.),(1.,1.),(-2.,-3.),
           (0.,.01),(.01,0.),(single(fbits(.01)-1),0.),(0.,single(fbits(.01)+1)),(.006,.008)]
        if j%35<len(choices):
            x,y=(0.,0.);u,v=choices[j%35]
            if a in (MAGNITUDE,SQUARE):x,y=u,v
        else:
            x,y,u,v=[r.uniform(-1200,1200) for _ in range(4)]
        x,y,u,v=map(f,(x,y,u,v))
        if a==NORMAL and j%4==0:
            pos=other;args['ecx']=pos
        if a==NEAR and j%3==0:x,y=0.,0.;u,v=3.,4.
        for q,n in [(FIRST,x),(FIRST+4,y),(SECOND,u),(SECOND+4,v),(FIRST+8,r.uniform(-500,500)),(SECOND+8,r.uniform(-500,500))]:put(d,q,fbits(n))
        after=d.copy()
        def norm(dx,dy):return f(f(dx*dx)+f(dy*dy))
        if a==DOT:ret=fbits(f(x*u)+f(y*v))
        elif a==CROSS:ret=fbits(f(x*v)-f(y*u))
        elif a==SQUARE:ret=fbits(norm(x,y))
        elif a==MAGNITUDE:
            t=norm(x,y);trace.append(('root',fbits(t)));ret=fbits(math.sqrt(t))
        elif a==NORMAL:
            t=norm(u,v);trace.append(('root',fbits(t)));length=f(math.sqrt(t))
            left=pos-BASE;writable=(left,left+8)
            if abs(length)<f(.01):dx,dy=u,v;mark='copy'
            else:dx,dy=f(u/length),f(v/length);mark='threshold'if length==f(.01)else'normalized'
            put(after,left,fbits(dx));put(after,left+4,fbits(dy))
            if pos==other:mark+='_in_place'
        elif a==ANGLE:
            dx,dy=f(u-x),f(v-y);ret=fbits(math.atan2(dy,dx))
            trace.append(('heading',fbits(dy),fbits(dx)))
        elif a==NEAR:
            radius=5. if j%3==0 else f(r.uniform(-1200,1200))
            t=norm(f(x-u),f(y-v))
            ret=int(t<=f(radius*radius));args=dict(args=(pos,other,fbits(radius)),pop=0)
            trace=[('zero',),('subtract',),('length2',)]
            mark='equal'if t==f(radius*radius)else'within'if ret else'outside'
        if not mark:mark='zero'if ret is not None and ret&0x7fffffff==0 else'finite'
    return bytes(d),bytes(after),args,ret,trace,mark,writable
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():initialize(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SLOTS+4*DEPTH+32);bad=0;stats=Counter()
        scores={m:hashlib.sha256()for m in cpus};expect=hashlib.sha256();hooks={}
        for m,c in cpus.items():
            p=c.addr[a];c.test=a;length=plan['procedures'][h]['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length-1),length)
        for j in range(n):
            before,after,args,ret,events,kind,bounds=case(r,j,a,src)
            stats[kind]+=1;expected=after+repr((ret,events)).encode();expect.update(expected)
            for m,c in cpus.items():
                c.trace=[];c.events.clear();c.write_start,c.write_end=bounds
                c.write(BASE,before)
                try:value=c.call(a,**args,clobber=j,limit=150000)
                except Exception as exc:raise ValueError(str((h,j,m,str(exc),c.events[:6])))from exc
                if ret is None:value=None
                elif a not in (NEAR,READ):value=c.v.reg_read(X0)&MASK
                data=c.read(BASE,len(after));raw=data+repr((value,c.events)).encode();scores[m].update(raw)
                if raw!=expected or c.outside:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,category=kind,returns=[ret,value],byte=mismatch(after,data),
                        events=events,seen=c.events.copy(),outside=c.outside[:3]));c.outside.clear()
        marks={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m][0]);marks[m]=c.seen(a,hooks[m][1])
        obs[h]=dict(cases=n,paths=stats,failures=bad,models=[],expected=expect.hexdigest(),hashes={m:q.hexdigest()for m,q in scores.items()},
            blocks=marks,same_observed_blocks=marks['R']==marks['A']==marks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
