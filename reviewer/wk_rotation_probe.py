"""Binary32 checks for the beam and its coordinate transform. No math-service substitution."""
import sys,math
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE,UC_HOOK_BLOCK
HIT,XY=0x52bbf0,0x4d5db0
SIN,COS=0x404450,0x404420
BASE=DATA+0x180;POINT=0x190;OUT=0x210;SIZE=0x300
ANGLES=[0.,-0.,math.pi/2,-math.pi/2,math.pi,-math.pi,math.pi/4,-math.pi/4]
def f(v):return single(fbits(v))
def loadfloat(s,x):return single(get(s,x))
def putxy(b,i,x,y):b[i:i+8]=word(fbits(x))+word(fbits(y))
def xy(b,i):return loadfloat(b,i),loadfloat(b,i+4)
def transform(x,y,theta):
    co,si=f(math.cos(theta)),f(math.sin(theta))
    return f(f(x*co)-f(y*si)),f(f(y*co)+f(x*si))
def adjacent(x,positive):
    if x==0.:return single(1 if positive else 0x80000001)
    return single(fbits(x)+(1 if positive==(x>0)else -1))
def facts(theta):
    return ((SIN,fbits(theta)),(COS,fbits(theta)))
def goal(b,h,dest,reach,stats):
    x,y=xy(b,POINT);angle=-loadfloat(b,0x78)
    if h==XY:
        u,v=transform(x,y,angle);tmp=bytearray(b);putxy(tmp,dest,u,v)
        return bytes(tmp),None,facts(angle),((dest,4,fbits(u)),(dest+4,4,fbits(v)))
    ox,oy=xy(b,0x60)
    u,v=transform(f(x-ox),f(y-oy),angle)
    w,t=xy(b,0x7c);half=f(0.5*t)
    tests=(f(u-reach)>w,f(v-reach)>half,f(u+reach)<0,f(v+reach)<-half)
    stats['reject'+str(tests.index(True)) if any(tests)else 'inside']+=1
    return b,0 if any(tests)else 2,facts(angle),()
