"""Independent EXReigeki initialization, per-frame calls and history.
The circular cancellation consumer runs from the pinned reference on all three CPUs.
Virtual laser contact uses a bounded test target. All animation allocations are real."""
import sys
sys.path[:0]=['/judge','/libpy']
import wk_marker_probe as mk
import wk_ex_children as children
import wk_chargefx_probe as effects
import wk_reigeki_contact as contact_client
from wk_chargefx_probe import *
from wk_marker_probe import SIDES,POOLS,rect,clock,rd,service_writes,first_delta
INIT,TICK=0x53b920,0x53b3a0
PREP,STOP49,ERASE,HIT,SHOT_END,CONTACT,SIGNAL,MAKE,TWEEN,ADVANCE=0x417710,0x4bb7d0,0x4ee770,0x4ee950,0x4eeb30,0x530c60,0x4cb830,0x5200f0,0x402c30,0x4026c0
OBJ=DATA+0x38000;ARG0=OBJ+0xa00;LIST=OBJ+0x1000;NODE=LIST+0x100;UNIT=LIST+0x200;VIRTUAL=LIST+0x340
STORAGE=DATA+0x51000;QTY=96;WIDTH_SIDE=QTY*256
FIELD=0x9000000;SHOT=FIELD+0x60;STRIDE=0x1088;SCAN=FIELD+0x8156d0;NODES=FIELD+0x5800
CONTACT_FN=0x95000000
PI=f(3.1415927410125732)
def record(side,i):return STORAGE+side*WIDTH_SIDE+i*256
def wrap(t):
    for _ in range(34):
        if -PI<=t<=PI:break
        t=f(t+(-2. if t>PI else 2.)*PI)
    return t
