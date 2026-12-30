"""Exercise CPUHit's eighteen-way forecast without binding the returned bit field
or the hazard records to the retail run. Model the square-sum threshold and rotated rectangles.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_cpu_threat_probe import *
SAMPLE=0x4f8f60
SIDE=DATA+0x80
PLAYER=DATA+0x500
OUTPUT=DATA+0x3104
SIN,COS=0x404450,0x404420
def fixture(r,j):
    n=j%5;rows=bytearray(r.randbytes(60*5));ctx=bytearray(r.randbytes(72))
    x=r.choice([-145.,-140.,0.,139.75,146.,f(r.uniform(-136,136))])
    y=r.choice([12.,32.,429.,432.,449.,f(r.uniform(40,420))])
    radius=r.choice([1.,1.5,2.,4.,10.,20.,f(r.uniform(.125,8))])
    normal=r.choice([144,320,512,768]);slow=r.choice([60,108,192,360])
    speeds=(normal,slow,round(normal/math.sqrt(2)),round(slow/math.sqrt(2)))
    struct.pack_into('<Ifff',ctx,0,n,x,y,f(r.uniform(-20,20)))
    put(ctx,68,SIDE)
    for i in range(n):
        mode=(j//5+i)%10
        u,v=f(r.uniform(-36,36)),f(r.uniform(-36,36));r0=f(r.uniform(0,26));theta=f(r.uniform(-PI,PI))
        w,h=f(r.uniform(0,52)),f(r.uniform(0,52))
        if mode==0:
            u,v,r0=0.,0.,160.
        if mode==1:
            u,v,w,h,theta=0.,0.,160.,120.,0.
        if mode==2:
            x,y,radius=0.,100.,4.;u,v,r0=5.,0.,3.
            struct.pack_into('<ff',ctx,4,x,y)
        if mode==3:
            x,y,radius=0.,100.,5.;u,v,w,h,theta=7.,8.,8.,8.,0.
            struct.pack_into('<ff',ctx,4,x,y)
        if mode==4:u,v,r0=250.,0.,20.
        struct.pack_into('<ff',rows,i*60,f(x+u),f(y+v))
        struct.pack_into('<fff',rows,i*60+24,w,h,r0)
        put(rows,i*60+40,fbits(theta));put(rows,i*60+56,(r.getrandbits(32)&~1)|int(mode%2==0))
    return bytes(rows),bytes(ctx),speeds,radius
def predict(rows,ctx,speeds,radius):
    n,x,y=struct.unpack_from('<Iff',ctx)
    offsets=((0,0),(0,-1),(0,1),(-1,0),(1,0),(-1,-1),(1,-1),(-1,1),(1,1))
    points=[];stats=Counter();mask=0;values=[0];trig=[]
    for focused in (0,1):
        for k,(sx,sy) in enumerate(offsets):
            speed=f(speeds[focused+2*int(k>=5)]/128.)
            px=f(x+sx*speed);py=f(y+sy*speed)
            if px< -140:stats['left']+=1
            if px>140:stats['right']+=1
            if py<32:stats['top']+=1
            if py>432:stats['bottom']+=1
            points.append((min(140.,max(-140.,px)),min(432.,max(32.,py))))
    for k in range(n):
        a=k*60;cx,cy=struct.unpack_from('<ff',rows,a)
        w,h,r0=struct.unpack_from('<fff',rows,a+24);angle=single(get(rows,a+40));circle=get(rows,a+56)&1
        for j,(px,py)in enumerate(points):
            u,v=f(px-cx),f(py-cy)
            if circle:
                d=f(sq(u)+sq(v));bound=f(sq(r0)+sq(radius));hit=d<bound
                if d==bound:stats['circle_limit']+=1
                if hit:stats['circle']+=1
            else:
                u,v=turn(u,v,-angle);trig.extend(((SIN,fbits(-angle)),(COS,fbits(-angle))))
                dx,dy=f(abs(u)-f(w/2)),f(abs(v)-f(h/2))
                if dx<=radius and dy<=0:hit=True;stats['edge_x']+=1
                elif dx<=0 and dy<=radius:hit=True;stats['edge_y']+=1
                else:
                    d=f(sq(dx)+sq(dy));hit=d<sq(radius)
                    if d==sq(radius):stats['corner_limit']+=1
                    if hit:stats['corner']+=1
            if hit:
                if mask&(1<<j):stats['repeat']+=1
                mask|=1<<j;values.append(mask)
    stats['empty'if mask==0 else'full'if mask==0x3ffff else'partial']+=1
    return (OUTPUT,mask,tuple(values),tuple(trig)),stats
def prepare_look(c,plan):
    init(c,plan);c.valid_writes={OUTPUT};c.motion=[]
    def trig(v,p,n,k):c.motion.append((k,v.reg_read(X0)&MASK))
    for k in (SIN,COS):
        a=c.addr[k];c.v.hook_add(UC_HOOK_CODE,trig,k,begin=a,end=a)
    c.v.mem_protect(OBJECT,LARGE,UC_PROT_READ)
def project(c,rows,ctx,speeds,radius,j):
    c.trace.clear();c.motion.clear();c.v.mem_write(FIRST,rows);c.v.mem_write(COUNT,ctx)
    c.write(SIDE+4,word(PLAYER));c.write(PLAYER+0x20e4,struct.pack('<4i',*speeds))
    c.write(OUTPUT-4,word(0x6710ff11)+word(0x34)+word(0x89ffff11))
    result=c.call(SAMPLE,ecx=HOST,args=(OUTPUT,),fp=(MASK,0x88888888,fbits(radius)),clobber=j,limit=200000)
    check(not c.outside and all(k=='pause'and a==OUTPUT for k,a,u in c.trace),'forecast writes')
    check(c.read(OUTPUT-4,4)==word(0x6710ff11)and c.read(OUTPUT+4,4)==word(0x89ffff11),'output bound')
    return result,get(c.read(OUTPUT,4)),tuple(u for k,a,u in c.trace),tuple(c.motion)
def sample(seed,n):
    plan,cpus=start();h=hex(SAMPLE);row=plan['procedures'][h];hooks={};stats=Counter()
    for m,c in cpus.items():prepare_look(c,plan);hooks[m]=track(c,row,SAMPLE)
    digests={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256()
    counts=Counter();bad={};r=keyed(seed,h)
    for j in range(n):
        frame=fixture(r,j);want,events=predict(*frame);stats.update(events)
        expected.update(repr(want).encode())
        for m,c in cpus.items():
            got=project(c,*frame,j);digests[m].update(repr(got).encode())
            if got!=want:
                counts[m]+=1
                if m not in bad:bad[m]=dict(index=j,mask=[want[1],got[1]],calls=[len(want[3]),len(got[3])],stores=[want[2][:12],got[2][:12]])
    for m in bad:bad[m]['count']=counts[m]
    blocks={m:endtrack(c,SAMPLE,*hooks[m])for m,c in cpus.items()}
    if n>=128:check(all(stats[k]for k in ('left','right','top','bottom','empty','full','partial','circle_limit','circle','edge_x','edge_y','corner','corner_limit','repeat')),'incomplete clamp or geometry coverage')
    result=dict(cases=n,failures=sum(counts.values()),paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
        expected=expected.hexdigest(),hashes={m:z.hexdigest()for m,z in digests.items()},models=[])
    return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=result['failures']),observations={h:result},differences={h:bad}if bad else {})
if __name__=='__main__':print(json.dumps(sample(sys.argv[1],int(sys.argv[2]))))