def generate(r,h,j,stats):
    b=bytearray(r.randbytes(SIZE));w,t=r.choice([0.,2.,13.,64.]),r.choice([0.,1.,4.,32.])
    ang=f(ANGLES[j%8]if j%16<8 else r.uniform(-30,30))
    ox,oy=f(r.uniform(-100.,100.)),f(r.uniform(-100.,100.))
    x,y=f(r.uniform(-50,80)),f(r.uniform(-64,64));reach=f(r.choice([0.,.5,1.,4.,r.uniform(0,7)]))
    dest=(OUT,POINT-4,POINT,POINT+4)[j%4]
    if h==XY:
        stats['output'+str(dest-POINT)]+=1
        if j%11==0:x,y=0.,-0.
        if j%11==1:x,y=-0.,1.
    elif j%2==0:
        ox=oy=ang=0.;side=j//2%4;kind=j//8%3
        w,t=64.,32.;reach=(0.,4.)[j//24%2]
        x,y=((w+reach,0.),(16.,16.+reach),(-reach,0.),(16.,-16.-reach))[side]
        if kind:
            if side in (0,2):x=adjacent(x,(side==0)==(kind==1))
            else:y=adjacent(y,(side==1)==(kind==1))
        stats[('edge','outside_ulp','inside_ulp')[kind]+str(side)]+=1
    else:
        stats['world']+=1;stats['thin']+=t==0.;stats['point']+=w==0.
        if j%5==1:x,y=transform(f(w*.5),0.,ang);x,y=f(x+ox),f(y+oy)
    putxy(b,0x60,ox,oy);putxy(b,POINT,x,y);put(b,0x78,fbits(ang));putxy(b,0x7c,w,t)
    return bytes(b),dest,reach
def attach(c):
    v=c.v;v.hook_del(c.hook);c.trace=[];c.writes=[]
    def write(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(c.area is not None and c.area<=p and p+n<=c.area+8,'invalid storage')
        c.writes.append((p-BASE,n,val&((1<<(8*n))-1)))
    def trig(vm,p,n,k):c.trace.append((k,vm.reg_read(X0)&MASK))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    for k in (SIN,COS):
        addr=c.addr[k];v.hook_add(UC_HOOK_CODE,trig,k,begin=addr,end=addr)
def operation(c,h,dest,reach):
    data=c.read(BASE,SIZE)
    c.area=None if h==HIT else BASE+dest;c.trace.clear();c.writes.clear()
    if h==HIT:ret=c.call(h,ecx=BASE,args=(BASE+POINT,fbits(reach)),limit=160000)
    else:
        c.call(h,ecx=c.area,edx=BASE+POINT,fp=(0x42ff12,0xcd004121,fbits(-loadfloat(data,0x78))),limit=160000)
        ret=None
    return c.read(BASE,SIZE),ret,tuple(c.trace),tuple(c.writes)
def pack(z):return z[0]+repr(z[1:]).encode()
def direct(seed,n):
    plan,cs=start();obs={};bad={}
    for c in cs.values():attach(c)
    for h in (HIT,XY):
        key=hex(h);r=keyed(seed,'rotate/'+key);stats=Counter();truth=hashlib.sha256()
        hashes={m:hashlib.sha256()for m in cs};bounds={}
        for m,c in cs.items():
            p=c.addr[h];bounds[m]=plan['procedures'][key]['length']if m=='R'else c.img.procs[p][0][1]
            c.hook=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+bounds[m]-1)
        for j in range(n):
            b,dest,reach=generate(r,h,j,stats);want=goal(b,h,dest,reach,stats);truth.update(pack(want))
            for m,c in cs.items():
                c.write(BASE,b);actual=operation(c,h,dest,reach);hashes[m].update(pack(actual))
                if actual!=want:
                    info=dict(case=j,expected=want[1:],returned=actual[1:],offset=mismatch(actual[0],want[0]),angle=get(b,0x78))
                    check(m!='R','original discrepancy '+str((key,info)))
                    q=bad.setdefault(key,{}).setdefault(m,dict(n=0,changed=0,first=info));q['n']+=1;q['changed']+=actual[:2]!=want[:2]
        blocks={}
        for m,c in cs.items():c.v.hook_del(c.hook);blocks[m]=c.seen(h,bounds[m])
        obs[key]=dict(cases=n,paths=stats,failures=len(bad.get(key,{})),models=[],expected=truth.hexdigest(),
            hashes={m:t.hexdigest()for m,t in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=2,cases=n*2,invocations=sum(c.calls for c in cs.values()),failures=len(bad)),observations=obs,differences=bad)
CLIENT,RETURN,END=0x523fae,0x523fc8,0x523fe6
TOP=STACK-2048;FRAME=TOP+144
def bind(c,ref):
    if c.mode!='R':
        for p in (CLIENT&~4095,(CLIENT&~4095)+4096,XY&~4095,0x5aa000):
            c.v.mem_map(p,4096,UC_PROT_READ|(0 if p==0x5aa000 else UC_PROT_EXEC))
            c.v.mem_write(p,ref.read(p,4096))
    check(c.read(CLIENT,END-CLIENT)==ref.read(CLIENT,END-CLIENT) and
        (get(c.read(RETURN-4,4))+RETURN)&MASK==XY and get(c.read(0x5aa690,4))==0x80000000,'caller')
    def stop(v,p,n,_):
        if c.end==p:v.emu_stop()
    c.end=None
    for p in (XY,RETURN,END):c.v.hook_add(UC_HOOK_CODE,stop,begin=p,end=p)
def client(c,reach):
    v=c.v;b=c.read(BASE,SIZE);theta=get(b,0x78)^0x80000000
    px,py=xy(b,POINT);ox,oy=xy(b,0x60);u,w=f(px-ox),f(py-oy)
    guard=word(0x89bc91d2);v.mem_write(FRAME-0x20,guard+word(fbits(u))+word(fbits(w))+guard*4+word(BASE))
    v.mem_write(FRAME+12,word(fbits(reach)));v.mem_write(TOP,guard)
    saved=(0x918271cc,0xac981217,0x53fc0081,FRAME)
    for k,z in zip(SAVED,saved):v.reg_write(k,z)
    for k,z in ((SP,TOP),(x.UC_X86_REG_MXCSR,0x1f80),(x.UC_X86_REG_EFLAGS,2)):v.reg_write(k,z)
    c.trace.clear();c.area=None
    c.end=XY;v.emu_start(CLIENT,STOP,count=15)
    check(v.reg_read(IP)==XY and v.reg_read(SP)==TOP-4 and get(c.read(TOP-4,4))==RETURN and
          v.reg_read(CX)==FRAME-0x10 and v.reg_read(DX)==FRAME-0x1c and v.reg_read(X0+2)&MASK==theta,'caller arguments')
    c.end=RETURN
    try:v.emu_start(c.addr[XY],STOP,count=200000);c.calls+=1
    except UcError as err:raise ValueError((c.mode,hex(v.reg_read(IP)),hex(v.reg_read(SP)),c.trace[:3]))from err
    check(v.reg_read(IP)==RETURN and v.reg_read(SP)==TOP and c.read(TOP,4)==guard and
          tuple(v.reg_read(k)for k in SAVED)==saved,'caller return')
    c.end=END;v.emu_start(RETURN,STOP,count=12);c.end=None
    check(v.reg_read(IP)==END and c.read(BASE,SIZE)==b and c.read(FRAME-0x20,4)==c.read(FRAME-0x14,4)==c.read(FRAME-8,4)==guard,'outputs')
    return c.read(FRAME-0x10,8),c.read(FRAME-0x1c,8),tuple(c.trace)
def frame_result(b,reach):
    ang=-loadfloat(b,0x78);px,py=xy(b,POINT);ox,oy=xy(b,0x60)
    u,v=transform(f(px-ox),f(py-oy),ang)
    return ((word(fbits(u))+word(fbits(v)),word(fbits(u-reach))+word(fbits(v-reach)),facts(ang)),
       goal(b,HIT,OUT,reach,Counter()))
def history(seed,n):
    plan,cs=start();r=keyed(seed,'beam/actual caller');truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():attach(c);bind(c,cs['R'].img)
    stats=Counter()
    for j in range(n):
        a=bytearray(r.randbytes(SIZE));ang=f(r.uniform(-6,6));reach=f(r.choice((0.,.125,.75)))
        put(a,0x78,fbits(ang));putxy(a,0x7c,64.,4.);putxy(a,0x60,0.,0.)
        putxy(a,POINT,*transform(24.,0.,ang))
        initial=bytes(a);wrong=bytearray(initial);put(wrong,0x78,fbits(ang+math.pi/2));putxy(wrong,POINT,-124.,170.)
        wrong=bytes(wrong)
        def encode(v):return repr(v[0]).encode()+pack(v[1])
        expected=frame_result(initial,reach);pred=frame_result(wrong,reach)
        check(expected[1][1]==2 and pred[1][1]==0,'prediction split');truth.update(encode(expected))
        for m,c in cs.items():
            def run():return client(c,reach),operation(c,HIT,OUT,reach)
            c.write(BASE,initial);start0=c.read(BASE,SIZE);actual=run()
            check(actual==expected,'initial geometry');hashes[m].update(encode(actual))
            c.write(BASE,wrong);check(run()==pred,'predicted geometry')
            stale=c.read(BASE,SIZE)
            c.write(BASE,start0);check(run()==actual,'restored geometry');stats['corrected']+=1
            for off,size,name in ((0x78,4,'omitted_angle'),(POINT,8,'omitted_point')):
                c.write(BASE,start0);c.write(BASE+off,stale[off:off+size]);discarded=run()
                check(discarded[0][0]!=actual[0][0] and discarded[1][1]!=actual[1][1],'undetected wrong '+name);stats[name]+=1
    return dict(summary=dict(roots=2,cases=n,windows=n,invocations=sum(c.calls for c in cs.values()),failures=0),history=stats,
        hashes={m:t.hexdigest()for m,t in hashes.items()},expected=truth.hexdigest(),differences={})
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
