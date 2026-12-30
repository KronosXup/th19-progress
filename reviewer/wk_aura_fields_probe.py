"""Check two slot-8 implementations, the finite star test and their common aura controller.
The controller's two slot-9 dependencies execute from the supplied retail image. Each slot-8
entry executes in the measured image. Table bindings are verified on that image before any call.
"""
import sys,math
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
import wk_contacts_probe as q
import polygon_probe as poly
import wk_polycontact_probe as pg
ORIN,FINAL,STAR,CTRL=ROOTS=(0x41cb00,0x42e500,0x4d18b0,0x4e7870)
ROLE=q.OWNER
POINT=q.POINT
CONTROL=DATA+0x2800
BOX=q.BOX
TURN,INSIDE,EDGE=pg.TURN,poly.STAR_TEST,poly.STAR_CUT
TABLES={ORIN:(0x5a901c,0x41cba0),FINAL:(0x5a98b0,0x401f20)}
f=poly.f
def star_geometry(data,count,paths):
    x,y,w,h,d,disc,cx,cy,r,a,b,bearing,angle=q.fields(data)
    r1,r2=b,a
    events=[(STAR,count,q.bits(x,y,w,h,d,cx,cy,r1,r2,angle))]
    def vertex(theta,radius):
        si,co=f(math.sin(theta)),f(math.cos(theta))
        return f(f(f(radius*co)-f(0.*si))+cx),f(f(f(radius*si)+f(0.*co))+cy)
    def intersects(p,z,inside):
        values=(*p,cx,cy,r1,r2,angle) if inside else (*p,*z,cx,cy,r1,r2,angle)
        events.append((INSIDE if inside else EDGE,count,q.bits(*values)))
        theta=angle;radii=(r1,r2)
        for i in range(count*2):
            u=vertex(theta,radii[i%2])
            theta=poly.wrap(f(theta+f(f(poly.TAU/count)/2)),paths)
            v=vertex(theta,radii[1-i%2])
            if poly.cross(*u,*v,*p,*z):return not inside
        return inside
    if abs(f(cx-x))<f(w/2)and abs(f(cy-y))<f(h/2):
        paths['quick']+=1;return 1,tuple(events)
    if intersects((x,y),(cx,cy),True):
        paths['inside']+=1;return 1,tuple(events)
    corners=[(f(i*w/2),f(j*h/2))for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))]
    if d!=0.:
        paths['turned']+=1;events.append((TURN,fbits(d),q.bits(*(z for u,v in corners for z in (u,v,0.)))))
        co,si=f(math.cos(d)),f(math.sin(d))
        corners=[(f(f(co*u)-f(si*v)),f(f(co*v)+f(si*u)))for u,v in corners]
    corners=[(f(u+x),f(v+y))for u,v in corners]
    for i in range(4):
        if intersects(corners[i],corners[(i+1)%4],False):
            paths['edge_'+str(i)]+=1;return 1,tuple(events)
    return 0,tuple(events)
def expected(role,data,count,paths):
    if role==ORIN:
        x,y,w,h,d,disc,cx,cy,r,a,b,bearing,angle=q.fields(data);events=[]
        result=q.rectangle((x,y,w,h,d,cx,cy,f(2*r),r,0.),events,paths)
        value=result,tuple(events)
    else:value=star_geometry(data,count,paths)
    paths['hit'if value[0]else'miss']+=1
    return value
def bind(c,original):
    v=c.v
    for role,(table,persist)in TABLES.items():
        check(all(table+i*4 in original.reloc for i in (8,9))and original.ptr(table+32)==role and original.ptr(table+36)==persist,'unknown retail role')
        if c.mode!='R':
            # Slot 9 is a separate dependency, never copied to a build or counted.
            page=persist&~4095
            v.mem_map(page,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(page,original.read(page,4096))
            page=table&~4095
            if role==ORIN:v.mem_map(page,4096,UC_PROT_READ)
            v.mem_write(table+32,word(c.addr[role])+word(persist))
        check(c.read(table+32,8)==word(c.addr[role])+word(persist),'bad callback binding')
        check(c.read(persist,11)==original.read(persist,11),'changed slot 9')
    def watch(v,p,n,entry):
        check(v.reg_read(CX)==ROLE,'role receiver')
        if entry in TABLES:
            sp=v.reg_read(SP);args=struct.unpack('<4I',c.read(sp+4,16))
            c.events.append((8,entry,args))
        else:c.events.append((9,entry))
    for role,(table,persist)in TABLES.items():
        for key,pc in [(role,c.addr[role]),(persist,persist)]:v.hook_add(UC_HOOK_CODE,watch,key,begin=pc,end=pc)
def attach(c,h,plan,original):
    if h==ORIN:q.attach(c,h,plan);return
    c.v.hook_del(c.hook)
    p=c.addr[h];v=c.v
    c.length=plan['procedures'][hex(h)]['length']if c.mode=='R'else c.img.procs[p][0][1]
    v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.length-1)
    def write(v,k,p,n,value,ctx):
        if not(STACK-65536<=p and p+n<=STACK):c.stray.append((p,n))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    if h==CTRL:bind(c,original);return
    def note(v,p,n,k):
        if k==TURN:
            addr=v.reg_read(CX)
            check(v.reg_read(DX)==addr and STACK-65536<=addr<=STACK-48,'star vertices')
            c.events.append((k,v.reg_read(X0+2)&MASK,struct.unpack('<12I',c.read(addr,48))))
        else:
            words={STAR:6,INSIDE:3,EDGE:5}[k];sp=v.reg_read(SP)
            values=tuple(v.reg_read(X0+i)&MASK for i in range(4))+struct.unpack('<%dI'%words,c.read(sp+4,words*4))
            c.events.append((k,v.reg_read(CX),values))
    for k in (STAR,TURN,INSIDE,EDGE):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,note,k,begin=p,end=p)
