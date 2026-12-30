"""Independent single-precision queries for six character slots and three finite intersection paths."""
import sys, math
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
import polygon_probe as geo

BOX, OVAL_BOX, OVAL_DISC = 0x4d2c30,0x4d3c50,0x4d4020
CORNERS,TURN,CROSS=0x4d46d0,0x4d5290,0x4d3ae0
RAN,FLAT,COLUMN=0x419620,0x41e180,0x417a60
CIRCLE,SHORT,LONG=0x41a830,0x41a8a0,0x423970
ACTORS=(RAN,FLAT,COLUMN,CIRCLE,SHORT,LONG)
GEOM=(BOX,OVAL_BOX,OVAL_DISC)
OWNER=DATA+0x3100
POINT=OWNER+0x160
SIZE=0x190
PI=geo.PI
def f(t):return single(fbits(t))
def product(a,b):return f(a*b)
def sq(a):return product(a,a)
def pair(b,i):return single(get(b,i)),single(get(b,i+4))
def setpair(b,i,x,y):put(b,i,fbits(x));put(b,i+4,fbits(y))
def bits(*xyz):return tuple(fbits(t)for t in xyz)
def turn(x,y,theta):
    s,c=f(math.sin(theta)),f(math.cos(theta))
    return f(product(c,x)-product(s,y)), f(product(c,y)+product(s,x))
def offset(v,which):
    if which==0:return v
    if v==0:return single(1 if which>0 else 0x80000001)
    return single(fbits(v)+(which if v>0 else -which))

def rectangle(values,events,paths):
    x,y,w,h,d,u,v,p,q,a=values
    events.append((BOX,bits(*values)))
    def length(z,t):return f(math.sqrt(f(sq(z)+sq(t))))
    if length(f(x-u),f(y-v))>=f(length(f(w/2),f(h/2))+length(f(p/2),f(q/2))):
        paths['separated']+=1
        return 0
    def vertices(t,corners):
        if t==0.:
            return corners
        events.append((TURN,fbits(t),tuple(bits(*pt)for pt in corners)))
        paths['turned']+=1
        return [turn(*pt,t)for pt in corners]
    def outline(cx,cy,width,height,angle):
        local=[(f(i*width/2),f(j*height/2))for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]]
        return [(f(cx+r),f(cy+s))for r,s in vertices(angle,local)]
    def inside(cx,cy,width,height,angle,pts):
        events.append((CORNERS,bits(cx,cy,width,height,angle),tuple(bits(*pt)for pt in pts)))
        rel=[(f(k-cx),f(l-cy))for k,l in pts]
        return any(abs(r)<=f(width/2) and abs(s)<=f(height/2)for r,s in vertices(-angle,rel))
    first=outline(x,y,w,h,d);second=outline(u,v,p,q,a)
    if inside(x,y,w,h,d,second):paths['first']+=1;return 1
    if inside(u,v,p,q,a,first):paths['second']+=1;return 1
    for i in range(4):
        for j in range(4):
            args=(*first[i],*first[(i+1)%4],*second[j],*second[(j+1)%4])
            events.append((CROSS,bits(*args)))
            if geo.cross(*args):paths['cross']+=1;return 1
    paths['none']+=1
    return 0


def ellipse_inside(x,y,a,b):
    return f(f(sq(x)/sq(a))+f(sq(y)/sq(b)))<=1.


