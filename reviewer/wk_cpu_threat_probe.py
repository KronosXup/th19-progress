"""Direct CPUHit hazard selection. Check the selected record, every projected point, writes,
argument order, all branch blocks and the actual math callees. No result is copied from one image to another.
"""
import sys,math
sys.path[:0]=['/judge','/libpy']
from nav_probe import *
THREAT=0x4f9530
NEAREST,RAY,HEADING,ABS=0x4d3580,0x4d3720,0x407490,0x47a640
FIRST=HOST+4
COUNT=POSITION-4
EDGE=12
PI=f(math.pi)
HALF=f(PI/2)
SIX=f(PI/6)
def sq(v):return f(v*v)
def turn(x,y,theta):
    s=f(math.sin(theta));c=f(math.cos(theta))
    return f(f(x*c)-f(y*s)),f(f(y*c)+f(x*s))
def angle(rel,theta):
    v=f(rel-theta)
    if v>PI:return f(rel-f(theta+f(2*PI)))
    if v<-PI:return f(rel-f(theta-f(2*PI)))
    return v
def episode(r,j):
    rows=bytearray(r.randbytes(EDGE*60+48));ctx=bytearray(r.randbytes(80))
    n=j%(EDGE+1);px,py=f(r.randrange(-140,141)),f(r.randrange(32,433))
    struct.pack_into('<Ifff',ctx,0,n,px,py,f(r.randrange(-3,4)))
    for k in range(n):
        t=(j//(EDGE+1)+k)%25
        laser=t>=15
        size,radius,thickness,wt=map(f,(r.uniform(18,126),r.uniform(0,12),r.uniform(0,16),r.choice([0.,0.5,1.,2.])))
        u,v=f(r.uniform(-152,152)),f(r.uniform(-152,152))
        rot=f(r.uniform(-PI,PI));direction=f(r.uniform(-PI,PI))
        if t<11:
            u,v,wt=0.,0.,0.
            u=(32.,32.,33.,64.,64.,64.,66.,127.,128.,129.,-96.)[t]
            direction=(0.,HALF,SIX,0.,0.2,0.49,0.1,-0.01,0.,0.,f(-PI+.02))[t]
            radius=0.
        if t==11:u,v,direction=-12.,1.,-3.1
        if t==12:u,v,direction=-12.,-1.,3.1
        if 15<=t<=18:
            u,v=[(4.,32.),(64.,0.),(65.,0.),(5.,33.)][t-15]
            size,rot,wt=64.,0.,0.
        x,y,z=f(px-u),f(py-v),f(r.uniform(-4,4))
        row=60*k
        struct.pack_into('<fff',rows,row,x,y,z)
        struct.pack_into('<ffffff',rows,row+24,size,thickness,radius,direction,rot,wt)
        put(rows,row+56,(r.getrandbits(32)&~4)|(4 if laser else 0))
    return bytes(rows),bytes(ctx)
def expect(rows,ctx):
    n,px,py,pz=struct.unpack_from('<Ifff',ctx);out=bytearray(rows);winner=0;best=HALF
    stats=Counter();calls=[];writes=[]
    if not n:stats['empty']+=1
    for k in range(n):
        at=60*k;address=FIRST+at
        x,y,z=struct.unpack_from('<fff',rows,at)
        width,depth,r,bearing,rotation,weight=struct.unpack_from('<ffffff',rows,at+24)
        dx,dy=f(px-x),f(py-y)
        if get(rows,at+56)&4:
            calls.append(('segment',address,fbits(width),fbits(rotation),POSITION))
            u,v=turn(dx,dy,-rotation);h=f(width*.5);offset=max(-h,min(h,u))
            span=f(math.sqrt(f(sq(f(offset-u))+sq(f(0.-v)))))
            qx,qy=turn(offset,0.,rotation)
            point=(f(qx+x),f(qy+y),f(z+0.))
            d=f(sq(span)-f(sq(depth)*weight))
            if d>1024.:stats['beam_miss']+=1;continue
            stats['beam_end'if abs(u)>=h else'beam_inside']+=1
        else:
            d=f(f(sq(dx)+sq(dy))-f(sq(r)*weight))
            if d>=16384.:stats['far']+=1;continue
            point=(x,y,z)
            calls.append(('angle',fbits(dy),fbits(dx)))
            direction=f(math.atan2(dy,dx));diff=angle(bearing,direction)
            if f(bearing-direction)>PI:stats['wrap_upper']+=1
            if f(bearing-direction)<-PI:stats['wrap_lower']+=1
            calls.append(('abs',fbits(diff)))
            if d<=1024.:
                if abs(diff)>=HALF:stats['behind']+=1;continue
                stats['near']+=1
            else:
                if abs(diff)>=SIX:stats['outside_cone']+=1;continue
                padding=f(r+16.)
                calls.append(('ray',address,fbits(bearing),POSITION,fbits(padding)))
                u,v=turn(dx,dy,-bearing)
                if abs(v)>padding or u<-padding or (u<0 and f(sq(u)+sq(v))>sq(padding)):
                    stats['outside_radius']+=1;continue
                calls.append(('abs',fbits(diff)))
                if abs(diff)>=best:stats['inferior']+=1;continue
                calls.append(('abs',fbits(diff)))
                best=abs(diff);stats['aimed']+=1
        if d==1024.:stats['threshold']+=1
        if winner:stats['replaced']+=1
        winner=address
        value=struct.pack('<fff',*point)
        out[at+12:at+24]=value
        writes.extend(((at+12,8,value[:8].hex()),(at+20,4,value[8:].hex())))
    if not winner:stats['no_target']+=1
    return (winner,bytes(out),tuple(calls),tuple(writes)),stats
def attach(c,plan):
    init(c,plan);c.effects=[]
    def call(v,p,n,k):
        sp=v.reg_read(SP)
        if k==NEAREST:
            check(STACK-65536<=get(c.read(sp+4,4))<=STACK-12,'projected point storage')
            c.trace.append(('segment',v.reg_read(CX),v.reg_read(X0+1)&MASK,v.reg_read(X0+2)&MASK,v.reg_read(DX)))
        elif k==RAY:
            a,b,d=struct.unpack('<3I',c.read(sp+4,12))
            check(all(STACK-65536<=v.reg_read(t)<=STACK-4 for t in (CX,DX)) and v.reg_read(CX)!=v.reg_read(DX),'ray limit storage')
            c.trace.append(('ray',a,v.reg_read(X0+3)&MASK,b,d))
        elif k==HEADING:c.trace.append(('angle',v.reg_read(X0)&MASK,v.reg_read(X0+1)&MASK))
        else:c.trace.append(('abs',fbits(struct.unpack('<d',c.read(sp+4,8))[0])))
    for k in (NEAREST,RAY,HEADING,ABS):
        a=c.addr[k];c.v.hook_add(UC_HOOK_CODE,call,k,begin=a,end=a)
    def write(v,kind,p,n,x,ctx):
        if STACK-65536<=p and p+n<=STACK:return
        check(FIRST<=p and p+n<=FIRST+EDGE*60,'non-tracking write')
        c.effects.append((p-FIRST,n,(x&((1<<(8*n))-1)).to_bytes(n,'little').hex()))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
def invoke(c,rows,ctx,j):
    c.trace.clear();c.effects.clear()
    c.v.mem_write(FIRST,rows);c.v.mem_write(COUNT,ctx)
    value=c.call(THREAT,ecx=HOST,clobber=j,limit=90000)
    check(not c.outside and c.read(COUNT,len(ctx))==ctx,'other state changed')
    return value,c.read(FIRST,len(rows)),tuple(c.trace),tuple(c.effects)
def detail(want,got):
    d={}
    if want[0]!=got[0]:d['return']=[want[0],got[0]]
    if want[1]!=got[1]:d['record']=mismatch(want[1],got[1])
    for i,label in [(2,'calls'),(3,'writes')]:
        a,b=want[i],got[i]
        if a!=b:
            at=next((j for j in range(min(len(a),len(b)))if a[j]!=b[j]),min(len(a),len(b)))
            d[label]=[at,len(a),len(b),a[at:at+1],b[at:at+1]]
    return d
def probe(seed,n):
    plan,cpus=start();h=hex(THREAT);row=plan['procedures'][h];hooks={};stats=Counter()
    for m,c in cpus.items():
        attach(c,plan);hooks[m]=track(c,row,THREAT)
    hashes={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256()
    counts=Counter();bad={};r=keyed(seed,h)
    for j in range(n):
        rows,ctx=episode(r,j);want,events=expect(rows,ctx);stats.update(events)
        expected.update(repr(want).encode())
        for m,c in cpus.items():
            got=invoke(c,rows,ctx,j);hashes[m].update(repr(got).encode())
            if got!=want:
                counts[m]+=1
                if m not in bad:bad[m]=dict(index=j,delta=detail(want,got))
    for m in bad:bad[m]['count']=counts[m]
    blocks={m:endtrack(c,THREAT,*hooks[m])for m,c in cpus.items()}
    if n>=512:
        check(all(stats[k]for k in ('empty','beam_miss','beam_inside','beam_end','outside_cone','outside_radius','threshold','aimed','behind','near','far','inferior','replaced','wrap_upper','wrap_lower','no_target')),'missing geometry cases')
    result=dict(cases=n,failures=sum(counts.values()),paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
        expected=expected.hexdigest(),hashes={m:z.hexdigest()for m,z in hashes.items()},models=[])
    return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=result['failures']),observations={h:result},differences={h:bad}if bad else {})
if __name__=='__main__':print(json.dumps(probe(sys.argv[1],int(sys.argv[2]))))
