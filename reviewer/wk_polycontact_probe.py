"""Finite rectangle queries. Check calls, incoming geometry, stores and outputs independently."""
import sys, math
sys.path[:0] = ['/judge', '/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
import polygon_probe as geometry

HEX, RING, BOX = ROOTS = (0x4219b0, 0x428160, 0x4d22d0)
EDGE, INSIDE, TURN = 0x4d27e0, 0x4d2a10, 0x4d50d0
BASE, QUERY, SIZE = DATA + 0x480, 0x170, 0x200
f, PI, TAU = geometry.f, geometry.PI, geometry.TAU


def wrap(angle):
    return geometry.wrap(angle,Counter())


def point(b,k):
    return single(get(b,k)),single(get(b,k+4))


def vector(b,k,x,y):
    put(b,k,fbits(x)); put(b,k+4,fbits(y))


def next_float(x,side):
    if not side:
        return x
    if not x:
        return single(1 if side > 0 else 0x80000001)
    return single(fbits(x) + (side if x > 0 else -side))


def fixture(r,h,j):
    b=bytearray(r.randbytes(SIZE))
    phase=f(r.uniform(-8.,8.))
    radius=f(r.uniform(1.,255.))
    x,y=f(r.uniform(-128.,128.)),f(r.uniform(-128.,128.))
    width,height=f(r.uniform(.25,80.)),f(r.uniform(.25,64.))
    heading=f(r.uniform(-PI,PI))
    cx,cy=f(r.uniform(-120.,120.)),f(r.uniform(-120.,120.))
    n=(3,4,5,6,7,8,12)[j%7]
    if h==HEX:n=6
    if h==RING:n=8
    if j%4!=3:
        cx=cy=0.
        phase=f([0.,-0.,PI,-PI,PI/2.,-PI/2.,5.,-4.,1340.,-1340.,2.*PI][(j//4)%11])
        heading=f([0.,-0.,PI/4.,PI/2.,-PI/4.,-PI][(j//7)%6])
        width=f([0.,1.,2.,12.,64.,128.,20.][(j//3)%7])
        height=f([0.,2.,32.,27.,16.][(j//13)%5])
        radius=f([1.,32.,128.,64.,200.,256.,16.][(j//5)%7])
        dist=radius
        if h==RING:dist=f(128.+(1 if (j//13)%2 else -1)*f(radius*.5))
        direction=wrap(f(phase+(f(PI/8.) if h==RING else f(-PI/2.) if h==HEX else 0.)))
        if j%4==0:
            d=next_float(dist,((j//4)%3)-1)
            x,y=f(d*math.cos(direction)),f(d*math.sin(direction))
        elif j%4==1:
            x,y=[(0.,0.),(0.,dist),(-dist,0.),(width*.5,0.),(0.,height*.5),(dist,dist),(440.,270.)][(j//4)%7]
        else:
            x,y=f(r.uniform(.35,1.9)*dist),f(r.uniform(-.65,.65)*dist)
    vector(b,0x18,cx,cy); vector(b,QUERY,x,y)
    put(b,0x9c,fbits(radius))
    # Use distinct angles. Equal values in both fields would hide a swapped offset.
    vector(b,0xa4,phase if h!=RING else f(phase+.8125),phase if h==RING else f(phase-.5625))
    put(b,0x120,n); vector(b,0x124,width,height);put(b,0x12c,fbits(heading))
    return bytes(b)


def pack(values):
    return tuple(fbits(v)for v in values)


def input_data(h,b):
    x,y=point(b,QUERY);cx,cy=point(b,0x18);w,ht=point(b,0x124)
    turn=single(get(b,0x12c));radius=single(get(b,0x9c))
    a,s=point(b,0xa4)
    angle=wrap(f(s+f(PI/8.))) if h==RING else wrap(f(a-f(PI/2.))) if h==HEX else a
    return x,y,w,ht,turn,cx,cy,get(b,0x120),radius,angle


def simulate(h,b,stats):
    x,y,w,ht,heading,cx,cy,sides,radius,angle=input_data(h,b)
    events=[]
    count=8 if h==RING else 6 if h==HEX else sides
    def vertex(d,r):
        si=f(math.sin(d));co=f(math.cos(d))
        return f(f(f(co*r)-f(si*0.))+cx),f(f(f(si*r)+f(co*0.))+cy)
    def test(p,q,r,inside):
        label=INSIDE if inside else EDGE
        coords=(*p,cx,cy,r,angle) if inside else (*p,*q,cx,cy,r,angle)
        events.append((label,count,pack(coords)))
        d=angle
        for _ in range(count):
            p0=vertex(d,r)
            d=wrap(f(d+f(TAU/count)))
            p1=vertex(d,r)
            if geometry.cross(*p0,*p1,*p,*q):
                return not inside
        return inside
    def rect(r):
        stats['boxes']+=1
        events.append((BOX,count,pack((x,y,w,ht,heading,cx,cy,r,angle))))
        if f(w*.5)>abs(f(cx-x)) and f(ht*.5)>abs(f(cy-y)):
            stats['quick']+=1
            return True
        if test((x,y),(cx,cy),r,True):
            stats['inside']+=1
            return True
        vertices=[(f(sx*w/2.),f(sy*ht/2.))for sx,sy in ((-1,-1),(-1,1),(1,1),(1,-1))]
        if heading!=0.:
            events.append((TURN,fbits(heading),pack([v for ax,ay in vertices for v in (ax,ay,0.)])))
            co,si=f(math.cos(heading)),f(math.sin(heading))
            vertices=[(f(f(co*u)-f(si*v)),f(f(co*v)+f(si*u)))for u,v in vertices]
            stats['turn']+=1
        vertices=[(f(u+x),f(v+y))for u,v in vertices]
        for j in range(4):
            if test(vertices[j],vertices[(j+1)%4],r,False):
                stats['edge'+str(j)]+=1
                return True
        return False
    if h==RING:
        outer=rect(f(128.+f(radius*.5)))
        inner=outer and rect(f(128.-f(radius*.5)))
        stats['inner'if inner else 'ring'if outer else 'outside']+=1
        value=outer and not inner
    else:value=rect(radius)
    stats['hit'if value else'miss']+=1
    return int(value),tuple(events)


def attach(c,h,plan):
    c.v.hook_del(c.hook)
    c.events=[];c.writes=[]
    def event(v,p,n,k):
        ptr=v.reg_read(SP)
        if k==TURN:
            loc=v.reg_read(CX)
            check(loc==v.reg_read(DX) and STACK-65536<=loc<STACK-47,'corner array')
            c.events.append((k,v.reg_read(X0+2)&MASK,struct.unpack('<12I',c.read(loc,48))))
        else:
            stack={BOX:5,INSIDE:2,EDGE:4}[k]
            args=tuple(v.reg_read(X0+i)&MASK for i in range(4))+struct.unpack('<%dI'%stack,c.read(ptr+4,stack*4))
            c.events.append((k,v.reg_read(CX),args))
    def watch(v,k,p,n,z,_):
        if not STACK-65536<=p or p+n>STACK:
            c.writes.append((p,n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,watch)
    for k in (BOX,INSIDE,TURN,EDGE):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,event,k,begin=p,end=p)
    if h:
        a=c.addr[h]
        c.length=plan['procedures'][hex(h)]['length']if c.mode=='R'else c.img.procs[a][0][1]
        c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=a,end=a+c.length-1)


def operation(c,h,b):
    c.write(BASE,b)
    c.events.clear();c.writes.clear()
    x,y,w,ht,heading,cx,cy,sides,r,angle=input_data(h,b)
    if h==BOX:
        ret=c.call(h,ecx=sides,fp=pack((x,y,w,ht)),args=pack((heading,cx,cy,r,angle)),pop=0,limit=700000)&255
    else:
        ret=c.call(h,ecx=BASE,args=(BASE+QUERY,*pack((heading,ht,w))),limit=700000)
    check(not c.writes and c.read(BASE,SIZE)==b,'unexpected state mutation')
    return ret,tuple(c.events)


def direct(seed,n):
    rows={};bad={}
    for h in ROOTS:
        plan,cs=start()
        for c in cs.values():attach(c,h,plan)
        key=hex(h);r=keyed(seed,'aura-contact-'+key)
        stats=Counter();truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
        for j in range(n):
            b=fixture(r,h,j);want=simulate(h,b,stats);truth.update(repr(want).encode())
            for m,c in cs.items():
                got=operation(c,h,b);hashes[m].update(repr(got).encode())
                if got!=want:
                    i=next((i for i,(a,t)in enumerate(zip(got[1],want[1]))if a!=t),min(len(got[1]),len(want[1])))
                    z=bad.setdefault(key,{}).setdefault(m,dict(n=0,j=j,answer=[want[0],got[0]],index=i,expected=want[1][i:i+1],got=got[1][i:i+1]))
                    z['n']+=1
        blocks={m:c.seen(h,c.length)for m,c in cs.items()}
        rows[key]=dict(cases=n,paths=stats,failures=sum(q['n']for q in bad.get(key,{}).values()),
            models=[],hashes={m:v.hexdigest()for m,v in hashes.items()},expected=truth.hexdigest(),
            blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=rows,differences=bad,summary=dict(roots=3,cases=n*3,invocations=n*9,
             failures=sum(t['failures']for t in rows.values())))


def containment(seed,n):
    # Run the same scalar oracle and all edge events as the frozen polygon driver.
    plan,cs=start()
    h=INSIDE;key=hex(h);stats=Counter();r=keyed(seed,key)
    hashes={m:hashlib.sha256()for m in cs};truth=hashlib.sha256()
    for m,c in cs.items():
        geometry.bind(c)
        p=c.addr[h]
        c.length=plan['procedures'][key]['length']if m=='R'else c.img.procs[p][0][1]
        c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.length-1)
    for j in range(n):
        args,expected,calls,paths=geometry.generate(r,j,h)
        stats.update(paths)
        want=repr((expected,calls)).encode()
        truth.update(want)
        for m,c in cs.items():
            c.events.clear()
            ans=c.call(h,**args,clobber=j,limit=300000)&255
            found=repr((ans,c.events)).encode()
            check(want==found and not c.stray,'containment evidence '+m+' '+str(j))
            hashes[m].update(found)
    blocks={m:c.seen(h,c.length)for m,c in cs.items()}
    return dict(cases=n,paths=stats,expected=truth.hexdigest(),models=[],failures=0,
        hashes={m:z.hexdigest()for m,z in hashes.items()},blocks=blocks,
        same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])


if __name__=='__main__':
    print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