def request(seed,h,j,stats):
    if h!=CTRL:
        data=q.fixture(seed,q.BOX if h==ORIN else h,j)
        count=(3,4,5,6,7,9,12)[j%7]if h==STAR else 5
        want=expected(h,data,count,stats)
        if h!=STAR:return data,b'',count,want
        return data,b'',count,want
    # A positive duration requires a live role, as in the real laser callers.
    role,current,remain=((0,0,0),(0,-1,1),(ORIN,-1,-1),(ORIN,0,0),(ORIN,0,2),
             (FINAL,0,0),(FINAL,-1,3),(ORIN,1,0),(ORIN,8,5),(FINAL,1,0),(FINAL,8,2))[j%11]
    data=bytearray(q.fixture(seed,q.BOX if role==ORIN else FINAL,j))
    control=bytearray(keyed(seed,'controller '+str(j)).randbytes(0xd0))
    put(control,0x18,current);put(control,0x8c,ROLE if role else 0)
    events=[];value=0
    if role:
        table,persist=TABLES[role];put(data,0,table);put(data,0xa0,remain)
        if current<=0:events.append((9,persist));stats['slot_9']+=1
        if current>0 or role==ORIN and remain>0:
            stats['slot_8']+=1
            stats['timer'if current>0 else'persistence']+=1
            w,hgt,d,r=struct.unpack_from('<4I',data,0x168)
            events.append((8,role,(POINT,d,hgt,w)))
            value,_=expected(role,data,5,stats)
        else:stats['expired']+=1
    else:stats['absent']+=1
    return bytes(data),bytes(control),5,(value,tuple(events))
def invoke(c,h,j,data,control,count):
    if h in (ORIN,FINAL):return q.actual(c,h,data,j)
    c.events=[];c.stray=[];c.write(ROLE,data)
    if h==STAR:
        x,y,w,ht,d,disc,cx,cy,r,a,b,bearing,angle=q.fields(data)
        result=c.call(h,ecx=count,fp=q.bits(x,y,w,ht),args=q.bits(d,cx,cy,b,a,angle),pop=0,limit=1000000,clobber=j)&255
    else:
        c.write(CONTROL,control)
        w,hgt,d,r=struct.unpack_from('<4I',data,0x168)
        result=c.call(h,ecx=CONTROL,fp=(MASK,0x8faf123,d,hgt),args=(POINT,w),limit=1000000,clobber=j)
        check(c.read(CONTROL,len(control))==control,'mutated controller')
    check(c.read(ROLE,len(data))==data and not c.stray,'query write')
    return result,tuple(c.events)
def direct(seed,n):
    rows={};errors={};calls=0
    for h in ROOTS:
        plan,cpus=start();key=hex(h);stats=Counter();truth=hashlib.sha256()
        for c in cpus.values():attach(c,h,plan,cpus['R'].img)
        hashes={m:hashlib.sha256()for m in cpus}
        for j in range(n):
            data,ctrl,count,want=request(seed,h,j,stats)
            truth.update(repr(want).encode())
            for m,c in cpus.items():
                got=invoke(c,h,j,data,ctrl,count);hashes[m].update(repr(got).encode())
                if got!=want:
                    where=next((i for i,(x,y)in enumerate(zip(want[1],got[1]))if x!=y),min(len(want[1]),len(got[1])))
                    z=errors.setdefault(key,{}).setdefault(m,dict(j=j,n=0,returns=[want[0],got[0]],index=where,
                            expected=want[1][where:where+1],got=got[1][where:where+1]))
                    z['n']+=1
        seen={m:c.seen(h,c.length)for m,c in cpus.items()};calls+=sum(c.calls for c in cpus.values())
        rows[key]=dict(cases=n,paths=stats,models=plan['procedures'][key]['details']['models'],blocks=seen,
            same_observed_blocks=seen['R']==seen['A']==seen['B'],hashes={m:z.hexdigest()for m,z in hashes.items()},
            expected=truth.hexdigest(),failures=sum(v['n']for v in errors.get(key,{}).values()))
    return dict(summary=dict(roots=len(rows),cases=n*len(rows),invocations=calls,failures=sum(z['failures']for z in rows.values())),
        differences=errors,observations=rows)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
