"""EXYachieInf, slot 11. All images run the original sector consumer, geometry and shot retirement.
Laser target callbacks, slot 10 submissions, child updates/retirement and OS locks are measured
boundaries. Real shot lists, actual pool acquisition/lookup, EX dispatch and interpolation run."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_reigeki_probe import *
import wk_reigeki_probe as ring
from unicorn import UC_HOOK_BLOCK
TARGET,TABLE,GENERATE,PRICE,LEVEL,FIND,CHILD=0x4222d0,0x5a92d0,0x422710,0x59ee28,0x62b250,0x520240,0x50d640
STAGE=children.PARENT
ACTION=CONTACT_FN+32
END=CONTACT_FN+64
ERASE,HIT,CONTACT,MAKE=0x4ee640,0x4d26a0,0x530320,0x51f860

def attach(c,retail,plan):
    effects.connect(c)
    vm=c.v
    c.sidebase=c.addr[SIDES]
    check(c.addr[SIDES+48]==c.sidebase+48 and c.addr[RNG3]==c.addr[0x5c6620],'field owner')
    check(c.read(c.addr[PRICE],16)==struct.pack('<4i',100,90,90,80),'expense')
    check(plan['procedures'][hex(TARGET)]['details']['table']==hex(TABLE),'role binding')
    mk.protect(c,c.sidebase,120);mk.protect(c,c.addr[LEVEL],4)
    vm.mem_map(CONTACT_FN,4096,UC_PROT_READ|UC_PROT_EXEC)
    vm.mem_map(FIELD,0x6000,UC_PROT_READ|UC_PROT_WRITE)
    vm.mem_map(SCAN&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(c.sidebase,120),(OBJ,0x800),(ARG0,84),(LIST,0x400),
        *((p+0x6410,0x70)for p in POOLS),(STORAGE,2*WIDTH_SIDE),(SCAN,0x54),(SHOT,STRIDE*5),
        (NODES,80),(STAGE,children.SIZE),(c.addr[LEVEL],4)])
    if c.mode!='R':
        base=retail.base;end=(SIDES+120+4095)&~4095
        check(base<retail.code_start<retail.code_end<end<=c.img.base,'field overlap')
        vm.mem_map(base,end-base,UC_PROT_READ)
        vm.mem_write(base,retail.read(base,end-base))
        vm.mem_protect(retail.code_start,(retail.code_end-retail.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
        crt=0x639000
        check(c.img.base+len(c.img.data)<=crt or c.img.base>=crt+4096,'overlap with runtime state')
        vm.mem_map(crt,4096,UC_PROT_READ)
        vm.mem_write(crt,retail.read(crt,4096))
        vm.mem_write(ANM,word(POOL))
        vm.mem_protect(SPEED&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        def preexisting(machine,pc,n,_):
            sp=machine.reg_read(SP)
            if pc==VM:c.callsites.append(('run',machine.reg_read(CX)))
            if pc==LOOKUP:c.callsites.append(('lookup',machine.reg_read(CX),rd(c,sp+4)))
        for pc in (VM,LOOKUP):vm.hook_add(UC_HOOK_CODE,preexisting,None,begin=pc,end=pc)
        def redirect(machine,pc,n,_):
            ret=rd(c,machine.reg_read(SP));root=c.addr[TARGET]
            check(root<=ret<root+c.img.procs[root][0][1]and machine.reg_read(CX)==FIELD,'erase receiver')
            c.redirected+=1
            machine.reg_write(IP,ERASE)
        pc=c.addr[ERASE];vm.hook_add(UC_HOOK_CODE,redirect,None,begin=pc,end=pc)
    check(all(TABLE+i in retail.reloc and rd(c,TABLE+i)==d for i,d in ((40,GENERATE),(44,TARGET))),'original role table')
    def writes(machine,kind,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        value&=(1<<(8*n))-1
        if STORAGE<=p<STORAGE+2*WIDTH_SIDE and (p-STORAGE)%256==0xc4:
            check(n==4 and value==c.sidebase+60*c.side,'region owner')
            value=SIDES+60*c.side
        for a,width in ((RNG3,24),(RNG4,24),(SPEED,4),(LOCK,48),(CREATION,48),(NOTICE,0x22f4),(LEVEL,4)):
            if c.addr[a]<=p<c.addr[a]+width:
                p+=a-c.addr[a];break
        c.writes.append((p,n,value))
    vm.hook_add(UC_HOOK_MEM_WRITE,writes)
    def visit(machine,pc,n,h):
        sp=machine.reg_read(SP);who=machine.reg_read(CX)
        def arg(i):return rd(c,sp+4+4*i)
        def pt(i):return c.read(arg(i),12).hex()
        def xmm(i):return machine.reg_read(X0+i)&MASK
        def leave(result,count):
            ret=rd(c,sp);check(c.img.code(ret),'virtual caller')
            machine.reg_write(AX,result);machine.reg_write(SP,sp+4+4*count);machine.reg_write(IP,ret)
            machine.reg_write(CX,0x33445577);machine.reg_write(DX,0x4455ee01)
        if h==GENERATE:
            payload=arg(0);start=c.addr[TARGET]
            check(who==OBJ and rd(c,who)==TABLE and start<=rd(c,sp)<start+c.body,'generator receiver')
            check(STACK-65536<=payload<=STACK-84,'invalid request buffer')
            c.callsites.append(('submit',who,c.read(payload,84).hex()));leave(0,1)
        elif h==CHILD:
            check(who==OBJ,'list owner');c.callsites.append(('children',who))
        elif h in (ACTION,END):
            check(who in (children.layout(i) for i in range(3))and rd(c,who)==children.TYPED,'unowned callback')
            value=rd(c,who+0x58)if h==ACTION else 0
            c.callsites.append(('update'if h==ACTION else'retire',who,value));leave(value,0)
        elif h==ERASE:
            check(who==FIELD and arg(0)==OBJ+0x9c and tuple(arg(i)for i in range(2,7))==(0,6,0,99999,0),'sector ABI')
            c.callsites.append(('erase',pt(0),*map(arg,range(1,7))))
        elif h==HIT:
            check(who==6 and arg(2)==0,'six sided polygon')
            c.callsites.append(('overlap',who,xmm(0),xmm(1),xmm(2),xmm(3),arg(0),arg(1),arg(2)))
        elif h==SHOT_END:c.callsites.append(('cancel',(who-SHOT)//STRIDE,arg(0)))
        elif h==SIGNAL:c.callsites.append(('signal',arg(0),arg(1)))
        elif h==CONTACT:
            check(who==LIST and arg(0)==OBJ+0x9c,'laser owner')
            c.callsites.append(('contact',pt(0),xmm(2),xmm(3),arg(1)))
        elif h==CONTACT_FN:
            check(rd(c,who)==VIRTUAL,'laser target')
            c.callsites.append(('target',who,pt(0),*map(arg,range(1,6))));leave(1,6)
        elif h==MAKE:
            check(arg(1)==OBJ+0x9c,'actor center')
            # The compiler folds the one-frame lifetime. The raw reserved argument
            # slot is not the input value. The real 51F860 timer is checked below.
            c.callsites.append(('region',who,pt(1),xmm(3),arg(2),arg(3),arg(5)))
        elif h==FIND:c.callsites.append(('find',who,arg(0)))
    c.body=plan['procedures'][hex(TARGET)]['length']if c.mode=='R'else c.img.procs[c.addr[TARGET]][0][1]
    for h in (GENERATE,CHILD,ACTION,END,ERASE,HIT,SHOT_END,SIGNAL,CONTACT,CONTACT_FN,MAKE,FIND):
        pc=h if h in (GENERATE,ACTION,END,ERASE,HIT,SHOT_END,SIGNAL,CONTACT_FN) else c.addr[h]
        vm.hook_add(UC_HOOK_CODE,visit,h,begin=pc,end=pc)

def setup_case(seed,j,sustained=False):
    b,g,d=ring.fixture(seed,j,ring.TICK,sustained)
    b=list(map(bytearray,b));r=keyed(seed,'yachie/sector/'+str(j));side=d['side']
    price_index=(-1,0,1,2,3)[j%5];cost=(100,90,90,80)[max(price_index,0)]
    b[27]=bytearray(word(price_index));d['h']=TARGET
    role=b[17];parent=b[26];m=children.meter(side)-STAGE
    def wr(k,x1):put(role,k,x1)
    def putm(k,x1):put(parent,m+k,x1)
    wr(0,TABLE);wr(0xcc,side);wr(0xd0,SIDES+60*side)
    role[0x60:0x88]=bytes(40)
    qty=(j//2)%4
    wr(0x64,children.layout(0)+0x60 if qty else 0);wr(0x70,OBJ+0x60)
    depth=(j//5)%4;wr(0x84,depth)
    wr(0x74+depth*4,children.layout(0)+0x60 if j%3==1 else 0)
    put(parent,children.TYPED-STAGE+8,ACTION);put(parent,children.TYPED-STAGE+20,END)
    for i in range(qty):
        who=children.layout(i)
        for pos,val in [(0,children.TYPED),(0x54,(j+i)%2),(0x58,(0,1,MASK)[(j+i)%3]),
                          (0x60,who),(0x64,who+0xe0 if i+1<qty else 0)]:put(parent,who-STAGE+pos,val)
    putm(24,OBJ)
    amount=[-1,0,cost-1,cost,cost*2+7,cost*4+13,cost*3,cost*6][(j//3+j//11)%8]
    putm(28,amount);putm(56,(j//2)%5);putm(60,(j//7)%3)
    parent[m+0x1d4:m+0x1e0]=mk.position(j+2,r)
    put(b[4],4,r.randrange(1,0x7fffffff));put(b[4],16,(0x10000,0x101,0xffff00,0x40001,0x80000001)[j%5])
    boost=(j//3+j//7)%2;frames=110 if boost else 40
    age=(-2,-1,0,1,3,4,5,8,12,frames-2,frames-1,frames,frames+1,frames+2)[j%14]
    if sustained:
        age=3;putm(28,0);putm(56,24);putm(60,0)
    # Cycle clock flags independently of boost and the near-end cases.
    clock(role,0x88,age);wr(0x98,(j//14)&3)
    wr(0x110,boost);wr(0x118,r.randrange(12))
    role[0xdc:0x10c]=bytes(48)
    begin,end=r.choice([(4.,42.),(64.,0.),(16.,124.),(32.,48.)])
    wr(0xdc,fbits(begin));wr(0xe0,fbits(end))
    clock(role,0xf0,(j//4)%10);wr(0x104,[0,1,4,9,15][j%5]);wr(0x108,1)
    role[0x9c:0xa8]=b[18][:12]
    put(b[19],VIRTUAL-LIST+48,0);put(b[19],VIRTUAL-LIST+52,CONTACT_FN)
    return tuple(map(bytes,b)),g,d

def canonical(c,b,d,enter):
    q=list(ring.physical(c,b,d,enter))
    side=d['side']
    before,after=(SIDES,c.sidebase)if enter else(c.sidebase,SIDES)
    check(get(q[17],0xd0)==before+60*side,'role side')
    q[17]=paint(q[17],0xd0,after+60*side)
    return tuple(q)
def step(c,b,g,d):
    c.side=d['side'];c.writes=[];c.os.clear();c.redirected=0
    start_frame(c,canonical(c,b,d,True),g)
    if c.mode!='R':
        c.v.mem_write(SIDES,b[16]);c.v.mem_write(SPEED,b[6]);c.regions.append((SPEED,4))
    result=perform(c,dict(addr=TARGET,ecx=OBJ,clobber=d['j'],limit=800000),1)
    out,events,value=result
    if c.mode!='R':
        check(c.redirected==sum(e[0]=='erase'for e in events)and out[-1]==b[6],'consumer execution')
        c.regions.pop();out=out[:-1]
    return (canonical(c,out,d,False),events,value),tuple(c.writes)

def radius_value(b,speed):
    base=0xdc;n=get(b,base+40);first=single(get(b,base));last=single(get(b,base+4))
    if n:
        advance_clock(b,base+20,speed)
        if signed(get(b,base+24))>=n:
            clock(b,base+20,n);put(b,base+40,0);n=0
    if n:
        t=f(single(get(b,base+28))/n)
        value=f(f(f(last-first)*f(t*t))+first)
        put(b,base+16,fbits(value))
        return value
    return last

def validate(state,meta,result,stats):
    out,events,value=result;side=meta['side'];speed=single(get(state[6]))
    role=bytearray(state[17]);actors=bytearray(state[26]);rng=bytearray(state[4])
    meter=children.meter(side)-STAGE;index=max(0,signed(get(state[27])))
    cost=[100,90,90,80][index]
    expected=[]
    def charge(k):return signed(get(actors,meter+k))
    def debit(k,x1):put(actors,meter+k,x1)
    def draw():
        x=get(rng,4);bound=get(rng,16)
        x=x*48271%2147483647
        put(rng,4,x);put(rng,20,x)
        expected.extend([('next',3),('enter',1),('leave',1)])
        return f(x%bound),f(bound)
    while charge(28)>=cost:
        debit(28,charge(28)-cost)
        if charge(60)>=charge(56):stats['debit_at_cap']+=1;break
        debit(60,charge(60)+1)
        u,t=draw();v,y=draw();params=bytearray(84)
        params[:12]=actors[meter+0x1d4:meter+0x1e0]
        put(params,12,fbits(f(f(u/f(t/2.-1.))-1.)*128.));put(params,16,fbits(f(f(v/f(y-1.))*128.)+128.))
        put(params,60,side)
        expected.append(('submit',OBJ,params.hex()))
        put(role,0x118,get(role,0x118)+1);stats['issued']+=1
    else:stats['under_price']+=1
    check(value==0 and out[27]==word(index)and out[4]==rng,'result, level or random state')
    check(events[:len(expected)]==tuple(expected),'generator or lock sequence')
    pos=bytes(role[0x9c:0xa8])
    check(out[0]==state[0],'unexpected animation side effect')
    age=signed(get(role,0x8c));boost=get(role,0x110);end=110 if boost else 40
    stats['boost'if boost else'normal']+=1
    observed=[t for t in events if t[0]in ('step','erase','contact','target','region','find')]
    sequence=[]
    if age>=0:
        if age<end:
            stats['live_area']+=1
            sequence.append(('step',TWEEN,OBJ+0xdc))
            if get(role,0x104):sequence.append(('step',ADVANCE,OBJ+0xf0))
            width=fbits(radius_value(role,speed))
            serial=get(state[20+side]);point=pos.hex()
            sequence.extend([('erase',point,width,0,6,0,99999,0),('contact',point,width,0,6)])
            node=get(state[19],20)
            while node:
                unit=get(state[19],node-LIST)
                if get(state[19],unit-LIST+28)!=1:
                    sequence.append(('target',unit,point,width,0,6,0,1));stats['laser_target']+=1
                node=get(state[19],node-LIST+4)
            sequence.extend([('region',POOLS[side],point,width,0,6,1),('find',POOLS[side],serial)])
            prior=get(state[20+side],20)
            spare=get(state[20+side],48)-4
            check(STORAGE<=spare<STORAGE+2*WIDTH_SIDE,'empty actor pool')
            i=spare-STORAGE;buf=bytearray(state[22][i:i+200])
            for key1,v in [(8,0),(12,prior),(16,POOLS[side]+0x6414),(20,(get(buf,20)&~0x38)|0x17),
                           (24,width),(32,0),(36,0),(0x90,serial),(0x98,1),(0xbc,6),(0x9c,0),(0xa0,9999999),(0xa4,1),
                           (0xa8,0),(0xac,0),(0xb0,0),(0xb8,0),(0xc0,side),(0xc4,SIDES+60*side)]:put(buf,key1,v)
            buf[0x34:0x7c]=pos+bytes(60);clock(buf,0x7c,1)
            check(buf==out[22][i:i+200],'region bytes '+str(mismatch(buf,out[22][i:i+200])))
            nxt=((serial+1)&65535)or 1
            if nxt==1:stats['serial_wrap']+=1
            check(get(out[20+side])==side<<16|nxt and get(out[20+side],20)==spare+4,'live list and serial')
            cancelled=[t[1]for t in events if t[0]=='cancel']
            check(get(out[23],0x38)==get(state[23],0x38)+len(cancelled)and out[23][24:44]==bytes(20),'field counters')
            check(set(cancelled)<=set((0,4))and len(cancelled)==len(set(cancelled)),'wrong cancellation')
            for i in range(5):
                k=STRIDE*i+0x1044
                check(get(out[24],k)==(4 if i in cancelled else get(state[24],k)),'projectile status')
            checks=[]
            for idx in range(5):
                k=STRIDE*idx
                shot=state[24]
                if get(shot,k+0x1044)in (1,2)and not get(shot,k+0x14):
                    checks.append(('overlap',6,get(shot,k+0x650),get(shot,k+0x654),get(shot,k+0x674),get(pos,0),get(pos,4),width,0))
            observed_hits=[x for x in events if x[0]=='overlap']
            check(observed_hits==checks,'geometry ABI '+str((checks,observed_hits))[:340])
            stats['geometry']+=len(checks)
            stats['cancelled']+=len(cancelled)
        else:stats['waiting_end']+=1
        sequence.append(('step',ADVANCE,OBJ+0x88))
        advance_clock(role,0x88,speed)
        if signed(get(role,0x8c))>end:
            stats['reset_active' if get(role,0x98)&1 else 'reset_cold']+=1
            clock(role,0x88,-1)
            if boost:put(role,0x110,0)
    else:stats['inactive']+=1
    check(sequence==observed,'client ordering '+str(first_delta(sequence,observed))[:320])
    if age<0 or age>=end:check(out[19:26]==state[19:26],'unexpected field, laser or region write')
    check(out[21-side]==state[21-side] and out[25]==state[25],'wrong pool or projectile links')
    depth=get(role,0x84);node=get(role,0x64);history=[('children',OBJ)]
    if get(role,0x74+4*depth):
        depth=min(3,depth+1);put(role,0x84,depth)
    while True:
        nxt=get(actors,node-STAGE+4)if node else 0
        put(role,0x74+4*depth,nxt)
        if not node:break
        who=get(actors,node-STAGE);status=get(actors,who-STAGE+0x58)
        history.append(('update',who,status))
        if status:
            if not get(actors,who-STAGE+0x54):
                for k in range(68,468,4):
                    if not charge(k):debit(k,charge(64));stats['returned']+=1;break
            history.append(('retire',who,0));stats['retire']+=1
        node=nxt
    check(events[-len(history):]==tuple(history)and out[26]==actors,'children or EX meter')
    check(out[17]==role,'role state at '+str(mismatch(role,out[17])))
    for i in (1,2,3,5,6,7,8,9,10,11,12,13,14,15,16,18):check(out[i]==state[i],'unrelated block '+str(i))

def direct(seed,n):
    plan,cs=start()
    for c in cs.values():attach(c,cs['R'].img,plan)
    hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[TARGET],end=c.addr[TARGET]+c.body-1)for m,c in cs.items()}
    h=hex(TARGET);stats=Counter();bad={}
    hashes,writes=({m:hashlib.sha256()for m in cs}for _ in range(2))
    expected=hashlib.sha256()
    for j in range(n):
        b,g,d=setup_case(seed,j);stats['side'+str(d['side'])]+=1
        for m,c in cs.items():
            try:
                result,order=step(c,b,g,d)
                hashes[m].update(trace_hash(result));writes[m].update(repr(order).encode())
                validate(b,d,result,stats if m=='R'else Counter())
                if m=='R':
                    retail=result;comparison,taken=service_writes(order,c.os)
                    expected.update(repr(comparison).encode());stats['locks']+=taken
                else:
                    if result!=retail or order!=comparison or c.os:
                        issue=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,
                            reason=str(reason(retail,result))[:420],writes=first_delta(comparison,order))))
                        issue['n']+=1
            except Exception as e:raise ValueError(f'{h}/{m}/{j} {e}')from e
    blocks={}
    for m,c in cs.items():
        c.v.hook_del(hooks[m]);blocks[m]=c.seen(TARGET,c.body)
    fail=sum(v['n']for v in bad.get(h,{}).values())
    row=dict(cases=n,failures=fail,paths=stats,models=plan['procedures'][h]['details']['models'],
        expected=hashes['R'].hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},
        writes={m:t.hexdigest()for m,t in writes.items()},with_private_lock=expected.hexdigest(),
        blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations={h:row},summary=dict(cases=n,roots=1,invocations=3*n,failures=fail),differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
