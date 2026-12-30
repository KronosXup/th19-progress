"""EXPL16Inf slot 11. Keep both players, actual effect lookup and shot queues per image."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_abi_exwave_probe import *
TARGET,TABLE,GENERATE,PRICE=0x42b7d0,0x5a9744,0x42bc50,0x59fc38
SCALE,ANIM,LOOKUP=0x62eeb0,0x5d19bc,0x4cb8b0
OTHER_PLAYER=DATA+0x24000
ROOT=DATA+0x30000
WIDTH=0x2200
def slot(j):return 0x754+j*0x64c
def locate(c,plan):
    configure(c,plan)
    q=plan['procedures'][hex(TARGET)]
    check(q['details']['table']==hex(TABLE)and rd(c,c.addr[SPEED_PTR])==c.addr[SPEED],'layout binding')
    check(c.read(c.addr[PRICE],16)==b''.join(map(word,(100,90,90,80))),'wrong price')
    check(c.addr[SIDES+64]==c.addr[SIDES]+64,'opposing field')
    if c.mode=='R':
        check(all(TABLE+off in c.img.reloc and rd(c,TABLE+off)==v for off,v in [(40,GENERATE),(44,TARGET)]),'role methods')
    c.mutable[ROOT]=(ROOT,WIDTH)
    for h in (ANIM,SCALE):
        p=c.addr[h];check(p>=c.img.code_end,'not writable data')
        c.v.mem_protect(p&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    start_addr=c.addr[TARGET];extent=extents(c,plan,TARGET)
    check(extent==q['length'],'wrong method extent')
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=start_addr,end=start_addr+extent-1)
    def find(vm,pc,n,_):
        sp=vm.reg_read(SP)
        check(vm.reg_read(CX)==ROOT and start_addr<=rd(c,sp)<start_addr+extent,'lookup caller')
        c.trace.append(('lookup',ROOT,rd(c,sp+4)))
    addr=c.addr[LOOKUP]
    c.v.hook_add(UC_HOOK_CODE,find,None,begin=addr,end=addr)
def prepare(state,call,seed,j,sustained=False):
    mem,stream,index,speed,used=state;r=keyed(seed,'pl16/paired/'+str(j))
    b=bytearray(mem)
    def point():return struct.pack('<fff',r.uniform(-220.,220.),r.uniform(-64.,512.),r.uniform(2.,10.))
    foe=point();i=PLAYER+0x68c-BASE;b[i:i+12]=point()
    set4(b,ROLE,TABLE);set4(b,ROLE+0xdc,1 if sustained else (0,1,2)[(j//4+j//13)%3])
    base_age=(1 if sustained else (-2,-1,0,1,29,48,49,50,51,59,60,61)[j%12])
    for off,v in [(0x88,base_age-1),(0x8c,base_age),(0x90,fbits(base_age+(.25 if j%3==0 else 0.)))]:
        set4(b,ROLE+off,v)
    scale=(.5,1.,1.25,1.5,2.,.75,1.125)[(j//3)%7]
    g=bytearray(r.randbytes(WIDTH));g[0x714:0x754]=bytes(64)
    sel=0 if sustained else (j+j//13)%6
    serial=(1+r.randrange(0xfffc))<<16
    key=serial|(j%2)
    pos=None
    if sel==0 or sel in (2,3):
        p=slot(j%2);put(g,p+0x4d8,key if sel!=2 else key+0x10000)
        g[p+0x644]=int(sel!=3)
        if sel==0:pos=p
    elif sel==1:key=0
    else:
        key=serial|65535
        head=0x714+32*((j//5)%2)+8*((j//7)%2)
        first,second=slot(1),slot(2)
        put(g,head,ROOT+first+0x50c)
        for p,token,nextptr in [(first,key+0x10000,ROOT+second+0x50c),(second,key if sel==4 else key+0x20000,0)]:
            put(g,p+0x4d8,token);put(g,p+0x50c,ROOT+p);put(g,p+0x510,nextptr)
        if sel==4:pos=second
    set4(b,ROLE+0xd4,key)
    return ((bytes(b),stream,index,speed,used),bytes(g),foe,scale,pos,sel),call
def case(seed,j):return prepare(*fixture(seed,j,TARGET),seed,j)
def restore_scene(c,state):
    raw,g,foe,scale,_,_=state
    restore(c,raw)
    side=load4(raw[0],ROLE+0xcc)
    c.v.mem_write(c.addr[SIDES]+60*(1-side)+4,word(OTHER_PLAYER))
    c.v.mem_write(c.addr[ANIM],word(ROOT));c.v.mem_write(c.addr[SCALE],word(fbits(scale)))
    c.write(OTHER_PLAYER+0x68c,foe);c.write(ROOT,g)
def capture(c,state,out):
    raw,g,foe,scale,pos,sel=state
    check(rd(c,c.addr[ANIM])==ROOT and rd(c,c.addr[SCALE])==fbits(scale),'unexpected manager write')
    check(c.read(OTHER_PLAYER+0x68c,12)==foe,'opponent changed')
    return (out[0],c.read(ROOT,WIDTH),foe,scale,pos,sel)
def project(vec,side,scale):
    x,y,z=struct.unpack('<fff',vec)
    return fp(fp(fp(x+320.)+(156. if side else -156.))*scale),fp(fp(y+16.)*scale),0.
def tween(first,second,t):
    return tuple(fp(a+fp(fp(b-a)*t))for a,b in zip(first,second))
def predict(scene,paths):
    data,manager,foe,scale,pos,sel=scene
    mem,rng,index,speed,used=data
    b=bytearray(mem);stream=bytearray(rng);events=[];g=bytearray(manager)
    def u(p):return load4(b,p)
    def i(p):return signed(u(p))
    def w(p,x):set4(b,p,x)
    def draw(symmetric):
        old=get(stream,4);mod=get(stream,16)
        events.extend([('draw',old),('lock',LOCKS[1]),('unlock',LOCKS[1])])
        nxt=old*48271%2147483647;put(stream,4,nxt);put(stream,20,nxt);sample=fp(nxt%mod)
        if symmetric:return fp(fp(sample/fp(fp(mod)/2.-1.))-1.)
        return fp(sample/fp(fp(mod)-1.))
    index=max(0,index)
    price=(100,90,90,80)[index];side=u(ROLE+0xcc)
    while i(METER+28)>=price:
        w(METER+28,u(METER+28)-price)
        if i(METER+60)>=i(METER+56):
            paths['capped']+=1;break
        w(METER+60,u(METER+60)+1)
        buf=bytearray(84);buf[:12]=vector(b,METER+0x1d4)
        put(buf,12,fbits(fp(draw(True)*150.)));put(buf,16,fbits(fp(448.-fp(draw(False)*260.))))
        put(buf,60,side);events.append(('submit',SENDER,buf.hex()))
        w(ROLE+0xe0,u(ROLE+0xe0)+1);paths['issued']+=1
    else:paths['low']+=1
    clock=ROLE+0x88;age=i(clock+4);boost=u(ROLE+0xdc)
    if age<0:paths['dormant']+=1
    else:
        if boost:
            events.append(('lookup',ROOT,u(ROLE+0xd4)))
            paths[('fresh_handle','zero','expired','unoccupied','linked','link_miss')[sel]]+=1
            if pos is not None:
                first=project(vector(b,PLAYER+0x68c),side,scale);second=project(foe,1-side,scale)
                x,y,z=tween(first,second,fp(age/60.))
                g[pos+0x614:pos+0x620]=struct.pack('<fff',x,y,z)
                paths['owner_'+str(side)]+=1
                paths['xfer_'+('start'if age==0 else'end'if age==60 else'beyond'if age>60 else'between')]+=1
        else:paths['normal']+=1
        if age<50:
            now=(bytes(b),bytes(stream),index,speed,used)
            tail,schedule,ret=model(now,SCHEDULE,dict(args=(age,age,i(ROLE+0xd8))),paths)
            check(not ret and tail[1:4]==now[1:4],'unexpected EX mutation')
            b=bytearray(tail[0]);used=tail[4];events.extend(schedule)
        else:paths['cooldown']+=1
        events.append(('age',clock))
        current=fp(single(u(clock+8))+speed);tick=age+1 if fp(.99)<speed<fp(1.01)else int(current)
        w(clock,age);w(clock+4,tick);w(clock+8,fbits(current));w(clock+12,0)
        if tick>60:
            paths['active_end'if u(clock+16)&1 else'inactive_end']+=1
            for k,v in enumerate((-2,-1,fbits(-1.),0,u(clock+16)|1)):w(clock+4*k,v)
            if boost:w(ROLE+0xdc,0);paths['boost_end']+=1
            else:paths['normal_end']+=1
    events.append(('children',ROLE))
    depth=u(ROLE+0x84);node=u(ROLE+0x64)
    if u(ROLE+0x74+depth*4):
        depth=min(3,depth+1);w(ROLE+0x84,depth)
    while True:
        w(ROLE+0x74+depth*4,u(node+4)if node else 0)
        if not node:break
        unit=u(node);result=u(unit+0x58)
        events.append(('update',unit,result))
        if result:
            if not u(unit+0x54):
                for k in range(METER+68,METER+468,4):
                    if not u(k):w(k,u(METER+64));paths['pending']+=1;break
            events.append(('retire',unit,0));paths['retired']+=1
        node=u(node+4)
    return ((bytes(b),bytes(stream),index,speed,used),tuple(events),0),bytes(g)
def sign(frame,object_state):
    return hashlib.sha256(digest(frame)+object_state).digest()
def investigate(truth,obj,got,captured):
    err=reason(truth,got)
    if obj!=captured:
        k=mismatch(obj,captured);err['sprite']=[hex(k),obj[k:k+12].hex(),captured[k:k+12].hex()]
    return err
def direct(seed,n):
    plan,cs=start();h=hex(TARGET);row=plan['procedures'][h]
    for c in cs.values():locate(c,plan)
    paths=Counter();bad={};truth=hashlib.sha256();proj=hashlib.sha256()
    hashes,writes,fills=({m:hashlib.sha256()for m in cs}for _ in range(3))
    for j in range(n):
        state,call=case(seed,j);want,obj=predict(state,paths);truth.update(sign(want,obj))
        for m,c in cs.items():
            restore_scene(c,state);got=execute(c,TARGET,call);scene=capture(c,state,got)
            error=investigate(want,obj,got,scene[1])
            hashes[m].update(sign(got,scene[1]));writes[m].update(repr(got[3]).encode());fills[m].update(repr(got[5]).encode())
            if m=='R':
                expected_fill=got[5];desired=projection(got);proj.update(repr(desired).encode())
                paths['os']+=sum(got[4].values())
            else:
                if desired!=got[3]:error['writes']=diff(desired,got[3])
                if expected_fill!=got[5]:error['fill']=diff(expected_fill,got[5])
                check(not got[4],'candidate used reference OS')
            if error:
                x=bad.setdefault(m,dict(n=0,first=dict(case=j,details=error)))
                x['n']+=1
    blocks={m:c.seen(TARGET,row['length'])for m,c in cs.items()}
    equal=blocks['R']==blocks['A']==blocks['B']
    check(equal,'executed block drift')
    if n>=512:check(all(paths[p]for p in ['fresh_handle','zero','expired','unoccupied','linked','link_miss','normal_end','boost_end','owner_0','owner_1','retired','reuse','fresh']),'missing route')
    obs=dict(cases=n,models=row['details']['models'],paths=paths,expected=truth.hexdigest(),
        hashes={m:t.hexdigest()for m,t in hashes.items()},writes={m:t.hexdigest()for m,t in writes.items()},
        with_private_lock=proj.hexdigest(),fill_writes={m:t.hexdigest()for m,t in fills.items()},
        failures=sum(x['n']for x in bad.values()),blocks=blocks,same_observed_blocks=equal)
    return dict(observations={h:obs},summary=dict(roots=1,cases=n,
       invocations=sum(c.calls for c in cs.values()),failures=obs['failures']),differences={h:bad}if bad else{})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
