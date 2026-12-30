"""Follow EX charge, slot 10 requests, pattern selection, slot acquisition and slot 2/5 retirement.
Slot 10, child callbacks and 54E960 are observed at their ABI. Only the original OS and process
allocation endpoints are replaced. Normal return, uncontended locks and one dynamic allocation.
The model computes full mutable state independently of all three images."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
import wk_attack_probe as start_case
BOOT,QUEUE=0x54f340,0x40e330
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from paired_effects import LOCKS,ENTER,LEAVE,THROW,NEXT,NEW,FILL,SERVICE,LOCK_INIT
WAVES={0x424000:(0x5a938c,0x424320,0x59f080,128,32,50,60),0x426ba0:(0x5a9504,0x426ec0,0x59f530,128,32,80,180),0x42cb50:(0x5a9800,0x42ce70,0x59fe90,140,224,100,200)}
SCHEDULE,TAKE,INIT,RESET,BEGIN,CHILD,TICK,ALLOC=0x54f990,0x54f150,0x42f020,0x4111e0,0x54e960,0x50d640,0x4026c0,0x4d6b50
GROUP=(*WAVES,SCHEDULE,TAKE,INIT)
RNG,LEVEL,SIDES,SPEED,SPEED_PTR=0x5c6620,0x62b250,0x5d1a60,0x5c6418,0x596da0
BASE=DATA+0x100;ROLE=BASE+0x40;METER=BASE+0x200;SENDER=BASE+0x450
VT=BASE+0x500;CH=BASE+0x600;BANK=BASE+0xa00;OTHER=BASE+0xc00
RULES=BASE+0xe00;SPECS=BASE+0x1200;PLAYER=BASE+0x2000
POOL=PLAYER+0x22f8;ACTIVE=POOL+0x1283c;FREE=POOL+0x12864;SERIAL=POOL+0x1288c
HEAP=BASE+0x17600;UNIT=BASE+0x17900;SIZE=0x17b00
SLOT_WIDTH=0x128
SPAWN,STEP,RETIRE=SERVICE+0x180,SERVICE+0x1a0,SERVICE+0x1c0
THREAD,ACQUIRE,RELEASE='GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive'
def fp(x):return single(fbits(x))
def rd(c,p):return get(c.read(p,4))
def load4(b,p):return get(b,p-BASE)
def set4(b,p,v):put(b,p-BASE,v)
def vector(b,p):return b[p-BASE:p-BASE+12]
def extents(c,plan,a):
    return plan['procedures'][hex(a)]['length']if c.mode=='R'else c.img.procs[c.addr[a]][0][1]
def configure(c,plan):
    c.v.hook_del(c.hook);v=c.v
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0x24,word(41))
    v.mem_map(SERVICE,4096,UC_PROT_READ|UC_PROT_EXEC)
    c.locks={c.addr[h]:h for h in LOCKS}
    c.arena=None if c.mode=='R'else c.img.symbols['_arena']
    c.system=Counter();c.held=set();c.booted=False
    c.mutable={h:(c.addr[h],size)for h,size in [(SPEED,4),(RNG,24),(LEVEL,4),*( (k,48)for k in LOCKS)]}
    for addr,n in [*c.mutable.values(),(c.addr[SIDES],120),*(([(c.arena,12)])if c.arena else [])]:
        check(addr>=c.img.code_end,'mutable data in code')
        v.mem_protect(addr&~4095,((addr+n+4095)&~4095)-(addr&~4095),UC_PROT_READ|UC_PROT_WRITE)
    check(rd(c,c.addr[SPEED_PTR])==c.addr[SPEED],'speed')
    check(c.addr[SIDES]+56==c.addr[SIDES+56],'meter source')
    for a,(table,generator,price,*_)in WAVES.items():
        check(c.read(c.addr[price],16)==b''.join(word(x)for x in (100,90,90,80)),'four price entries')
        check(plan['procedures'][hex(a)]['details']['table']==hex(table),'table bound')
        if c.mode=='R':
            check(all(u in c.img.reloc for u in [table+40,table+44])and rd(c,table+40)==generator and rd(c,table+44)==a,'generator and update')
    def finish(v,sp,value,pop):
        pc=rd(c,sp);check(c.img.code(pc),'service return')
        v.reg_write(AX,value&MASK);v.reg_write(SP,sp+4+pop*4);v.reg_write(IP,pc)
    def api(v,p,n,name):
        sp=v.reg_read(SP);c.system[name]+=1
        if name==THREAD:return finish(v,sp,41,0)
        lock=rd(c,sp+4)-8
        check(lock in c.locks,'unknown mutex')
        if name==ACQUIRE:
            check(lock not in c.held,'duplicate acquisition');c.held.add(lock)
        else:check(lock in c.held,'release without ownership');c.held.remove(lock)
        finish(v,sp,0,1)
    if c.mode=='R':
        for i,name in enumerate([THREAD,ACQUIRE,RELEASE]):
            (slot,)=[x for x,y in c.img.imports.items()if y==('kernel32.dll',name)]
            addr=SERVICE+i*32;v.mem_write(slot,word(addr));v.hook_add(UC_HOOK_CODE,api,name,begin=addr,end=addr)
    def visit(vm,p,n,a):
        sp=vm.reg_read(SP);this=vm.reg_read(CX)
        def args(q):return tuple(struct.unpack('<'+'I'*q,c.read(sp+4,q*4)))
        if a in (ENTER,LEAVE):
            c.trace.append(('lock' if a==ENTER else 'unlock',c.locks[rd(c,sp+4)]))
        elif a==NEXT:
            check(this==c.addr[RNG],'wrong RNG')
            c.trace.append(('draw',rd(c,this+4)))
        elif a==NEW:
            count=rd(c,sp+4)
            check(not c.used and count==SLOT_WIDTH and c.read(c.addr[LOCKS[0]]+40,8)==word(41)+word(1),'invalid request')
            c.trace.append(('reserve',count));c.used=count
            if c.mode=='R':finish(vm,sp,HEAP,0)
        elif a==FILL:
            dest,fill,size=args(3)
            check((dest,fill,size)==(HEAP+16,0,SLOT_WIDTH-16)and not c.filling,'bad clear')
            c.trace.append(('fill',dest,size));c.filling=True
        elif a==INIT:
            if c.filling:
                check(this==HEAP and c.erased==set(range(HEAP+16,HEAP+SLOT_WIDTH)) and not any(c.read(HEAP+16,SLOT_WIDTH-16)),'clear did not cover buffer')
                c.filling=False
            c.trace.append(('init',this))
        elif a==RESET:c.trace.append(('motion',this))
        elif a==TAKE:c.trace.append(('acquire',this))
        elif a==ALLOC:c.trace.append(('allocation',*args(2)))
        elif a==SCHEDULE:c.trace.append(('schedule',this,*map(signed,args(3))))
        elif a==BEGIN:
            key,tick,center,source,side=args(5)
            c.trace.append(('start',this,key,signed(tick),center,source,side,rd(c,this+16)))
            # Old ABI samples stop at this exact call on all three images.
            # References, arguments and the state of the issuing caller are compared.
            pc=rd(c,sp)
            check(c.addr[SCHEDULE] < pc < c.addr[SCHEDULE]+extents(c,plan,SCHEDULE),'shot caller')
            check(c.read(pc-5,1)==bytes([0xe8]) and (pc+rd(c,pc-4))&MASK==c.addr[BEGIN],'shot destination')
            finish(vm,sp,0,5)
        elif a==TICK:c.trace.append(('age',this))
        elif a==CHILD:c.trace.append(('children',this))
        elif a in [SPAWN,STEP,RETIRE]:
            if a==SPAWN:
                param=rd(c,sp+4);check(this==SENDER and STACK-65536<=param<=STACK-84,'EX generation arguments')
                c.trace.append(('submit',this,c.read(param,84).hex()))
                finish(vm,sp,0,1)
            else:
                check(this in [CH+i*0x90 for i in range(3)],'unknown EX child')
                value=rd(c,this+0x58)if a==STEP else 0
                c.trace.append(('update' if a==STEP else 'retire',this,value))
                finish(vm,sp,value,0)
            vm.reg_write(CX,0xbbccdd01);vm.reg_write(DX,0x33445506)
        elif a==THROW:raise AssertionError('throw on normal input')
        check(len(c.trace)<512,'unexpected event loop')
    for a in (ENTER,LEAVE,NEXT,NEW,FILL,TAKE,INIT,RESET,SCHEDULE,BEGIN,TICK,CHILD,ALLOC,SPAWN,STEP,RETIRE,THROW):
        p=a if a in (SPAWN,STEP,RETIRE)else c.addr[0x4633bd if a==NEW and c.mode!="R" else a]
        v.hook_add(UC_HOOK_CODE,visit,a,begin=p,end=p)
    def record(v,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        val&=(1<<(n*8))-1
        if c.filling:
            check(HEAP+16<=p and p+n<=HEAP+SLOT_WIDTH and val==0,'fill escaped')
            c.erased.update(range(p,p+n));c.fills.append((p,n,val))
            return
        if c.arena and p==c.arena+8 and n==4:
            check(val==c.used==SLOT_WIDTH and not c.allocated,'private reserve');c.allocated=True
            return
        if not BASE<=p<=BASE+SIZE-n:
            maps=[orig+p-q for orig,(q,z)in c.mutable.items()if q<=p<=q+z-n]
            check(len(maps)==1,'unexpected write '+hex(p))
            p=maps[0]
        if c.booted and (p==POOL+0x1293c or POOL<=p<POOL+0x12800 and (p-POOL)%SLOT_WIDTH==0x124):
            check(val in (c.addr[SIDES],c.addr[SIDES]+60)and n==4,'slot context')
            val=SIDES+(val-c.addr[SIDES])
        c.writes.append((p,n,val))
    v.hook_add(UC_HOOK_MEM_WRITE,record)
def restore(c,fixture):
    raw,rng,index,speed,used=fixture
    check(not c.held,'lock held at restore')
    side=load4(raw,ROLE+0xcc);check(side<=1,'bad side')
    b=bytearray(raw)
    for dest in [ROLE+0xd0,POOL+0x1293c]:
        check(load4(b,dest)==SIDES+side*60,'bad input side')
        set4(b,dest,c.addr[SIDES]+side*60)
    if c.booted:
        for q in range(POOL+0x124,POOL+0x12800,SLOT_WIDTH):
            check(load4(b,q)==SIDES+side*60,'wrong saved slot context')
            set4(b,q,c.addr[SIDES]+side*60)
    c.write(BASE,b);s=bytearray(120);put(s,side*60+4,PLAYER);put(s,side*60+56,METER)
    c.v.mem_write(c.addr[SIDES],bytes(s))
    for h,data in [(RNG,rng),(LEVEL,word(index)),(SPEED,word(fbits(speed))),*((k,LOCK_INIT)for k in LOCKS)]:
        c.v.mem_write(c.addr[h],data)
    if c.arena:c.v.mem_write(c.arena,word(HEAP)+word(SLOT_WIDTH)+word(used))
    c.used=used;c.v.mem_write(0,word(MASK))
def execute(c,a,call):
    c.trace=[];c.writes=[];c.system.clear();c.filling=False;c.erased=set();c.fills=[];c.allocated=False
    before=c.used
    ret=c.call(a,**call,limit=260000)
    check(rd(c,0)==MASK and not c.held and all(c.read(p,48)==LOCK_INIT for p in c.locks),'locks or SEH')
    check(not c.filling and bool(c.erased)==bool(c.used-before),'incomplete allocation')
    if c.arena:check(rd(c,c.arena)==HEAP and rd(c,c.arena+4)==SLOT_WIDTH and rd(c,c.arena+8)==c.used and c.allocated==bool(c.used-before),'heap')
    out=bytearray(c.read(BASE,SIZE));side=load4(out,ROLE+0xcc)
    for pos in (ROLE+0xd0,POOL+0x1293c):
        check(load4(out,pos)==c.addr[SIDES]+side*60,'changed context')
        set4(out,pos,SIDES+side*60)
    if c.booted:
        for q in range(POOL+0x124,POOL+0x12800,SLOT_WIDTH):
            check(load4(out,q)==c.addr[SIDES]+side*60,'changed slot context')
            set4(out,q,SIDES+side*60)
    state=(bytes(out),c.read(c.addr[RNG],24),signed(rd(c,c.addr[LEVEL])),single(rd(c,c.addr[SPEED])),c.used)
    return state,tuple(c.trace),ret,tuple(c.writes),dict(c.system),tuple(c.fills)
def fixture(seed,j,a):
    r=keyed(seed,hex(a)+'|shots|'+str(j))
    b=bytearray(r.randbytes(SIZE))
    def w(p,v):set4(b,p,v)
    side=j&1;focused=(j//2)%2
    w(ROLE+0xcc,side);w(ROLE+0xd0,SIDES+60*side)
    w(POOL+0x12938,side);w(POOL+0x1293c,SIDES+60*side)
    w(PLAYER+0x2070,focused)
    w(PLAYER+0x2238,OTHER);w(POOL+0x1290c,BANK)
    w(METER+0x18,SENDER);w(SENDER,VT);w(VT+40,SPAWN)
    w(VT+8,STEP);w(VT+20,RETIRE)
    w(METER+0x40,0xf0+side)
    b[METER-BASE+0x1d4:METER-BASE+0x1e0]=struct.pack('<fff',r.uniform(-190,190),r.uniform(0,418),r.uniform(-3,3))
    index=(-1,0,1,2,3)[j%5];cost=(100,90,90,80)[max(0,index)]
    charge=[-1,0,cost-1,cost,cost*2+7,cost*4+13,cost*3,cost*6][(j//2+j//9)%8]
    cap=(j//3)%5;count=(j//7)%3
    w(METER+0x1c,charge);w(METER+0x38,cap);w(METER+0x3c,count)
    first=(0,1,98,99,100)[(j//3)%5]
    for i in range(100):w(METER+0x44+4*i,i+1 if i<first else 0)
    nch=(j//3)%4;depth=(j//7)%4
    w(ROLE+0x84,depth);w(ROLE+0x74+depth*4,CH if j%5==1 else 0)
    w(ROLE+0x64,CH+0x60 if nch else 0)
    for i in range(nch):
        p=CH+0x90*i
        w(p,VT);w(p+0x54,int((j+i)%4==2));w(p+0x58,(0,1,MASK)[(j+i)%3])
        w(p+0x60,p);w(p+0x64,p+0xf0 if i+1<nch else 0)
    boost=(j//5+j//11)&1;short,long=WAVES.get(a,WAVES[0x424000])[-2:]
    length=long if boost else short
    age=(-2,-1,0,1,4,length-2,length-1,length,length+1,length+9,length+10,length+11)[j%12]
    w(ROLE+0x88,age-1);w(ROLE+0x8c,age)
    w(ROLE+0x90,fbits(age+(.25 if j%3==0 else 0)));w(ROLE+0x94,(j//3)%2)
    w(ROLE+0x98,(j//12+j//3)&3);w(ROLE+0xdc,boost);w(ROLE+0xe0,r.randrange(9))
    group=(0,3,7,9,10,11,14)[j%7];selected=group+5 if focused and group<10 else group
    w(ROLE+0xd8,group);w(BANK+0xf0+4*selected,RULES);w(OTHER+0xf0+4*selected,SPECS)
    # Keep lookup tables separate. An incorrect choice of player or pool bank is observable.
    fire=j%11;nr=[0,1,1,2,3,1,1,3,2,2,4][fire]
    for i in range(nr+1):
        rule=RULES+i*120;spec=SPECS+i*120
        period,phase,alt,alt_phase=[
            (0,0,0,0),(2,0,0,0),(3,1,0,0),(2,0,3,2),(2,1,3,0),(0,0,1,1),(1,0,0,0)
        ][(j+i)%7]
        if fire in (1,5):period=0
        for off,val in [(0,period if i<nr else -1),(1,phase),(0x32,alt),(0x33,alt_phase),(0x28,(0,1,0x12,0x83)[(i+j)%4])]:
            b[rule-BASE+off]=val&255
        b[spec-BASE+0x29]=(1,2,2)[(i+j)%3]
        w(spec+0x38,i);w(POOL+0x12894+4*i,int((j+i)%3==2))
    serial=(1,0xfffe,0xffff,0,0x7fff)[j%5]|(side<<16)
    w(SERIAL,serial)
    avail=[0,1,3,4][j%4] if a==TAKE else (0 if nr<2 and j%3==1 else 5)
    live=(j//3)%3
    for head,base,number in [(FREE,POOL,avail),(ACTIVE,POOL+8*SLOT_WIDTH,live)]:
        w(head,0);w(head+4,base if number else 0);w(head+8,0);w(head+12,0)
        w(head+16,base+(number-1)*SLOT_WIDTH if number else head)
        for i in range(number):
            slot=base+i*SLOT_WIDTH
            w(slot,slot);w(slot+4,slot+SLOT_WIDTH if i+1<number else 0)
            w(slot+8,slot-SLOT_WIDTH if i else head);w(slot+12,head)
    if a==TAKE and avail and j%7==2:w(POOL+12,0)
    if a==TAKE and avail and j%13==1:w(POOL+8,0)
    speed=(1.,.5,1.5,2.,.99,1.01,0.)[(j//4)%7]
    rng=bytearray(r.randbytes(24))
    put(rng,4,r.randrange(1,0x7fffffff));put(rng,16,(0x10000,0x101,0xffff00,0x40001,0x80000001)[(j//6)%5])
    if a==INIT:call=dict(ecx=UNIT)
    elif a==TAKE:call=dict(ecx=POOL)
    elif a==SCHEDULE:call=dict(ecx=POOL,args=(j%37,(j*3+2)%23,group))
    else:call=dict(ecx=ROLE)
    call['clobber']=j
    return (bytes(b),bytes(rng),index,fp(speed),0),call
def model(state,a,call,paths):
    mem,rng,index,speed,used=state
    b=bytearray(mem);stream=bytearray(rng);trace=[]
    def read(p):return load4(b,p)
    def integer(p):return signed(read(p))
    def putw(p,x):set4(b,p,x)
    def initialize(p):
        trace.extend([('init',p),('motion',p+0x54)])
        pad=b[p-BASE+0x115:p-BASE+0x118]
        b[p-BASE:p-BASE+SLOT_WIDTH]=bytes(SLOT_WIDTH)
        b[p-BASE+0x115:p-BASE+0x118]=pad
        putw(p+0xa4,1);putw(p+0x118,0x1000000)
    def acquire():
        nonlocal used
        trace.append(('acquire',POOL))
        node=read(FREE+4);serial=read(SERIAL);new=not node
        if node:
            paths['reuse']+=1
            nxt,prev,owner=(read(node+k)for k in (4,8,12))
            if owner and read(owner+16)==node:putw(owner+16,prev);paths['tail']+=1
            if nxt:putw(nxt+8,prev)
            if prev:putw(prev+4,nxt)
            for k in (4,8,12):putw(node+k,0)
        else:
            check(not used,'second dynamic reservation');paths['fresh']+=1
            used=SLOT_WIDTH;node=HEAP
            trace.extend([('allocation',SLOT_WIDTH,4),('lock',LOCKS[0]),('reserve',SLOT_WIDTH),('unlock',LOCKS[0]),('fill',HEAP+16,SLOT_WIDTH-16)])
            b[node-BASE+16:node-BASE+SLOT_WIDTH]=bytes(SLOT_WIDTH-16)
            initialize(node);putw(node,node)
        old=read(ACTIVE+4)
        if old:putw(node+4,old);putw(old+8,node);paths['prepend']+=1
        putw(ACTIVE+4,node);putw(node+8,ACTIVE);putw(ACTIVE+12,ACTIVE)
        if read(ACTIVE+16)==ACTIVE:putw(ACTIVE+16,node)
        obj=read(node)
        putw(obj+16,serial|(read(obj+0x118)if new else 0))
        nxt=((serial+1)&65535)or 1
        if serial&65535==65535:paths['wrap']+=1
        putw(SERIAL,(read(POOL+0x12938)<<16)|nxt)
        return obj
    def schedule(tick,sub,group):
        trace.append(('schedule',POOL,tick,sub,group))
        if read(PLAYER+0x2070)and group<10:group+=5;paths['focused']+=1
        source=read(read(POOL+0x1290c)+0xf0+group*4)
        for i in range(8):
            entry=source+i*120
            def byte(off):return struct.unpack_from('<b',b,entry-BASE+off)[0]
            period=byte(0)
            if period<0:return
            if period:
                if byte(0x32):
                    paths['second']+=1;due=sub%byte(0x32)==byte(0x33)
                else:paths['main']+=1;due=tick%period==byte(1)
                if not due:paths['wait']+=1;continue
            else:paths['immediate']+=1
            opt=PLAYER+0x5d8+(byte(0x28)&15)*SLOT_WIDTH if byte(0x28)else 0
            spec=read(read(PLAYER+0x2238)+0xf0+group*4)+i*120
            channel=read(spec+0x38)
            if b[spec-BASE+0x29]==2 and read(POOL+0x12894+4*channel):paths['busy']+=1;continue
            slot=acquire()
            trace.append(('start',slot,group*256+i,tick,PLAYER+0x68c,opt,read(POOL+0x12938),read(slot+16)))
            paths['fire']+=1;paths['option'if opt else 'center']+=1
        raise ValueError('missing terminator')
    def random_draw(sym):
        old=get(stream,4);mod=get(stream,16)
        trace.extend([('draw',old),('lock',LOCKS[1]),('unlock',LOCKS[1])])
        nxt=(old*48271)%2147483647
        put(stream,4,nxt);put(stream,20,nxt)
        v=fp(nxt%mod)
        if sym:return fp(fp(v/fp(fp(mod)/2.-1.))-1.)
        return fp(v/fp(fp(mod)-1.))
    def wave():
        nonlocal index
        scale_x,scale_y,normal,boosted=WAVES[a][3:]
        while True:
            index=min(max(index,0),99999)
            price=(100,90,90,80)[index];amount=integer(METER+0x1c)
            if amount<price:paths['low']+=1;break
            putw(METER+0x1c,amount-price)
            if integer(METER+0x3c)>=integer(METER+0x38):paths['capped']+=1;break
            putw(METER+0x3c,read(METER+0x3c)+1)
            data=bytearray(84);data[:12]=vector(b,METER+0x1d4)
            put(data,12,fbits(random_draw(True)*scale_x));put(data,16,fbits(random_draw(False)*scale_y))
            put(data,60,read(ROLE+0xcc))
            trace.append(('submit',SENDER,data.hex()))
            putw(ROLE+0xe0,read(ROLE+0xe0)+1);paths['issued']+=1
        counter=ROLE+0x88;age=integer(counter+4);boost=bool(read(ROLE+0xdc))
        if age>=0:
            limit=boosted if boost else normal
            if age<limit:schedule(age,age,integer(ROLE+0xd8))
            trace.append(('age',counter));paths['extended'if boost else 'normal']+=1
            raw=single(read(counter+8));updated=fp(raw+speed)
            new=age+1 if fp(.99)<speed<fp(1.01) else int(updated)
            putw(counter,age);putw(counter+4,new);putw(counter+8,fbits(updated));putw(counter+12,0)
            if new>limit+10:
                paths['enabled_at_end' if read(counter+16)&1 else 'disabled_at_end']+=1
                for k,z in enumerate([-2,-1,fbits(-1.),0,read(counter+16)|1]):putw(counter+k*4,z)
                if boost:putw(ROLE+0xdc,0)
                paths['end_boost'if boost else 'end_normal']+=1
        else:paths['dormant']+=1
        trace.append(('children',ROLE))
        depth=read(ROLE+0x84);node=read(ROLE+0x64)
        if read(ROLE+0x74+4*depth):
            depth=min(3,depth+1);putw(ROLE+0x84,depth)
        while True:
            putw(ROLE+0x74+depth*4,read(node+4)if node else 0)
            if not node:break
            unit=read(node);result=read(unit+0x58)
            trace.append(('update',unit,result))
            if result:
                if not read(unit+0x54):
                    for k in range(METER+68,METER+468,4):
                        if not read(k):putw(k,read(METER+64));paths['pending']+=1;break
                trace.append(('retire',unit,0));paths['retired']+=1
            node=read(node+4)
    ret=0
    if a==INIT:initialize(UNIT);ret=UNIT
    elif a==TAKE:ret=acquire()
    elif a==SCHEDULE:schedule(*call['args'])
    else:wave()
    return (bytes(b),bytes(stream),index,speed,used),tuple(trace),ret
def projection(out):
    other=[];held=set();count=0
    for event in out[3]:
        p,n,v=event
        if p-40 in LOCKS:
            check(n==4 and v in (41,MASK),'mutex owner')
            if v==41:
                check(p not in held,'reenter')
                held.add(p);count+=1;other.append((p-32,4,41))
            else:held.remove(p)
        other.append(event)
        if p-40 in LOCKS and v==MASK:other.append((p-32,4,0))
    check(not held and count==out[4].get(ACQUIRE,0)==out[4].get(RELEASE,0),'system lock boundary')
    return tuple(other)
def digest(out):
    (mem,rng,index,speed,used),trace,ret=out[:3]
    return hashlib.sha256(mem+rng+word(index)+word(fbits(speed))+word(used)+repr((trace,ret)).encode()).digest()
def diff(x,y):
    i=next((i for i in range(min(len(x),len(y)))if x[i]!=y[i]),min(len(x),len(y)))
    return [i,len(x),len(y),x[max(0,i-1):i+3],y[max(0,i-1):i+3]]
def reason(want,got):
    error={}
    if want[0][0]!=got[0][0]:
        x,y=want[0][0],got[0][0];i=mismatch(x,y)
        error['data']=[hex(i+BASE),x[i:i+12].hex(),y[i:i+12].hex()]
    if want[0][1]!=got[0][1]:error['rng']=[want[0][1].hex(),got[0][1].hex()]
    if want[0][2:]!=got[0][2:]:error['globals']=[want[0][2:],got[0][2:]]
    if want[1]!=got[1]:error['events']=diff(want[1],got[1])
    if want[2]!=got[2]:error['ret']=[want[2],got[2]]
    return error
def initial_cases(seed,count=128):
    plan,cpus=start();h=hex(BOOT);r=keyed(seed,'wk_attack/'+h)
    hashes={m:hashlib.sha256()for m in cpus};truth=hashlib.sha256();paths=Counter()
    for c in cpus.values():start_case.setup(c,False)
    for j in range(count):
        b,sides,pool,side,pointers,want,order=start_case.prepare(r,j)
        paths['side_'+str(side)]+=1
        expected=(want,order,True);truth.update(start_case.packed(expected))
        for m,c in cpus.items():
            t=start_case.execute(c,BOOT,b,sides,pool,side,pointers,0,j)
            check(t==expected,'initial slot topology '+m+'/'+str(j))
            hashes[m].update(start_case.packed(t))
    blocks={m:c.seen(BOOT,extents(c,plan,BOOT),[(QUEUE,115)])for m,c in cpus.items()}
    return dict(cases=count,failures=0,expected=truth.hexdigest(),hashes={m:d.hexdigest()for m,d in hashes.items()},
        blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=paths,models=[])
def direct(seed,n):
    plan,cs=start()
    for c in cs.values():configure(c,plan)
    obs={};bad={}
    for a in reversed(GROUP):
        paths=Counter();h=hex(a);row=plan['procedures'][h]
        hooks={};expected=hashlib.sha256();proj=hashlib.sha256();fail=0
        hashes,writes,fills=({m:hashlib.sha256()for m in cs}for _ in range(3))
        for m,c in cs.items():
            p=c.addr[a];hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+extents(c,plan,a)-1)
        for j in range(n):
            initial,params=fixture(seed,j,a)
            goal=model(initial,a,params,paths);expected.update(digest(goal))
            for m,c in cs.items():
                restore(c,initial);got=execute(c,a,params)
                error=reason(goal,got)
                hashes[m].update(digest(got));writes[m].update(repr(got[3]).encode());fills[m].update(repr(got[5]).encode())
                if m=='R':
                    reference_fill=got[5];desired=projection(got);proj.update(repr(desired).encode())
                    paths['os']+=sum(got[4].values())
                else:
                    if desired!=got[3]:error['writes']=diff(desired,got[3])
                    if reference_fill!=got[5]:error['fill']=diff(reference_fill,got[5])
                    check(not got[4],'candidate used reference OS')
                if error:
                    info=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,details=error)))
                    info['n']+=1;fail+=1
        seen={}
        for m,c in cs.items():
            c.v.hook_del(hooks[m]);seen[m]=c.seen(a,extents(c,plan,a))
        obs[h]=dict(cases=n,models=row['details'].get('models',[]),paths=paths,expected=expected.hexdigest(),
            hashes={m:t.hexdigest()for m,t in hashes.items()},writes={m:t.hexdigest()for m,t in writes.items()},
            with_private_lock=proj.hexdigest(),fill_writes={m:t.hexdigest()for m,t in fills.items()},
            failures=fail,blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    booted=0
    if hex(BOOT) in plan['procedures']:
        prior=obs[hex(BOOT)]=initial_cases(seed)
        booted=prior['cases']
    return dict(observations=obs,summary=dict(roots=len(obs),cases=n*len(GROUP)+booted,invocations=sum(c.calls for c in cs.values())+booted*3,failures=sum(t['failures']for t in obs.values())),differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
