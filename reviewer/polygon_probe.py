"""Cross-check each floating point edge handed to the segment predicate, not just the final yes/no.
Parameters are bounded geometry, with explicit control over one/two radii and zero side count."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
import math
STAR_DISK,STAR_CUT,STAR_TEST,DISK,CUT,TEST=ROOTS=(0x4d1cc0,0x4d1e00,0x4d2070,0x4d26a0,0x4d27e0,0x4d2a10)
SIN,COS,SQRT,LINES=0x404450,0x404420,0x405000,0x4d3ae0
def f(v):return single(fbits(v))
PI=f(math.pi);TAU=f(PI*2)
def wrap(a,stats):
    steps=0
    while a>PI and steps<34:a=f(a-TAU);steps+=1
    if not steps:
        while a<-PI and steps<34:a=f(a+TAU);steps+=1
    if steps>=34:stats['limit']+=1
    return a
def left_side(x,y,a,b,c,d):
    first=f(f(x-a)*f(d-y));second=f(f(y-b)*f(x-c))
    return f(first+second)
def cross(x0,y0,x1,y1,x2,y2,x3,y3):
    u=left_side(x0,y0,x1,y1,x2,y2)
    v=left_side(x0,y0,x1,y1,x3,y3)
    if f(u*v)>0:return False
    if u==0. and v==0.:
        if x0>x1:x0,x1=x1,x0;y0,y1=y1,y0
        if x2>x3:x2,x3=x3,x2;y2,y3=y3,y2
        return max(x0,x2)<=min(x1,x3) and y0<=y3 and y2<=y1
    return f(left_side(x2,y2,x3,y3,x0,y0)*left_side(x2,y2,x3,y3,x1,y1))<=0
def bind(c):
    c.v.hook_del(c.hook);c.events=[];c.stray=[]
    def stores(v,k,p,n,value,ctx):
        if not (STACK-65536<=p and p+n<=STACK):c.stray.append((hex(p),n))
    def contact(v,p,n,k):
        sp=v.reg_read(SP)
        if k==LINES:
            args=tuple(v.reg_read(X0+i)&MASK for i in range(4))+struct.unpack('<4I',c.read(sp+4,16))
            c.events.append(('edge',*args))
        elif k in (SIN,COS,SQRT):c.events.append(({SIN:'sin',COS:'cos',SQRT:'root'}[k],v.reg_read(X0)&MASK))
    c.v.hook_add(UC_HOOK_MEM_WRITE,stores)
    for k in (SIN,COS,SQRT,LINES):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,contact,k,begin=p,end=p)
def generate(r,j,a):
    star=a in (STAR_DISK,STAR_CUT,STAR_TEST)
    disk=a in (DISK,STAR_DISK);cut=a in (CUT,STAR_CUT)
    stats=Counter();calls=[]
    n=r.choice([3,4,5,6,7,9,12]);r1=f(r.uniform(1,85));r2=f(r.uniform(.1,r1));angle=f(r.uniform(-9,9))
    cx=f(r.uniform(-80,80));cy=f(r.uniform(-80,80));x=f(cx+r.uniform(-128,128));y=f(cy+r.uniform(-110,110))
    radius=f(r.uniform(0,32));u=f(cx+r.uniform(-60,60));v=f(cy+r.uniform(-60,60))
    if j%23<10:
        cx=0.;cy=0.;u=v=0.;r1=10.;r2=4.;angle=0.;radius=1.;n=5
        x,y=[(0.,0.),(10.,0.),(11.,0.),(.005,0.),(-30.,0.),(.75,1.),(3.,4.),(1.,1.),(-1.,-.5),(0.,-10.)][j%23]
        if j%23==3:radius=0.
    if j%23==10:n=0
    if j%23==11:r1=r2=0.
    if j%23==12:n=1
    if j%23==13:angle=f(1350 if j%2 else -1340)
    if j%23==14:n=2;angle=PI
    if j%23==15:x,y=cx,cy
    if not cut:u,v=cx,cy
    weights=[r1,r2]if star else [r1]
    values=([x,y,radius,cx,cy]if disk else[x,y,u,v,cx,cy]if cut else[x,y,cx,cy])+weights+[angle]
    bits=list(map(fbits,values));args=dict(ecx=n,edx=0x88880000|(j&65535),fp=bits[:4],args=bits[4:],pop=0)
    if disk:
        dx,dy=f(x-cx),f(y-cy)
        if f(f(dx*dx)+f(dy*dy))<=f(radius*radius):
            stats['center_inside_disk']+=1
            return args,1,calls,stats
        dx,dy=f(cx-x),f(cy-y)
        sq=f(f(dx*dx)+f(dy*dy));calls.append(('root',fbits(sq)))
        dist=f(math.sqrt(sq))
        if abs(dist)>=f(.01):dx,dy=f(dx/dist),f(dy/dist)
        x=f(x+f(dx*radius));y=f(y+f(dy*radius))
    if n==0:stats['empty']+=1
    else:stats['nonempty']+=1
    def endpoint(phase,length):
        calls.extend([('sin',fbits(phase)),('cos',fbits(phase))])
        si=f(math.sin(phase));co=f(math.cos(phase))
        return f(f(f(length*co)-f(0.*si))+cx),f(f(f(length*si)+f(0.*co))+cy)
    hit=False
    for z in range(n*len(weights)):
        x1,y1=endpoint(angle,weights[z%len(weights)])
        angle=wrap(f(angle+f(f(TAU/n)/len(weights))),stats)
        x2,y2=endpoint(angle,weights[(z+1)%len(weights)])
        data=(x1,y1,x2,y2,x,y,u,v)
        calls.append(('edge',*map(fbits,data)));stats['edges']+=1
        if cross(*data):hit=True;break
    stats['cut'if hit else'clear']+=1
    return args,int(hit==cut),calls,stats
def run(seed,n):
    plan,cpus=start();issues={};obs={}
    for c in cpus.values():bind(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h);scores={m:hashlib.sha256()for m in cpus};expect=hashlib.sha256();stats=Counter();bad=0;hooks={}
        for m,c in cpus.items():
            p=c.addr[a];length=plan['procedures'][h]['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length-1),length)
        for j in range(n):
            args,ret,events,paths=generate(r,j,a);stats.update(paths)
            wanted=repr((ret,events)).encode();expect.update(wanted)
            for m,c in cpus.items():
                c.events.clear()
                try:result=c.call(a,**args,clobber=j,limit=300000)&255
                except Exception as exc:raise ValueError((m,h,j,str(exc),c.events[:5]))from exc
                raw=repr((result,c.events)).encode();scores[m].update(raw)
                if raw!=wanted or c.stray:
                    bad+=1;offset=next((i for i,(x,y)in enumerate(zip(events,c.events))if x!=y),min(len(events),len(c.events)))
                    issues.setdefault(h,{}).setdefault(m,dict(j=j,at=offset,want=events[offset:offset+1],got=c.events[offset:offset+1],returns=[ret,result],outside=c.stray[:2]));c.stray.clear()
        blocks={}
        for m,c in cpus.items():c.v.hook_del(hooks[m][0]);blocks[m]=c.seen(a,hooks[m][1])
        obs[h]=dict(cases=n,paths=stats,expected=expect.hexdigest(),models=[],failures=bad,hashes={m:q.hexdigest()for m,q in scores.items()},
            blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())),differences=issues,observations=obs)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