def oval(kind,values,events,paths):
    events.append((kind,bits(*values)))
    if kind==OVAL_BOX:
        x,y,w,h,d,cx,cy,a,b,theta=values
    else:
        x,y,r,cx,cy,a,b,theta=values
    px,py=turn(f(x-cx),f(y-cy),-theta)
    largest=max(a,b)
    if kind==OVAL_DISC:
        if r<min(a,b) and ellipse_inside(px,py,f(a-r),f(b-r)):
            paths['interior']+=1;return 1
        if r>largest and sq(f(r-largest))>=f(sq(px)+sq(py)):
            paths['encloses']+=1;return 1
        if r<1. or largest<1.:
            paths['small']+=1;return 0
        d=-PI
        contour=r>largest
        if not contour:paths['circle_sample']+=1
    else:
        rw,rh=turn(w,h,geo.wrap(f(d-theta),Counter()))
        extent=max(w,h)
        if extent<=largest:
            paths['grid']+=1
            count=max(3,int(extent/8))
            dy=f(-rh/2)
            for _ in range(count):
                dx=f(-rw/2)
                for _ in range(count):
                    if ellipse_inside(f(px+dx),f(py+dy),a,b):return 1
                    dx=f(dx+f(rw/(count-1)))
                dy=f(dy+f(rh/(count-1)))
            return 0
        contour=True
    if contour:paths['ellipse_sample']+=1
    count=max(8,int(f(a+b))//4 if contour else int(r/4))
    step=f(geo.TAU/count)
    for _ in range(count):
        sx=f(math.cos(d)*(a if contour else r));sy=f(math.sin(d)*(b if contour else r))
        d=f(d+step)
        if kind==OVAL_BOX:
            if f(rw/2)>abs(f(sx-px)) and f(rh/2)>abs(f(sy-py)):return 1
        elif contour:
            if sq(r)>=f(sq(f(px-sx))+sq(f(py-sy))):return 1
        elif ellipse_inside(f(px+sx),f(py+sy),a,b):return 1
    return 0


def fixture(seed,h,j):
    r=keyed(seed,'independent/contact/'+str(h)+'/'+str(j))
    data=bytearray(r.randbytes(SIZE))
    cx,cy=f(r.uniform(-130,130)),f(r.uniform(-130,130))
    w,hgt=f(r.uniform(1,90)),f(r.uniform(1,104))
    radius,disc=f(r.uniform(1,72)),f(r.uniform(0,96))
    a,b=f(r.uniform(4,65)),f(r.uniform(4,65))
    d,theta=f(r.uniform(-4,4)),f(r.uniform(-5,5))
    x,y=f(cx+r.uniform(-160,160)),f(cy+r.uniform(-140,140))
    if j%5!=4:
        cx=cy=0.
        radius=(4.,8.,24.,32.,64.)[(j//9)%5]
        a,b=[(8.,16.),(24.,8.),(10.,36.),(32.,32.),(1.,12.),(4.,.75)][(j//3)%6]
        disc=[.5,0.,1.,4.,16.,36.,72.,100.][(j//5)%8]
        w,hgt=[(4.,12.),(64.,12.),(3.,3.),(100.,100.),(1.,96.),(32.,4.)][(j//7)%6]
        theta=[0.,-0.,.5,PI,-PI,f(PI/2),f(-PI/2)][(j//4)%7]
        d=[0.,-0.,f(PI/2),f(PI/4),-PI,f(-PI/3)][(j//12)%6]
        if h in (RAN,FLAT,COLUMN,BOX):
            sx=(radius if h==COLUMN else f(2*radius) if h==FLAT else f(radius/2))
            x,y=[(0.,0.),(radius*2,0.),(0.,3*radius),(sx+w/2,0.),(250.,-280.),(-radius,0.),(w/2.,radius/2+hgt/2),(2*radius,2*radius)][(j//3)%8]
            if h==COLUMN:y+=224.
        else:
            x,y=[(0.,0.),(a,0.),(b,0.),(0.,b),(0.,a),(a+disc,0.),(1.,1.),(a,b),(123.,-95.)][(j//4)%9]
        x=offset(f(x),j%3-1) if x else 0.
    setpair(data,0x18,cx,cy);put(data,0x34,fbits(theta))
    put(data,0x9c,fbits(radius));setpair(data,0xcc,b,a)
    put(data,0xd8,fbits(theta if h in (LONG,OVAL_BOX,OVAL_DISC) else f(theta+.71)))
    setpair(data,0x160,x,y);setpair(data,0x168,w,hgt)
    setpair(data,0x170,d,disc)
    return bytes(data)


def fields(data):
    x,y=pair(data,0x160);w,hgt=pair(data,0x168);d,disc=pair(data,0x170)
    cx,cy=pair(data,0x18);b,a=pair(data,0xcc)
    return x,y,w,hgt,d,disc,cx,cy,single(get(data,0x9c)),a,b,single(get(data,0x34)),single(get(data,0xd8))


def arguments(h,data):
    x,y,w,hgt,d,disc,cx,cy,radius,a,b,bearing,angle=fields(data)
    if h==CIRCLE or h==SHORT:angle=f(-PI/2)
    if h in (CIRCLE,OVAL_DISC):return OVAL_DISC,[(x,y,disc,cx,cy,a,b,angle)]
    if h in (SHORT,LONG,OVAL_BOX):return OVAL_BOX,[(x,y,w,hgt,d,cx,cy,a,b,angle)]
    if h==COLUMN:boxes=[(cx,224.,f(2*radius),448.,0.)]
    elif h==FLAT:boxes=[(cx,cy,f(4*radius),radius,bearing)]
    elif h==RAN:boxes=[(cx,cy,radius,f(7*radius),0.),(cx,cy,f(7*radius),radius,0.)]
    else:boxes=[(cx,cy,a,b,bearing)]
    return BOX,[(x,y,w,hgt,d,*box)for box in boxes]


def expected(h,data,paths):
    kind,inputs=arguments(h,data)
    events=[];outcome=0
    for n,values in enumerate(inputs):
        if n:paths['retry']+=1
        outcome=rectangle(values,events,paths) if kind==BOX else oval(kind,values,events,paths)
        if outcome:break
    paths['hit'if outcome else'miss']+=1
    return outcome,tuple(events)


def attach(c,h,plan):
    c.v.hook_del(c.hook)
    p=c.addr[h]
    c.length=plan['procedures'][hex(h)]['length'] if c.mode=='R' else c.img.procs[p][0][1]
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.length-1)
    def write(vm,k,at,n,value,_):
        if not (STACK-65536<=at and at+n<=STACK):c.stray.append((at,n))
    def watch(vm,p,n,label):
        sp=vm.reg_read(SP)
        args=tuple(vm.reg_read(X0+i)&MASK for i in range(4))
        if label in (CORNERS,TURN):
            ptr=vm.reg_read(CX)
            check(STACK-65536<=ptr<=STACK-32,'vertices')
            points=tuple(struct.unpack('<2I',c.read(ptr+8*i,8))for i in range(4))
            if label==TURN:
                check(vm.reg_read(DX)==ptr,'turn in place')
                c.events.append((label,args[2],points))
            else:c.events.append((label,args+(get(c.read(sp+4,4)),),points))
        else:
            words=4 if label in (OVAL_DISC,CROSS)else 6
            c.events.append((label,args+struct.unpack('<'+'I'*words,c.read(sp+4,4*words))))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
    for k in (*GEOM,CORNERS,TURN,CROSS):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,watch,k,begin=p,end=p)


def actual(c,h,data,j):
    c.write(OWNER,data);c.events=[];c.stray=[]
    if h in GEOM:
        values=bits(*arguments(h,data)[1][0])
        result=c.call(h,fp=values[:4],args=values[4:],pop=0,limit=3200000,clobber=j)&255
    else:
        w,hgt,d,r=struct.unpack_from('<4I',data,0x168)
        args=(POINT,r)if h==CIRCLE else(POINT,d,hgt,w)
        result=c.call(h,ecx=OWNER,args=args,limit=3200000,clobber=j)
    check(c.read(OWNER,SIZE)==data and not c.stray,'query wrote caller state')
    return result,tuple(c.events)


def direct(seed,n):
    rows={};bad={};calls=0
    for h in (*ACTORS,*GEOM):
        plan,cs=start()
        for c in cs.values():attach(c,h,plan)
        k=hex(h);stats=Counter();want_hash=hashlib.sha256()
        hashes={m:hashlib.sha256()for m in cs}
        for j in range(n):
            data=fixture(seed,h,j)
            want=expected(h,data,stats)
            want_hash.update(repr(want).encode())
            for m,c in cs.items():
                got=actual(c,h,data,j)
                hashes[m].update(repr(got).encode())
                if got!=want:
                    pos=next((i for i,(x,y)in enumerate(zip(want[1],got[1]))if x!=y),min(len(want[1]),len(got[1])))
                    record=bad.setdefault(k,{}).setdefault(m,dict(n=0,j=j,returns=[want[0],got[0]],index=pos,
                            expected=want[1][pos:pos+1],got=got[1][pos:pos+1]))
                    record['n']+=1
        blocks={m:c.seen(h,c.length)for m,c in cs.items()}
        calls+=sum(c.calls for c in cs.values())
        rows[k]=dict(cases=n,models=[],blocks=blocks,paths=stats,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
            hashes={m:d.hexdigest()for m,d in hashes.items()},expected=want_hash.hexdigest(),
            failures=sum(z['n']for z in bad.get(k,{}).values()))
    return dict(observations=rows,differences=bad,summary=dict(roots=len(rows),cases=n*len(rows),invocations=calls,
                failures=sum(t['failures']for t in rows.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
