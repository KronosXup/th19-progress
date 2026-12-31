"""Run the original guard, damage, circle and rectangle against the shared player objects.
The observed erase branch performs live list traversal and retirement. Only three OS imports are supplied.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
from unicorn import UC_HOOK_BLOCK
SHIELD,DAMAGE,CIRCLE,BOX=0x544c90,0x545e10,0x549e00,0x549bd0
ERASE,REMOVE,ANGLE,ENTER,EXIT=0x4ee770,0x4eeb30,0x407490,0x40e0d0,0x40e070
SCENE0=0x5d1a50
GAMEDATA=DATA+0x8000
TEMPLATES=DATA+0x12000
PLAYER=DATA+0x21000
STATE=DATA+0x36000;PROFILE=STATE+0x80;STATUS=STATE+0x200;OWNER=STATE+0x300;MODE=STATE+0x340;PANEL=STATE+0x400
POS=STATE+0x500;EXTENT=STATE+0x520;GUARD=PLAYER+0x18;AREA=0x4100000
HEAD=AREA+0x8156d4;LIST=HEAD-4;SHOT=DATA+0x40000;STRIDE=0x1088;NOTICES=0x22f4
GOALS=(SHIELD,DAMAGE,CIRCLE,BOX)
def frame(c,h):
    setup(c);vm=c.v
    vm.mem_map(AREA+0x815000,4096,UC_PROT_READ|UC_PROT_WRITE)
    for a,n in [(SCENE0,4),(NOTE,NOTICES)]:
        base=c.addr[a];check(base>c.img.code_end,'global permission')
        vm.mem_protect(base&~4095,((base+n+4095)&~4095)-(base&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(PLAYER,0x14c48),(STATE,0x600),(TEMPLATES,23*WIDTH),(GAMEDATA,0x318),(LIST,0x54),(SHOT,STRIDE*3),(c.addr[NOTE],NOTICES)])
    c.writes=[];c.extra=[]
    def write(vm,t,p,n,v,a):
        if STACK-65536<=p and p+n<=STACK or not p:return
        regions=[(i,p-k)for i,(k,z)in enumerate(c.regions)if k<=p and p+n<=k+z]
        check(len(regions)==1,'untracked mutation '+hex(p))
        c.writes.append((*regions[0],n,v&((1<<(n*8))-1)))
    vm.hook_add(UC_HOOK_MEM_WRITE,write)
    def watch(vm,p,n,a):
        sp=vm.reg_read(SP);this=vm.reg_read(CX)
        def arg(i):return get(c.read(sp+4*i,4))
        if a==ANGLE:
            data=(vm.reg_read(X0)&MASK,vm.reg_read(X0+1)&MASK)
        elif a==QUEUE:
            check(this==c.addr[NOTE],'wrong notice receiver');data=(arg(1),arg(2))
        elif a==ERASE:
            data=(this,*[arg(i)for i in range(1,6)])
            check(data==(AREA,PLAYER+0x68c,fbits(128.),0,99999,0),'wrong erase ABI')
        elif a==REMOVE:data=(this,arg(1))
        else:data=(this,)
        c.extra.append((hex(a),*data))
    for a in (SHIELD,DAMAGE,ANGLE,QUEUE,ERASE,ENTER,EXIT,REMOVE):
        p=c.addr[a];vm.hook_add(UC_HOOK_CODE,watch,a,begin=p,end=p)
    c.extents={}
    original={SHIELD:319,DAMAGE:354,CIRCLE:421,BOX:550,ANGLE:53,ERASE:266,REMOVE:617}
    for a,n in original.items():
        p=c.addr[a];end=n if c.mode=='R'else c.img.procs[p][0][1]
        c.extents[a]=end;vm.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+end-1)
def fixture(seed,j,h):
    b,g,_,_,info=seed_state(seed,j,CREATE);r=keyed(seed,'contact/%x/%d'%(h,j))
    player=bytearray(0x14c48);side=bytearray(0x600);office=bytearray(0x318);head=bytearray(0x54)
    shots=bytearray(STRIDE*3);note=bytearray(NOTICES);records=bytearray(23*WIDTH)
    bank=bytearray(b[3]);which=j%2;kind=info['chosen'];branch=j%16
    template=bank[ORIGINALS-ORIGIN+kind*WIDTH:ORIGINALS-ORIGIN+(kind+1)*WIDTH]
    put(bank,0x210,TEMPLATES)
    for index in (0,22):
        q=bytearray(template);put(q,0x28,index)
        records[index*WIDTH:(index+1)*WIDTH]=q;put(bank,SCRIPTS-ORIGIN+4*index,CODE)
    b=b[:3]+(bytes(bank),)+b[4:]
    def write(buf,off,*v):
        for i,m in enumerate(v):put(buf,off+4*i,m)
    def clock(off,value,k):
        write(player,off,value-1,value,fbits(float(value)),(j//5+k)%3,(j//11+k)%4)
    state=(2 if branch==2 else 3 if branch==3 else 4 if branch==4 else 1)
    flags=8*(j//2%2)+16*(j//3%2)
    ready=int(branch in [0,1,5,6,7,8,11,13,14])if h!=SHIELD else (0,1,1,2,1)[j%5]
    erase=int(j%3!=2);check_only=int(branch==1)
    x=r.randint(-128,128)*.5;y=r.randint(12,400)*.5
    d=(1.,2.,1.,1.,1.,1.,2.,240.,34.,1.,1.,1.,1.,2.,1.,1.)[branch]
    if j>=32 and not j%13:d=r.randint(0,105)
    radius=10. if j%5 else 2.
    if j%23==4:radius=115.
    if branch==15:radius=0.;d=0.
    write(player,0x10,state,flags,ready);clock(0x1c,5,0)
    write(player,0x34,0,which,STATE);write(player,0x44,ORIGIN,ORIGIN)
    player[0x50:0x684]=b[0][mark(5):mark(5)+WIDTH]
    write(player,0x68c,fbits(x),fbits(y),fbits(0.));clock(0x6b4,31,1)
    write(player,0x2070,(j//16)%2);clock(0x2074,3 if branch==6 else 0,2)
    write(player,0x20c4,*map(fbits,(4.,3.,6.,5.,0.,4.,3.,0.)))
    write(player,0x226c,fbits((.25,1.,.5)[j%3]));write(player,0x14c44,STATE)
    write(side,0,AREA,PLAYER);write(side,16,STATUS);write(side,0x28,PANEL,PROFILE)
    write(side,PROFILE-STATE+0x84,(-8,0,50,86,100,124)[j%6]);side[PROFILE-STATE+0xba]=erase
    write(side,STATUS-STATE+0x28,(16,59,60,88)[j%4]);write(side,STATUS-STATE+0x7c,(0,1,3,0x23)[(j//4)%4],81)
    write(side,STATUS-STATE+0xc0,OWNER);write(side,OWNER-STATE+0x1c,MODE);write(side,MODE-STATE+0x18,(j//7)%2)
    write(side,PANEL-STATE+0x10,ORIGIN)
    write(side,POS-STATE,fbits(x+d),fbits(y+1.),fbits(0.));write(side,EXTENT-STATE,fbits(2*radius),fbits(2*radius))
    write(office,0x310,int(branch==11));g[SCENE0]=word(0 if j%7==4 else GAMEDATA)
    for i in range(12):put(note,28+520*i,-1)
    if j%7==1:write(note,28,27,59)
    if j%7==2:write(note,28,2,60)
    if j%7==3:
        for i in range(12):put(note,28+520*i,55+i)
    num=(j//3)%4
    write(head,4,0,SHOT if num else 0,0,HEAD,SHOT+(num-1)*STRIDE if num else HEAD)
    write(head,0x50,STATE);write(head,0x38,j)
    for i in range(num):
        a=i*STRIDE;ptr=SHOT+a
        write(shots,a,ptr,ptr+STRIDE if i+1<num else 0,ptr-STRIDE if i else HEAD,HEAD)
        write(shots,a+0x10,0,int(i==2 and not j%2));write(shots,a+0x18+0x2c,-1);write(shots,a+0x18+0x4c0,1)
        write(shots,a+0x650,fbits(x+(140 if i==1 else 40)),fbits(y),0,fbits(.75),fbits(-2.),0)
        write(shots,a+0x674,fbits(4.),fbits(4.));write(shots,a+0x690,-1,0,7);write(shots,a+0x1044,1 if i==0 else 2)
        write(shots,a+0x1080,which,STATE)
    args=(POS,check_only)if h==CIRCLE else(POS,EXTENT,check_only)if h==BOX else()
    kw=dict(addr=h,ecx=GUARD if h==SHIELD else PLAYER,args=args,fp=(0,0,fbits(radius)),clobber=j,limit=350000)
    return (*b,bytes(player),bytes(side),bytes(records),bytes(office),bytes(head),bytes(shots),bytes(note)),g,kw,dict(ready=ready,erase=erase,num=num,branch=branch)
def run(c,h,q):
    b,g,kw,params=q
    start_frame(c,b,g);c.extra.clear();c.writes.clear();c.os.clear()
    out,trace,ret=perform(c,kw,None if h==DAMAGE else 0)
    return out,trace,(ret&255 if h==SHIELD else ret),tuple(c.extra),tuple(c.writes),dict(c.os)
def project(z):
    expected=[];held=set()
    for e in z[4]:
        i,p,n,v=e
        if i in (7,8)and p==40 and v==41:
            check(i not in held,'reentry');held.add(i);expected.append((i,8,4,41))
        expected.append(e)
        if i in (7,8)and p==40 and v==MASK:
            held.remove(i);expected.append((i,8,4,0))
    check(not held and z[5].get('AcquireSRWLockExclusive',0)==z[5].get('ReleaseSRWLockExclusive',0),'lock failure')
    return tuple(expected)
def validate(h,q,z,counts):
    b,g,kw,params=q;out,trace,ret,extra,writes,os=z;actor=out[9]
    seq=[int(e[0],16)for e in extra];p=params['ready']
    if h==SHIELD:check(ret==int(p==1),'guard state')
    if DAMAGE in seq:
        check(get(actor,0x10)==4 and get(actor,0x6b8)==0 and get(actor,0x2078)==6 and get(actor,0x2234)==8,'damage transition')
        check(sum(row[0]=='create'for row in trace)==1 and sum(row[0]=='run'for row in trace)==2,'template flow')
    if SHIELD in seq and p==1:
        check(get(actor,0x18)==2 and get(actor,0x34)==0 and (ERASE in seq)==bool(params['erase']),'guard activation')
    if ANGLE in seq:check(get(actor,0x10)==5 and ret==0,'guard contact')
    if ERASE in seq:
        check(seq.count(ENTER)==1 and seq.count(EXIT)==1,'list client')
        check(get(out[13],0x38)==get(b[13],0x38)+seq.count(REMOVE),'removal count')
    if h in (CIRCLE,BOX):
        check(ret in(0,1,2),'contact status')
        counts['code-'+str(ret)]+=1
    for key,a in [('guard',SHIELD),('damage',DAMAGE),('turn',ANGLE),('erase',ERASE),('shots',REMOVE)]:counts[key]+=seq.count(a)
def analyze(seed,n,h):
    plan,cs=start();wrong=Counter();first={};counts=Counter();digests={m:hashlib.sha256()for m in cs}
    for c in cs.values():frame(c,h)
    for j in range(n):
        q=fixture(seed,j,h)
        for m,c in cs.items():
            try:z=run(c,h,q)
            except Exception as e:raise RuntimeError((m,j,hex(h),str(e)))from e
            if m=='R':ref=z;validate(h,q,z,counts);order=project(z)
            else:
                for key,i in [('state',0),('calls',1),('return',2),('events',3),('writes',4)]:
                    expected=order if i==4 else ref[i];actual=z[i]
                    if expected==actual:continue
                    name=m+key;wrong[name]+=1
                    if name in first:continue
                    if i==0:first[name]=[j,[(index,mismatch(x,y))for index,(x,y)in enumerate(zip(expected,actual))if x!=y]]
                    elif i==2:first[name]=[j,expected,actual]
                    else:
                        off=mismatch(expected,actual);off=min(len(expected),len(actual)) if off is None else off
                        first[name]=[j,off,expected[off:off+3],actual[off:off+3]]
            digests[m].update(b''.join(z[0])+repr((z[1:4],order if m=='R'else z[4])).encode())
    blocks={}
    for m,c in cs.items():
        d={}
        for a,size in c.extents.items():
            p=c.addr[a];hits=sorted((base-p,w)for base,w in c.blocks if p<=base<p+size)
            d[hex(a)]=dict(body=size,hits=hits,covered=len({i for start,k in hits for i in range(start,start+k)}))
        blocks[m]=d
    return dict(n=n,credit=0,goal=hex(h),wrong=wrong,first=first,counts=counts,states={m:d.hexdigest()for m,d in digests.items()},blocks=blocks)
if __name__=='__main__':print(json.dumps(analyze(sys.argv[1],int(sys.argv[2]),int(sys.argv[3],16))))
