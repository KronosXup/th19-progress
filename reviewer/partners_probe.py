"""Bounded numeric motion, precise grid rounding, all 22 slots and the original interrupt tree.
Use real lookup and callbacks from the finite action table. No device or graphics.
The per-slot step callback is an observation terminal, declared for 546D10 alone."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
DIFF,RECALL,HIDE,MOVE,RESUME,RESET,PLACE,TURN,STEP=ROOTS=(0x4073d0,0x412b30,0x412ba0,0x42fce0,0x42fe80,0x42fef0,0x42ff80,0x42ffe0,0x546d10)
LOOK=0x4cb8b0;ACTION=0x4cb830;CHILD=0x4cb420
LEAVES=(0x4dafc0,0x4dc500,0x4db530)
SPEED=0x5c6418;ANM=0x5d19bc
PORT=0x3610000;BASE=DATA+0x1000;SIZE=0x8000
MAN=0x3000;NODES=0x7800
SAT=tuple(0x700+i*0x128 for i in range(10))+tuple(0x1290+i*0x128 for i in range(12))
HANDLES=tuple(0x10000*(1+k)+k for k in range(7))+(0x3effff,0x71ffff)
INDEX={v:k for k,v in enumerate(HANDLES)if k!=6}
CHOICES=HANDLES+(0xdead0001,0x82ffff,0,0,0)
PI=single(fbits(3.141592653589793))
TAU=PI*2
ANGLE=0x2200;RESULT=0x2240
def f(v):return single(fbits(v))
def wrap(n):
    if n>PI:
        for i in range(34):
            n=f(n-TAU)
            if n<=PI:break
    elif n< -PI:
        for i in range(34):
            n=f(n+TAU)
            if n>=-PI:break
    return n
def slot(index):return MAN+0x754+index*0x64c
def write_pair(b,off,x,y):put(b,off,x);put(b,off+4,y)
def pair(b,off):return struct.unpack_from('<ii',b,off)
def qpoint(b,x,y):
    write_pair(b,0x698,x,y);write_pair(b,0x68c,fbits(f(x)/128),fbits(f(y)/128))
def setup(c):
    c.events=[];c.wrong=[];v=c.v
    v.mem_write(c.addr[ANM],word(BASE+MAN))
    v.mem_protect(c.addr[SPEED]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(PORT,b'\xcc'*4096)
    c.addr[PORT]=PORT
    def stores(vm,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if BASE<=p and p+n<=BASE+SIZE:return
        c.wrong.append((hex(p),n))
    def record(vm,p,n,k):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX)
        arg=lambda i:get(c.read(sp+4*i,4))
        if k==ACTION:c.events.append(('action',arg(1),arg(2)))
        elif k==LOOK:
            check(cx==BASE+MAN,'unexpected manager')
            c.events.append(('lookup',arg(1)))
        elif k==CHILD:c.events.append(('hide',cx-BASE))
        elif k in LEAVES:c.events.append(('leaf',LEAVES.index(k)+3,arg(1)-BASE,arg(2)))
        elif k==PORT:
            off=cx-BASE
            check(c.entry==STEP and off in SAT,'unexpected satellite callback')
            c.events.append(('callback',off,*pair(c.read(cx+0x70,8),0)))
            vm.reg_write(AX,0x198f);vm.reg_write(DX,0x998851);vm.reg_write(CX,0x3388999)
            vm.reg_write(SP,sp+4);vm.reg_write(IP,arg(0))
    v.hook_add(UC_HOOK_MEM_WRITE,stores)
    for k in (LOOK,ACTION,CHILD,PORT,*LEAVES):
        a=c.addr[k];v.hook_add(UC_HOOK_CODE,record,k,begin=a,end=a)
def fixture(r,j,src):
    b=bytearray(src)
    for d in (0,8,32,40):put(b,MAN+0x714+d,0)
    put(b,MAN+0x714+(j%2)*32+(j//2%2)*8,BASE+NODES+0x140)
    for i in (0,1):write_pair(b,NODES+0x140+8*i,BASE+slot(7+i),BASE+NODES+0x148 if not i else 0)
    kids={k:[]for k in [-1,*range(9)]}
    for i,h in enumerate(HANDLES):
        a=slot(i);put(b,a+0x4d8,h);b[a+0x644]=int(i not in (6,7));b[a+0x4b5]=1
        put(b,a+0x604,r.choice([0,0,0,3,4,5]));put(b,a+0x540,0)
    b[0x505]=1;put(b,0x590,0)
    for i in range(9):
        if j%6==0:continue
        parent=-1 if j%6==1 or not i else i-1 if j%6==2 else r.randrange(-1,i)
        kids[parent].insert(0,i)
        link=NODES+i*16;head=0x590 if parent<0 else slot(parent)+0x540
        write_pair(b,link,BASE+slot(i),get(b,head));put(b,head,BASE+link)
    flags=(r.getrandbits(32)&~0xc2)|[0,0,0x80,0x40,0xc0][j%5]|(2 if j//3%2 else 0)
    put(b,0x14,flags);put(b,0x6f8,r.choice([0,1,2,0]))
    put(b,0x2070,(0,1,2,-1)[j//5%4]);put(b,0x2114,[-15,0,25,29,30,50,99,100,144][j%9]);put(b,0x2118,[0,1,29,30,31,60][j//2%6])
    x=r.choice([-17921,-17920,0,17920,17921,r.randrange(-22000,22001)]);y=r.choice([4095,4096,55296,55297,r.randrange(0,68000)])
    qpoint(b,x,y)
    for i,s in enumerate(SAT):
        put(b,s,0 if (i+j)%17==1 else 1)
        for t in (0x70,0x78,0x80,0x88):write_pair(b,s+t,r.randint(-32000,32000),r.randint(-32000,32000))
        put(b,s+0x100,r.choice([0,0,0,1,2,3,-1]));put(b,s+0x104,r.choice([0,0,2,6]))
        put(b,s+0x11c,r.choice([0,0,PORT]))
        h1,h2=(0,0) if j%19==0 else (HANDLES[i%9],HANDLES[(i+3)%9])if j%19==1 else (r.choice(CHOICES),r.choice(CHOICES))
        write_pair(b,s+0xdc,h1,h2)
    return bytes(b),kids
def spec_for(r,j,a):
    clobber=fbits(-123.25)
    speed=r.choice([0.,1.,1.,-1.,.3,.5,1.25,2.,f(r.uniform(-2.,3.))])
    values=[0.,-0.,PI,-PI,f(PI+0.000001),f(-PI-0.000001),f(TAU),-450.,451.,f(r.uniform(-150,150))]
    args=();cx=BASE;fp=()
    if a==DIFF:cx=BASE+ANGLE;args=(BASE+RESULT,);fp=(clobber,clobber,fbits(r.choice(values)))
    if a==TURN:cx=BASE+ANGLE;fp=(clobber,fbits(values[j%len(values)]))
    if a==MOVE:args=tuple(r.choice([0,-128,128,1,-1,64,37,1000,30000,r.randint(-100000,100000)]) for _ in range(2))
    if a==RESET:args=(r.getrandbits(32),)
    if a==STEP:args=(BASE+SAT[j%len(SAT)],)
    if a==PLACE:fp=(clobber,fbits(r.uniform(-240,240)),fbits(r.uniform(-50,530)))
    return a,cx,args,fp,fbits(speed)
def model(data,kids,params):
    a,cx,args,fp,rate=params;b=bytearray(data);events=[];stats=Counter();ret=None
    def hide(i):
        for t in kids[i]:
            b[slot(t)+0x4b5]=0;events.append(('hide',slot(t)));hide(t)
    def lookup(h):
        events.append(('lookup',h))
        if h in INDEX:
            stats['indirect'if h&65535==65535 else'valid']+=1
            return INDEX[h]
        stats['empty'if not h else 'stale']+=1
        return None
    def signal(h,code):
        events.append(('action',h,code));stats['signals']+=1
        index=lookup(h)
        if index is None:return
        for t in [index,*kids[index]]:
            pos=slot(t);leaf=get(b,pos+0x604)
            if leaf:events.append(('leaf',leaf,pos,code));stats['leaf']+=1
            put(b,pos+0x454,code)
    if a==DIFF:
        x,y=single(get(b,ANGLE)),single(fp[2]);z=y
        if f(x-y)>PI:z=f(y+TAU)
        elif f(y-x)>PI:z=f(y-TAU)
        ret=BASE+RESULT;put(b,RESULT,fbits(wrap(f(x-z))))
    if a==TURN:put(b,ANGLE+0x24,fbits(wrap(single(fp[1]))))
    if a==MOVE:
        x,y=pair(b,0x698);dx,dy=[f(f(v)*single(rate))for v in args]
        write_pair(b,0x20f4,fbits(dx),fbits(dy));write_pair(b,0x210c,int(dx),int(dy))
        if get(b,0x6f8):b[0x2100:0x210c]=b[0x20f4:0x2100];stats['copy']+=1
        x+=int(dx);y+=int(dy)
        if not get(b,0x14)&0xc0:
            stats['left']+=x< -17920;stats['right']+=x>17920
            stats['upper']+=y<4096;stats['lower']+=y>55296
            x=max(-17920,min(x,17920));y=max(4096,min(y,55296))
        else:stats['unclamped']+=1
        qpoint(b,x,y)
    if a in (PLACE,RESET):
        if a==PLACE:qpoint(b,*[int(single(t)*128)for t in fp[1:]])
        for s in SAT:put(b,s+0x100,1)
    if a in (RECALL,HIDE,RESUME):
        if a==HIDE:b[0x505]=0;hide(-1);put(b,0x10,6)
        put(b,20,get(b,20)&~2 if a==RESUME else get(b,20)|2)
        for s in SAT:
            for t in (0xdc,0xe0):signal(get(b,s+t),2 if a==RESUME else 3)
        put(b,0x2118,0)
    if a==STEP:
        ret=0;s=args[0]-BASE
        if not get(b,s):stats['off']+=1
        else:
            recall=get(b,20)&2;x,y=pair(b,0x698)
            if recall:write_pair(b,s+0x70,x,y)
            else:
                if not get(b,s+0x104)&2:
                    n=1 if get(b,0x2070)else 0;dx,dy=pair(b,s+0x80+8*n)
                    write_pair(b,s+0x70,x+dx,y+dy);stats['offset_'+str(n)]+=1
                else:stats['fixed_target']+=1
                if get(b,s+0x11c):events.append(('callback',s,*pair(b,s+0x70)));stats['callback']+=1
            if recall and signed(get(b,0x2118))>=30:
                put(b,s,0);stats['finished']+=1
                for t in (0xdc,0xe0):signal(get(b,s+t),1)
            else:
                t=s+0x78;gx,gy=pair(b,s+0x70);px,py=pair(b,t)
                reset,percent=get(b,s+0x100),signed(get(b,0x2114))
                if reset:
                    put(b,s+0x100,reset-1);write_pair(b,t,gx,gy);stats['snap']+=1
                elif percent>=30:
                    def fraction(x):
                        v=signed(x*percent)
                        return abs(v)//100*(-1 if v<0 else 1)
                    dx,dy=fraction(gx-px),fraction(gy-py)
                    if dx or dy:write_pair(b,t,px+dx,py+dy);stats['approach']+=1
                    else:write_pair(b,t,gx,gy);stats['rounded']+=1
                else:stats['hold']+=1
                px,py=pair(b,t)
                for offset in (0xdc,0xe0):
                    hit=lookup(get(b,s+offset))
                    if hit is not None:struct.pack_into('<ffI',b,slot(hit)+0x614,f(px)/128,f(py)/128,0)
    return bytes(b),events,ret,stats
def encode(b,e,ret):
    return b+(word(ret)if ret is not None else b'')+json.dumps(e,separators=(',',':')).encode()
def apply(c,params,red):
    a,cx,args,fp,rate=params;c.entry=a;c.events.clear()
    c.v.mem_write(c.addr[SPEED],word(rate))
    result=c.call(a,cx,args=args,fp=fp,limit=80000)
    area=c.read(BASE-16,SIZE+32)
    check(area[:16]+area[-16:]==red and not c.wrong and c.read(c.addr[SPEED],4)==word(rate),'memory bounds '+repr(c.wrong[:3]))
    return area[16:-16],list(c.events),result if a in (DIFF,STEP)else None
def run(seed,count):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);ref=hashlib.sha256();hs={m:hashlib.sha256()for m in cpus};bad=0;totals=Counter()
        for j in range(count):
            initial,kids=fixture(r,j,src);params=spec_for(r,j,a);red=r.randbytes(32)
            if a==DIFF:initial=paint(initial,ANGLE,fbits(r.choice([PI,-PI,0.,-0.,r.uniform(-440,450)])))
            if a==STEP and j%31==0:
                t=SAT[j%22];v=bytearray(initial)
                put(v,20,0);put(v,t,1);put(v,t+0x104,2);put(v,t+0x100,0);put(v,0x2114,30)
                write_pair(v,t+0x70,1,-1);write_pair(v,t+0x78,0,0);initial=bytes(v)
            post,events,ret,stats=model(initial,kids,params);totals.update(stats);want=encode(post,events,ret);ref.update(want)
            for m,c in cpus.items():
                c.write(BASE-16,red[:16]+initial+red[16:]);actual,e,v=apply(c,params,red)
                value=encode(actual,e,v);hs[m].update(value)
                if value!=want:
                    bad+=1;i=mismatch(value,want)
                    errors.setdefault(h,{}).setdefault(m,dict(case=j,offset=i,return_value=[v,ret],bytes=[value[i:i+12].hex(),want[i:i+12].hex()]if i!=None else None,trace=[e[:5],events[:5]]))
        seen={}
        for m,c in cpus.items():
            def length(p):
                if m=='R':
                    if hex(p)in plan['procedures']:return plan['procedures'][hex(p)]['length']
                    return plan['anchors'][hex(p)]['body']
                return c.img.procs[c.addr[p]][0][1]
            allow=[]
            if a in (RESUME,RECALL,HIDE,STEP):allow=[(i,length(i))for i in (LOOK,ACTION,*LEAVES)]
            if a==HIDE:allow.extend([(CHILD,length(CHILD)),(RECALL,length(RECALL))])
            if a==STEP:allow.append((PORT,1))
            if a==PLACE:allow.append((RESET,length(RESET)))
            seen[m]=c.seen(a,length(a),allow)
        obs[h]=dict(cases=count,failures=bad,paths=totals,models=plan['procedures'][h]['details'].get('models',[]),
            expected=ref.hexdigest(),hashes={m:q.hexdigest()for m,q in hs.items()},blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(observations=obs,summary=dict(roots=len(obs),cases=count*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in obs.values())),differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