def connect(c,retail):
    effects.connect(c);v=c.v
    c.sidebase=c.addr[SIDES+48]-48
    check(c.sidebase==c.addr[SIDES],'base and player differ')
    mk.protect(c,c.sidebase,120)
    v.mem_map(CONTACT_FN,4096,UC_PROT_READ|UC_PROT_EXEC)
    v.mem_map(FIELD,0x6000,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(SCAN&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(c.sidebase,120),(OBJ,0x800),(ARG0,84),(LIST,0x400),
        *((p+0x6410,0x70)for p in POOLS),(STORAGE,2*WIDTH_SIDE),
        (SCAN,0x54),(SHOT,STRIDE*5),(NODES,80)])
    if c.mode!='R':
        # Keep the original consumer at its own link address. Only read-only
        # reference pages below the new image are present, never a changed DLL.
        base=retail.base;end=(SIDES+120+4095)&~4095
        check(base<retail.code_start<retail.code_end<end<=c.img.base,'overlapping field')
        v.mem_map(base,end-base,UC_PROT_READ)
        v.mem_write(base,retail.read(base,end-base))
        v.mem_protect(retail.code_start,(retail.code_end-retail.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
        v.mem_write(ANM,word(POOL))
        v.mem_protect(SPEED&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        def monitor_field(vm,p,n,_):
            sp=vm.reg_read(SP)
            if p==VM:c.callsites.append(('run',vm.reg_read(CX)))
            if p==LOOKUP:c.callsites.append(('lookup',vm.reg_read(CX),rd(c,sp+4)))
            if p==SIGNAL:c.callsites.append(('signal',rd(c,sp+4),rd(c,sp+8)))
        for q in (VM,LOOKUP,SIGNAL):v.hook_add(UC_HOOK_CODE,monitor_field,None,begin=q,end=q)
        def through(vm,p,n,_):
            sp=vm.reg_read(SP);pc=rd(c,sp);a=c.addr[TICK]
            check(a<=pc<a+c.img.procs[a][0][1]and vm.reg_read(CX)==FIELD,'field outside update')
            c.redirects+=1
            vm.reg_write(IP,ERASE)
        p=c.addr[ERASE];v.hook_add(UC_HOOK_CODE,through,None,begin=p,end=p)
    children.install(c,OBJ,retail)
    def after_prepare(vm,p,n,_):
        # Observe only. The constructor itself enforces the bit before its second test.
        check(rd(c,OBJ+0x68)&1 and vm.reg_read(x.UC_X86_REG_ESI)==OBJ,'lost age flag after preparation')
        c.callsites.append(('prepared_clock',rd(c,OBJ+0x68)))
    site=c.addr[INIT]+17
    v.hook_add(UC_HOOK_CODE,after_prepare,None,begin=site,end=site)
    def write(vm,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        value&=(1<<(8*n))-1
        if c.ticket and c.ticket<=p<c.ticket+12:
            c.heap_actions.append((p-c.ticket,n,value))
            return
        if c.lock<=p<c.lock+48:p+=children.GUARD-c.lock
        if p==OBJ+0x778 or STORAGE<=p<STORAGE+2*WIDTH_SIDE and (p-STORAGE)%256==0xc4:
            check(n==4 and value==c.sidebase+60*c.side,'wrong side store')
            value=SIDES+60*c.side
        if c.addr[NOTICE]<=p<c.addr[NOTICE]+0x22f4:p+=NOTICE-c.addr[NOTICE]
        for a,w in ((RNG3,24),(RNG4,24),(SPEED,4),(LOCK,48),(CREATION,48)):
            if c.addr[a]<=p<c.addr[a]+w:p+=a-c.addr[a];break
        c.writes.append((p,n,value))
    def watch(vm,p,n,h):
        sp=vm.reg_read(SP);this=vm.reg_read(CX)
        def arg(i):return rd(c,sp+4+i*4)
        def pt(i):return c.read(arg(i),12).hex()
        def xmm(i):return vm.reg_read(X0+i)&MASK
        if h==PREP:c.callsites.append(('prepare',this,arg(0)))
        if h==STOP49:c.callsites.append(('stop',arg(0)))
        if h==SIGNAL:c.callsites.append(('signal',arg(0),arg(1)))
        if h==ERASE:
            check(this==FIELD and arg(2)==0 and arg(3)==99999 and arg(4)==0,'field ABI')
            c.callsites.append(('erase',pt(0),arg(1),arg(2),arg(3),arg(4)))
        if h==HIT:c.callsites.append(('overlap',(arg(0)-SHOT-0x650)//STRIDE,pt(1),arg(2)))
        if h==SHOT_END:c.callsites.append(('cancel',(this-SHOT)//STRIDE,arg(0)))
        if h==CONTACT:
            check(this==LIST,'foreign laser collection')
            c.callsites.append(('contact',pt(0),xmm(2),arg(2)))
        if h==CONTACT_FN:
            check(rd(c,this)==VIRTUAL,'wrong virtual target')
            c.callsites.append(('target',this,pt(0),arg(1),arg(2),arg(3)))
            vm.reg_write(AX,1);vm.reg_write(SP,sp+20);vm.reg_write(IP,rd(c,sp))
        if h==MAKE:c.callsites.append(('region',this,pt(1),xmm(3),arg(2),arg(3),arg(4)))
        if h in (TWEEN,ADVANCE):c.callsites.append(('time',h,this))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    for h in (PREP,STOP49,ERASE,HIT,SHOT_END,CONTACT,CONTACT_FN,SIGNAL,MAKE,TWEEN,ADVANCE):
        p=h if h in (ERASE,HIT,SHOT_END,CONTACT_FN)else c.addr[h]
        v.hook_add(UC_HOOK_CODE,watch,h,begin=p,end=p)
def field(side,spot):
    t=bytearray(0x54);nodes=bytearray(80);a=bytearray(5*STRIDE)
    put(t,8,NODES);put(t,20,NODES+64);put(t,0x50,SIDES+side*60)
    x0,y0,z=struct.unpack('<3f',spot)
    for i in range(5):
        k=STRIDE*i
        for j,entry in enumerate((SHOT+k,NODES+16*(i+1)if i<4 else 0,NODES+16*(i-1)if i else SCAN+4,SCAN+4)):
            put(nodes,i*16+j*4,entry)
        for x0off,val in [(0x10,0x200),(0x14,int(i==3)),(0x18+0x2c,-1),(0x18+0x4c0,1),(0x1080,side),(0x1084,SIDES+side*60),
                (0x650,fbits(x0+[0,900,0,0,26][i])),(0x654,fbits(y0)),(0x658,fbits(z)),
                (0xfd4,fbits(1.)),(0x674,fbits(1.)),(0x690,-1),(0x1044,[1,1,0,2,2][i])]:
            put(a,k+x0off,val)
    return t,a,nodes
def fixture(seed,j,h,full=False):
    b,g,_=effects.preset(seed,j,ACT);b=list(map(bytearray,b))
    r=keyed(seed,'reigeki/'+hex(h)+'/'+str(j));side=j&1
    d=(45,30,61,90)[j//20%4];a=(0,d//2-1,d//2,d//2+1,d-1,d,d+1,d+30,d+59,d+60)[j//2%10]
    speed=1. if full else r.choice((0.,.5,.99,1.,1.01,1.5,2.))
    paused=not full and h==TICK and j%17==0
    put(b[13],PAUSED-LOCAL+0x140,(r.getrandbits(23)&~0x80000)|paused*0x80000)
    b[6]=word(fbits(speed))
    if h==INIT and not full and j%4==1:put(b[4],16,[17,20,25,35,65][j//4%5])
    pos=mk.position(j,r);player=b[15];put(player,0x44,ORIGIN)
    owner=bytearray(r.randbytes(0x800));arg=bytearray(r.randbytes(84))
    arg[:12]=pos;put(arg,0x3c,side)
    b[14]=bytearray(rect.queue(r,j,49))
    if full:
        for i in range(12):put(b[14],28+i*520,MASK);put(b[14],32+i*520,0)
    put(owner,0,children.REAL_TABLE);put(owner,0x698,0);put(owner,0x6ac,0)
    if full:put(arg,0x50,int(j%4>1))
    if h!=INIT:
        clock(owner,0x58,a);put(owner,0x6c,d);owner[0x70:0x7c]=pos
        phase=r.choice((-PI,PI,-2*PI,2*PI,r.uniform(-6,6)))
        put(owner,0x770,fbits(phase));put(owner,0x774,side);put(owner,0x778,SIDES+side*60)
        for t,i in enumerate((1,2,5)):
            o=mark(i);handle=(0x1209+i)<<16|i
            put(b[0],o+0x4d8,handle);b[0][o+0x644]=1
            for off in (0x604,0x454,0x540):put(b[0],o+off,0)
            put(owner,0x77c+t*4,(handle,0,handle^65536,handle)[(j+t)%4])
        v=0x788;fall=a>=d//2
        for t,z in enumerate(([64.,0.]if fall else [0.,64.])+[0.,0.,0.]):put(owner,v+t*4,fbits(z))
        clock(owner,v+20,a-d//2 if fall else a)
        put(owner,v+40,d//2);put(owner,v+44,1)
    sides=bytearray(r.randbytes(120));pools=[];records=bytearray(2*WIDTH_SIDE)
    for s in (0,1):
        for k,x1 in [(0,FIELD),(4,PLAYER),(20,LIST),(48,POOLS[s])]:put(sides,60*s+k,x1)
        pool=bytearray(0x70);live=POOLS[s]+0x6414;spare=POOLS[s]+0x643c
        for k,x1 in [(0,(s<<16)|(0xffff if j%5==0 else 73)),(20,live),(48,record(s,0)+4),(60,record(s,QTY-1)+4),(0x6c,s)]:put(pool,k,x1)
        pools.append(pool)
        for i in range(QTY):
            at=record(s,i);k=at-STORAGE
            for t,v in enumerate((0,at,at+260 if i<QTY-1 else 0,at-252 if i else spare,spare,r.getrandbits(32))):put(records,k+4*t,v)
            put(records,k+0x8c,r.getrandbits(32));put(records,k+0x88,r.getrandbits(32))
    lasers=bytearray(0x400);count=j%4
    put(lasers,20,NODE if count else 0);put(lasers,32,NODE+(count-1)*16 if count else LIST+16)
    put(lasers,VIRTUAL-LIST+48,CONTACT_FN)
    for i in range(count):
        add=NODE-LIST+i*16;item=UNIT+i*0x40
        put(lasers,add,item);put(lasers,add+4,NODE+(i+1)*16 if i+1<count else 0)
        put(lasers,item-LIST,VIRTUAL);put(lasers,item-LIST+28,1 if (j+i)%3==0 else 0)
    b.extend([sides,owner,arg,lasers,*pools,records,*field(side,pos)])
    parent=children.make(r,j,side)
    for i in range(2):put(sides,i*60+56,children.meter(i))
    put(parent,0x64,0);put(parent,0x70,children.PARENT+0x60)
    parent[0x74:0x88]=bytes(20)
    b.extend([parent,LOCK_INIT])
    d=dict(h=h,j=j,side=side);state=tuple(map(bytes,b))
    if h==children.FINISH:state=children.retire_seed(state,d,OBJ,r)
    return state,g,d
def physical(c,state,d,entering):
    b=list(state);side=d['side'];p=60*side
    src,dst=(SIDES+p,c.sidebase+p)if entering else(c.sidebase+p,SIDES+p)
    def move(i,at):
        check(get(b[i],at)==src,'foreign side '+str((i,at,get(b[i],at),src)))
        b[i]=paint(b[i],at,dst)
    if d['h']!=INIT or not entering:move(17,0x778)
    move(23,0x50)
    for j in range(5):move(24,j*STRIDE+0x1084)
    nodes=bytearray(b[22])
    for off in range(WIDTH_SIDE*side,WIDTH_SIDE*(side+1),256):
        v=get(nodes,off+0xc4)
        if get(nodes,off+0x90):
            check(v==src,'bad circle binding')
            put(nodes,off+0xc4,dst)
        else:check(not v,'side without token')
    b[22]=bytes(nodes)
    return tuple(b)
def run_one(c,b,g,d):
    c.side=d['side'];c.writes=[];c.os.clear();c.redirects=0
    c.live=True;c.routes=[];c.heap_actions=[]
    start_frame(c,physical(c,b,d,True),g)
    if c.mode!='R':
        c.v.mem_write(SIDES,b[16]);c.v.mem_write(SPEED,b[6])
        c.regions.extend([(SPEED,4),(c.ticket,12)])
        c.v.mem_write(c.ticket,word(OBJ)+word(1)+word(0))
    indirect=d.get('indirect',False)
    z=perform(c,dict(addr=children.LOOP if indirect else d['h'],ecx=children.PARENT if indirect else OBJ,args=(ARG0,)if d['h']==INIT else(),clobber=d['j'],limit=800000),1)
    out,events,value=z
    if c.mode!='R':
        check(c.redirects==sum(e[0]=='erase'for e in events) and out[-2]==b[6],'consumer or speed restoration')
        check(out[-1]==word(OBJ)+word(c.live)+word(not c.live),'private release state')
        check(c.heap_actions==([]if c.live else [(8,4,1),(4,4,0)]),'private release writes '+str(c.heap_actions))
        check(c.routes==([e[1]for e in events if e[0]=='child_method']if indirect else []),'slot bypass')
        del c.regions[-2:];out=out[:-2]
    return (physical(c,out,d,False),events,value),tuple(c.writes)
def lifetimes(c):
    return {k:struct.unpack('<h',c.read(c.addr[rect.TIMES]+20*k,2))[0]for k in (44,49)}
def radius_start(buf,first,last,d):
    put(buf,0x788,fbits(first));put(buf,0x78c,fbits(last))
    clock(buf,0x79c,0);put(buf,0x7b0,d//2);put(buf,0x7b4,1)
def assert_init(b,d,actual,paths,times):
    out,ev,ret=actual;side=d['side'];owner=bytearray(b[17]);player=bytearray(b[15])
    paths.update(x[0]for x in ev)
    check(ev[0]==('prepare',OBJ,ARG0) and ev[-1]==('notice',49,0) and
          [t for t in ev if t[0]=='create']==[('create',ORIGIN,20,OBJ+0x70,0,MASK,0)]*3,'role constructor calls')
    check(ret==0 and get(out[1],4)==0 and get(out[3],0x238)==(get(b[3],0x238)+3)&MASK,'animation factory')
    check(out[6:14]==b[6:14]and out[16]==b[16]and out[18:]==b[18:],'field modified at init')
    for ix,stream in ((4,3),(5,4)):
        expected=bytearray(b[ix]);num=ev.count(('next',stream))
        for _ in range(num):
            nxt=get(expected,4)*48271%2147483647;put(expected,4,nxt);put(expected,20,nxt)
        check(out[ix]==expected,'random advances')
    check([x for x in ev if x[0]=='next'][-1]==('next',3),'final stream')
    base=get(out[4],16);value=get(out[4],20)%base
    raw=f(f(f(value)/f(f(f(base)/f(PI*2.))-PI))-PI)
    angle=wrap(raw)
    paths['positive'if raw>PI else'negative'if raw<-PI else'inside']+=1
    paths['small_range' if base!=0xffff00 else 'standard_range']+=1
    check(ev[1]==('prepared_clock',get(b[17],0x68)|1),'base clock result')
    owner[4:88]=b[18];clock(owner,0x58,0);put(owner,0x6c,45);owner[0x70:0x7c]=b[18][:12]
    owner[0x128:0x138]=word(OBJ)+bytes(12);put(owner,0x774,side);put(owner,0x778,SIDES+60*side);put(owner,0x770,fbits(angle))
    epoch=get(b[2])
    for k,i in enumerate((4,6,7)):
        epoch=((epoch+1)&65535)or 1
        handle=(epoch<<16)|i
        check(get(out[0],mark(i)+0x4d8)==handle and out[0][mark(i)+0x644],'handle ownership')
        put(owner,0x77c+k*4,handle)
    radius_start(owner,0.,64.,45);clock(player,0x2074,40)
    notice=rect.expected_queue(b[14],49,0,times,paths)
    for index,want in ((17,owner),(15,player),(14,notice)):
        check(want==out[index],'init region and first difference '+str((index,mismatch(want,out[index]))))
    check(get(out[2])==epoch,'epoch')
    for k,name in [(0x68,'age'),(0x7ac,'radius')]:paths[name+('_set'if get(b[17],k)&1 else'_new')]+=1
    paths['protected'if get(b[15],0x2084)&1 else'protect_reset']+=1
def advance_clock(buf,k,speed):
    current=signed(get(buf,k+4));frac=single(get(buf,k+8));unit=f(.99)<speed<f(1.01)
    value=f(frac+(1. if unit else speed))
    put(buf,k,current);put(buf,k+4,current+1 if unit else int(value));put(buf,k+8,fbits(value));put(buf,k+12,0)
def expected_radius(owner,speed):
    total=get(owner,0x7b0);end=single(get(owner,0x78c))
    if total:
        advance_clock(owner,0x79c,speed)
        if signed(get(owner,0x7a0))>=total:
            clock(owner,0x79c,total);put(owner,0x7b0,0);total=0
    if not total:return end
    origin=single(get(owner,0x788));t=f(single(get(owner,0x7a4))/total)
    value=f(f(f(end-origin)*f(t*t))+origin);put(owner,0x798,fbits(value))
    return value
def check_tick(b,d,actual,paths,times):
    out,ev,result=actual;side=d['side'];owner=bytearray(b[17]);q=bytearray(b[14])
    age=get(owner,0x5c);duration=get(owner,0x6c);paused=get(b[13],PAUSED-LOCAL+0x140)&0x80000
    if paused or age>=duration+60:
        check(out==b and ev==(('child_method',TICK),) and result==MASK,'stopped EX updated')
        paths['paused'if paused else 'expired']+=1
        return
    check(result==0 and out[1:14]==b[1:14] and out[15:17]==b[15:17] and out[18]==b[18],'unrelated update')
    paths.update(x[0]for x in ev)
    speed=single(get(b[6]));early=age<duration
    handles=struct.unpack_from('<3I',owner,0x77c)
    if age==duration:
        stop=[e for e in ev if e[0]in ('stop','signal','notice')][:5]
        pan=(520 if side else -520)&MASK
        check(stop==[('signal',h,1)for h in handles]+[('stop',49),('notice',44,pan)],'threshold signal or stopped channel')
        for i in range(12):
            o=28+i*520
            if signed(get(q,o))<0 or get(q,o)==49:put(q,o,49);put(q,o+4,MASK);break
        q=rect.expected_queue(q,44,pan,times,Counter());paths['threshold']+=1
    if age==duration//2:
        radius_start(owner,64.,0.,duration);paths['reverse']+=1
    radius=expected_radius(owner,speed)
    phase=single(get(owner,0x770));cx,cy,cz=struct.unpack_from('<3f',owner,0x70)
    points=[]
    for i,h in enumerate(handles):
        angle=wrap(f(phase+f(PI*2.*i/3.)))
        spot=struct.pack('<3f',cx+f(math.cos(angle)*radius),cy+f(math.sin(angle)*radius),cz+0.)
        points.append(spot.hex())
        if h and get(b[0],mark(h&65535)+0x4d8)==h:
            paths['present']+=1;o=mark(h&65535)+0x614
            check(out[0][o:o+12]==spot,'ring point '+str((i,age,radius,phase,spot.hex(),out[0][o:o+12].hex())))
        else:paths['absent']+=1
    put(owner,0x770,fbits(wrap(f(phase+f(f(PI/180.)*10.)))));advance_clock(owner,0x58,speed)
    check(out[17]==owner and q==out[14],'role or notice update '+str((age,mismatch(owner,out[17]),mismatch(q,out[14]))))
    paths['early'if early else 'late']+=1
    paths['scaled'if speed!=1. else'normal']+=1
    width=fbits(64. if early else 128.+(age-duration)*64//60)
    issued=not early or age%5==0
    targets=[UNIT+i*64 for i in range(d['j']%4)if(d['j']+i)%3!=0]
    flow=[];id=get(b[20+side]);tally=0
    for point in points[:3 if early else 1]:
        flow.extend([('erase',point,width,0,99999,0),('contact',point,width,1)])
        flow.extend(('target',x1,point,width,0,1)for x1 in targets)
        if issued:
            flow.append(('region',POOLS[side],point,fbits(64.),0 if early else fbits(1.),1 if early else 24,4 if early else 1))
            at=get(b[20+side],48)-4-STORAGE+256*tally
            check(out[22][at+52:at+64].hex()==point and get(out[22],at+0x90)==id and
                  get(out[22],at+0x80)==(1 if early else 24)and get(out[22],at+0x98)==(4 if early else 1),'emitted circle')
            id=(side<<16)|(((id+1)&65535)or 1);tally+=1
    orders=[t for t in ev if t[0] in ('erase','contact','target','region')]
    check(orders==flow,'field, laser or circle '+repr(first_delta(flow,orders))[:278])
    check(get(out[20+side])==id and out[21-side]==b[21-side]and out[25]==b[25],'pool drift')
    check([x for x in ev if x[0]=='time'and x[2]==OBJ+0x58]==[('time',ADVANCE,OBJ+0x58)],'age path')
    cancelled=[t[1]for t in ev if t[0]=='cancel']
    check(get(out[23],0x38)==get(b[23],0x38)+len(cancelled)and out[23][24:44]==bytes(20),'cancellation total or cursor')
    check(set(cancelled)<=set((0,4)) and len(cancelled)==len(set(cancelled)),'protected projectile')
    for i in range(5):
        at=STRIDE*i+0x1044
        check(get(out[24],at)==(4 if i in cancelled else get(b[24],at)),'real projectile status')
    return tally
def direct(seed,n):
    plan,cs=start()
    for c in cs.values():connect(c,cs['R'].img)
    times=lifetimes(cs['R']);bad={};obs={}
    for h in (INIT,TICK,children.FINISH):
        lengths={m:plan['procedures'][hex(h)]['length']if m=='R'else c.img.procs[c.addr[h]][0][1]for m,c in cs.items()}
        hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[h],end=c.addr[h]+lengths[m]-1)for m,c in cs.items()}
        paths=Counter();hashes,writes=({m:hashlib.sha256()for m in cs}for _ in range(2));expected=hashlib.sha256()
        for j in range(n):
            b,g,d=fixture(seed,j,h);paths['side'+str(d['side'])]+=1
            for m,c in cs.items():
                try:
                    z,w=run_one(c,b,g,d);hashes[m].update(trace_hash(z));writes[m].update(repr(w).encode())
                    if m=='R':
                        ref=z;rw,taken=children.projection(w,c.os);expected.update(repr(rw).encode());paths['os_lock_pairs']+=taken
                        if h==children.FINISH:children.end_check(b,z,paths,OBJ)
                        else:(assert_init if h==INIT else check_tick)(b,d,z,paths,times)
                    elif z!=ref or w!=rw:
                        r=bad.setdefault(hex(h),{}).setdefault(m,dict(n=0,case=j,state=reason(ref,z),
                             events=first_delta(ref[1],z[1])if ref[1]!=z[1]else None,writes=first_delta(rw,w)if rw!=w else None))
                        r['n']+=1
                except Exception as exc:raise ValueError(f'{h:x} {m} {j} {exc}')from exc
        blocks={}
        for m,c in cs.items():c.v.hook_del(hooks[m]);blocks[m]=c.seen(h,lengths[m])
        labels=['thread id and SRW services, three real template instantiations']if h==INIT else ['real reference projectile path, controlled laser contact slot 12']
        if h==children.FINISH:labels=['actual slot 0, uncontended lock, no dynamic subobject release, modeled allocation service']
        obs[hex(h)]=dict(cases=n,blocks=blocks,paths=paths,models=labels,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
            expected=hashes['R'].hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},writes={m:v.hexdigest()for m,v in writes.items()},
            with_private_lock=expected.hexdigest(),failures=sum(t['n']for t in bad.get(hex(h),{}).values()))
    count=2048 if n>=192 else n
    obs[hex(CONTACT)]=contact_client.replay(seed,count)
    obs[hex(children.LOOP)],failed=children.controlled(seed,n);bad.update(failed)
    return dict(summary=dict(cases=4*n+count,roots=5,invocations=3*(count+n)+sum(c.calls for c in cs.values()),failures=sum(t['failures']for t in obs.values())),
                observations=obs,differences=bad)
def history(seed,n):
    _,cs=start()
    for c in cs.values():connect(c,cs['R'].img)
    counts=Counter();digests={m:hashlib.sha256()for m in cs}
    for j in range(n):
        b,g,d=fixture(seed,j,INIT,True)
        side=d['side'];index=20+side
        for m,c in cs.items():
            rows=[];stats=Counter()
            def step(src,h=TICK,validate=False):
                out,w=run_one(c,src,g,dict(d,h=h,indirect=h==TICK))
                if m=='R':w,_=children.projection(w,c.os)
                sig=trace_hash(out)+hashlib.sha256(repr(w).encode()).digest()
                digests[m].update(sig)
                if validate:
                    if h==INIT:assert_init(src,d,out,stats,lifetimes(c))
                    elif get(src[17],0x5c)>=105:
                        children.end_check(src,out,stats,OBJ,True)
                        stats['expired']+=1;counts['disposed']+=1
                    else:check_tick(src,d,out,stats,lifetimes(c))
                # The fixture links a newly initialized child as the only list member.
                # The subsequent removal must be performed by the image.
                return (children.arm(out[0],OBJ)if h==INIT else out[0]),sig
            first,ini=step(b,INIT,True)
            current=first
            for i in range(106):
                if i==22:mid=current
                current,sig=step(current,validate=True);rows.append(sig)
                if i==0:one=current
            end=current
            check(get(end[17],0x5c)==105 and get(end[23],0x38)==2 and get(end[22],side*WIDTH_SIDE+86*256+0x90)and
                  not get(end[22],side*WIDTH_SIDE+87*256+0x90),'incomplete tenure')
            check(stats['region']==87 and stats['contact']==stats['erase']==195 and stats['stop']==stats['reverse']==stats['expired']==1 and
                  stats['cancel']==2 and stats['early']==45 and stats['late']==60,'step scope')
            check(stats['destructed']==1 and not get(end[26],0x64)and get(end[26],0x70)==children.PARENT+0x60
                and not any(end[17][0x77c:0x788])and get(end[17])==children.BASE_TABLE,'role not released')
            counts.update(dict(updated=105,regions=87,cancelled=2,expired=1))
            for k in ('submitted','settled','full'):counts[k]+=stats[k]
            wrong,diff=step(first[:6]+(word(fbits(.5)),)+first[7:])
            check(diff!=rows[0]and get(wrong[17],0x5c)==0!=get(one[17],0x5c),'speed prediction')
            lost,sig=step(first[:24]+(paint(first[24],0x1044,get(wrong[24],0x1044)),)+first[25:])
            check(sig!=rows[0]and get(lost[23],0x38)==1,'undetected projectile omission')
            counts['omitted_projectile']+=1
            lost,sig=step(first[:index]+(paint(first[index],0,get(wrong[index])),)+first[index+1:])
            check(sig!=rows[0]and get(lost[22],side*WIDTH_SIDE+0x90)!=get(one[22],side*WIDTH_SIDE+0x90),'undetected serial omission')
            counts['omitted_generation']+=1
            lost,sig=step(first[:17]+(paint(first[17],0x770,get(wrong[17],0x770)),)+first[18:])
            check(sig!=rows[0]and lost[0]!=one[0],'undetected angle omission')
            counts['omitted_phase']+=1
            current=mid
            for i in range(22,106):
                current,sig=step(current)
                check(sig==rows[i],'midpoint trace '+str(i))
            check(current==end,'midpoint end');counts['midpoint']+=1
            current,sig=step(b,INIT)
            check(sig==ini and current==first,'initialization changed')
            for i in range(106):
                current,sig=step(current)
                check(sig==rows[i],'replay step '+str(i))
            check(current==end,'end state');counts['corrected']+=1
        check(len(set(q.hexdigest()for q in digests.values()))==1,'history disagreement '+str(j))
    hashes={m:q.hexdigest()for m,q in digests.items()}
    return dict(summary=dict(cases=n,windows=n,roots=4,invocations=sum(c.calls for c in cs.values()),failures=0),
                history=counts,hashes=hashes,expected=hashes['R'],differences={})
if __name__=='__main__':
    mode=sys.argv[3]
    check(mode in ('direct','history'),'unknown mode')
    print(json.dumps((direct if mode=='direct'else history)(sys.argv[1],int(sys.argv[2]))))
