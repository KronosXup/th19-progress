"""Outer callbacks, local key updates, history lookup and paired input advancement.
Packet contents are captured in the emulated process only. No actual delivery or OS network calls."""
import sys
sys.path[:0]=['/judge','/libpy']
from pair_events_probe import *
from queue_stream import submit
VIEW=0x5d19a0
DEVICE=0x6243c0
COUNTERS=(0x5c6634,0x5c664c)
NODE=ORIGIN+0x1518
METHODS=ORIGIN+0x1540
MODE=PORT+0x100
CURRENT=0x448e70
ADVANCE=0x561440
STATE,OWN,FINAL,MONITOR,PUMP=EXTENDED=(0x560cb0,0x561130,0x5623b0,0x55f1f0,0x55f450)
def setup(c,more=()):
    v=c.v
    c.guards={c.addr[BARRIER]:0,c.addr[TASK]:1};c.events=[];c.locked=set();c.stack=[];c.outside=[]
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    v.mem_write(c.addr[OWNER],word(PAIR_ADDR));v.mem_write(c.addr[STORE],word(STORE_PTR))
    for address in c.guards:
        check(address>=c.img.code_end,'guard in code')
        v.mem_protect(address&~4095,((address+48+4095)&~4095)-(address&~4095),UC_PROT_READ|UC_PROT_WRITE)
        v.mem_write(address,CLEAN)
    def watch(v,k,p,n,val,data):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if c.addr[VIEW]<=p and p+n<=c.addr[VIEW]+16:return
        if ORIGIN<=p and p+n<=ORIGIN+REGION:return
        if any(z<=p and p+n<=z+48 for z in c.guards):return
        c.outside.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,watch)
    def intercept(v,p,n,k):
        sp=v.reg_read(SP);self=v.reg_read(CX)
        def arg(i):return get(c.read(sp+i*4,4))
        def done(ret=0,count=0):
            v.reg_write(AX,ret&MASK);v.reg_write(CX,0x11335577);v.reg_write(DX,0x22446688)
            v.reg_write(SP,sp+4+4*count);v.reg_write(IP,arg(0))
        if k in (ENTER,LEAVE):
            target=arg(1);i=c.guards[target]
            if k==ENTER:
                check(i==0 or c.stack==[0],'unexpected nested acquisition');c.stack.append(i)
            else:check(c.stack.pop()==i,'non-LIFO release')
            c.events.append(('enter'if k==ENTER else'leave',i))
            return
        if k==DRAIN:
            check(not c.stack and self==PAIR_ADDR,'wrong reset receiver')
            c.events.append(('drain',get(c.read(self+0x70,4)),c.read(self+0xe48,16).hex(),c.read(self+0xecc,32).hex()))
            done();return
        check(c.stack and all(get(c.read(c.addr[q]+44,4))==c.stack.count(i) for i,q in enumerate((BARRIER,TASK))),'unprotected service')
        if k==CURRENT:
            check(self==STORE_PTR+0x10,'status receiver')
            c.events.append(('current',));done(NODE)
        elif k==MODE:
            check(self==NODE,'status call')
            c.events.append(('mode',c.level));done(c.level)
        elif k==ADVANCE:
            check(self==PAIR_ADDR,'party advance receiver')
            c.events.append(('advance',c.progress));done(c.progress)
        elif k==CHECK:
            check(self==STORE_PTR+0x10,'condition receiver')
            c.events.append(('condition',c.condition));done(0x55660000|c.condition)
        elif k==APPEND:
            off=self-PAIR_ADDR;key=arg(1)
            check(off in (0xeb4,0xf28),'unexpected list')
            if off==0xeb4:
                check(key==ORIGIN+SHADOW,'wrong pointer to outbound frame')
                c.events.append(('append',off,c.read(key,16).hex()))
            else:c.events.append(('append',off,key))
            done(count=1)
        elif k==CAPTURE:
            size=arg(1);ptr=arg(2)
            check(size in (4,12,16) and (STACK-65536<=ptr<=STACK-size or PAIR_ADDR<=ptr<=PAIR_ADDR+0x1200-size),'bad local event')
            c.events.append(('event',c.read(ptr,size).hex()))
            done(count=2)
        elif k==NOTIFY:
            check(self==PAIR_ADDR,'notify receiver')
            c.events.append(('notify',));done()
        elif k==ALLOC:
            c.events.append(('alloc',arg(1)));done(ORIGIN+SHADOW,1)
        elif k in STEPS.values():
            check(self==PAIR_ADDR and c.stack==[0,1],'task not double-guarded')
            c.events.append(('step',hex(k),c.result));done(c.result)
        else:raise ValueError('unsupported observer boundary '+hex(k))
    for k in (ENTER,LEAVE,CHECK,APPEND,ALLOC,CAPTURE,NOTIFY,DRAIN,*STEPS.values(),*more):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,intercept,k,begin=p,end=p)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def system(v,p,n,i):
            sp=v.reg_read(SP)
            if i:
                address=get(c.read(sp+4,4))-8
                check(address in c.guards and (address in c.locked)==(i==2),'unexpected OS lock')
                if i==1:c.locked.add(address)
                else:c.locked.remove(address)
            v.reg_write(AX,41 if not i else 0);v.reg_write(SP,sp+(8 if i else 4));v.reg_write(IP,get(c.read(sp,4)))
        for i,name in enumerate(KERNEL):
            items=[a for a,item in c.img.imports.items() if item==('kernel32.dll',name)]
            check(len(items)==1,'unexpected import')
            p=PORT+16*i;v.mem_write(items[0],word(p));v.hook_add(UC_HOOK_CODE,system,i,begin=p,end=p)
    if c.mode!='R':v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    v.mem_write(MODE,b'\xcc')
    v.hook_add(UC_HOOK_CODE,intercept,MODE,begin=MODE,end=MODE)
    for k in (ADVANCE,CURRENT):
        a=c.addr[k]
        v.hook_add(UC_HOOK_CODE,intercept,k,begin=a,end=a)
    view=c.addr[VIEW]
    v.mem_protect(view&~4095,((view+16+4095)&~4095)-(view&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.v.hook_del(c.hook)

def local_read(buf,k):
    for i in range(8):
        if get(buf,HISTORY+4+4*i)==k:return get(buf,HISTORY+36+4*i)
    return 0
def own(v,log):
    def at(k):return get(v,PAIR+k)
    if not at(0x11fc):return 0
    flags=at(0x70);repeat=flags&0x800
    if repeat and signed(at(0x6c))>0:
        put(v,PAIR+0x6c,at(0x6c)-1)
        return 1
    if flags&4:
        base=PAIR+0xe3c;prior=PAIR+0xe58
        if not repeat:v[prior:prior+12]=v[base:base+12]
        sign=at(0x11fc)&1
        val=(at(0xe3c)&0xffffffc2)|(sign<<4)|2
        val=(val&~0x7800)|((at(0x8c)&15)<<11)
        put(v,base,val);put(v,base+4,at(0x4c))
        if not repeat and signed(at(0x48))>10:put(v,base+8,local_read(v,at(0x4c)))
        if signed(at(0x48))<10:v[prior:prior+12]=v[base:base+12]
        if repeat:emit(log,v[prior:prior+12])
        if not at(0x68):emit(log,v[base:base+12])
        put(v,PAIR+0x70,flags|0x800)
        put(v,PAIR+0x6c,1 if signed(at(0x38))<10 else 200*max(1,signed(at(0xe24))))
    return 0
def consume(v,log):
    def at(k):return get(v,PAIR+k)
    if at(0x11fc):return 0
    if not get(v,count_pos(1)):return 1
    if not at(0x70)&4:return 0
    t=signed(at(0x48))
    if 10<=t<signed(at(0xf44))-1:return 1
    live=PAIR+0xe48;prev=PAIR+0xe64
    if at(0xe68)!=at(0xe4c):v[prev:prev+16]=v[live:live+16]
    if not get(v,count_pos(0)):return 1
    stored=QUEUE+0xf0
    for i in range(2):pop(v,i,stored+12*i)
    key=(at(0xe48)&0xffff8023)|(get(v,stored)&0x780)|(get(v,stored+12)&0x7800)|0x23
    joined=word(key)+word(get(v,stored+16))+word(get(v,stored+8))+word(get(v,stored+20))
    v[live:live+16]=joined
    if t<10:v[prev:prev+16]=joined
    v[SHADOW:SHADOW+16]=joined
    log.extend([('alloc',key),('append',0xeb4,joined.hex())])
    if at(0x70)&0x400:emit(log,v[prev:prev+16])
    if not at(0x68):
        valid=0<signed(at(0xe24))<=signed(at(0xea4))
        put(v,live,key|0x40 if valid else key&~0x40)
        emit(log,v[live:live+16])
    put(v,PAIR+0x70,at(0x70)|0x400);put(v,PAIR+0x6c,60)
    return 0
def finish(v,log,action,aux):
    flags=get(v,PAIR+0x70)&~0x4000
    if get(v,PAIR+0x28)==4:
        aux['selected']=True
        log.append(('advance',action))
        if action:
            put(v,PAIR+0x70,flags|0x40000);return 3
    flags&=~0x40000
    next_value=get(v,PAIR+0x3c)+1;put(v,PAIR+0x3c,next_value)
    mode=get(v,PAIR+0xe24)
    if next_value<=10 or not ((mode==2 and next_value%2==0) or (mode==3 and next_value%3!=1)):flags&=~0x2400
    put(v,PAIR+0x70,flags)
    return 1
def make(r,j,a,src):
    d=bytearray(src);params=dict(ecx=PAIR_ADDR)
    side=r.randrange(2);flags=r.getrandbits(32)
    available=int(j%6!=0);level=[-1,0,1,2,3,4][j%6]
    action=r.randrange(2);buttons=r.getrandbits(32)
    counts=[r.getrandbits(32)for k in COUNTERS]
    t=r.choice([0,5,9,10,11,30,300,11000])
    for k,x in [(0x28,r.choice([0,1,4,4])),(0x38,r.randrange(30)),(0x3c,r.randrange(35)),(0x48,t),
        (0x4c,r.choice([1,2,4,10,11,24,900])),(0x5c,r.randrange(16)),(0x60,r.randrange(15)),(0x64,r.choice([0,1,118,119,120])),
        (0x68,r.randrange(2)),(0x6c,r.choice([0,0,0,10,1])),(0x70,flags),(0x8c,r.randrange(16)),(0x11fc,side),
        (0xe24,r.choice([0,0,1,2,3,4])),(0xea4,r.randrange(5))]:put(d,PAIR+k,x)
    for k in range(8):put(d,HISTORY+4+4*k,1+k)
    if j%4==1:put(d,PAIR+0x98+704*side,buttons)
    for seat in range(2):
        put(d,count_pos(seat),r.choice([0,1,2,4,7,8]))
        for i in range(10):put(d,position(seat,i)+4,max(0,t-1)+i+seat+r.randrange(4))
    put(d,NODE-ORIGIN,METHODS);put(d,METHODS-ORIGIN+20,MODE)
    log=[('enter',0)];out=bytearray(d)
    def at(p):return get(out,PAIR+p)
    aux=dict(selected=False,side=side,controls=buttons,counters=counts,level=level,progress=action,condition=available)
    kind='member'
    if a==STATE:
        tag=(at(0xf0c)&0xffffffe6)|(side<<4)|6
        out[PAIR+0xe28:PAIR+0xe30]=word(counts[0])+word(counts[1])
        out[PAIR+0xf0c:PAIR+0xf1c]=word(tag)+word(t+5)+word(counts[0])+word(counts[1])
        emit(log,out[PAIR+0xf0c:PAIR+0xf1c]);result=0
    elif a==OWN:
        params.update(args=(r.getrandbits(32),))
        result=own(out,log);kind='own_'+str((side,t<10,t>10,flags&0x800!=0,result))
    elif a==FINAL:
        result=finish(out,log,action,aux);kind='advance_'+str((at(0x28),at(0xe24),result))
    elif a in (MONITOR,PUMP):
        params=dict(ecx=PAIR_ADDR+8,args=(PAIR_ADDR,),pop=0)
        log.extend([('enter',1),('condition',available)])
        if available:log.extend([('current',),('mode',level)])
        result=1
        if a==MONITOR:
            if available and level>1:
                log.append(('enter',0));consume(out,log);log.append(('leave',0))
            if at(0x98+704*side)!=buttons:
                count=at(0x5c)+1;put(out,PAIR+0x5c,count);put(out,PAIR+0x60,max(count,at(0x60)));put(out,PAIR+0x64,0)
            else:
                count=at(0x64)+1;put(out,PAIR+0x64,count);put(out,PAIR+0x5c,0)
                if count>=120:put(out,PAIR+0x60,0)
        elif available and level<=1:
            old=out[PAIR+0x40:PAIR+0x48]
            submit(out,(buttons,0))
            out[PAIR+0x40:PAIR+0x48]=old
        elif available:
            put(out,PAIR+0x70,flags&~0x1000)
            put(out,PAIR+0x38,t)
            for body in (own,consume):
                log.append(('enter',0));body(out,log);log.append(('leave',0))
            if at(0xe24)==0:
                log.append(('enter',0));result=finish(out,log,action,aux);log.append(('leave',0))
        log.append(('leave',1))
        kind='callback_'+str((level,side,result,at(0xe24)))
    else:raise ValueError('not a tick operation')
    log.append(('leave',0))
    return bytes(d),bytes(out),params,result,log,kind,aux
def setup(c,more=()):
    v=c.v
    c.guards={c.addr[BARRIER]:0,c.addr[TASK]:1};c.events=[];c.locked=set();c.stack=[];c.outside=[]
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    v.mem_write(c.addr[OWNER],word(PAIR_ADDR));v.mem_write(c.addr[STORE],word(STORE_PTR))
    for address in c.guards:
        check(address>=c.img.code_end,'guard in code')
        v.mem_protect(address&~4095,((address+48+4095)&~4095)-(address&~4095),UC_PROT_READ|UC_PROT_WRITE)
        v.mem_write(address,CLEAN)
    def watch(v,k,p,n,val,data):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if c.addr[VIEW]<=p and p+n<=c.addr[VIEW]+16:return
        if ORIGIN<=p and p+n<=ORIGIN+REGION:return
        if any(z<=p and p+n<=z+48 for z in c.guards):return
        c.outside.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,watch)
    def intercept(v,p,n,k):
        sp=v.reg_read(SP);self=v.reg_read(CX)
        def arg(i):return get(c.read(sp+i*4,4))
        def done(ret=0,count=0):
            v.reg_write(AX,ret&MASK);v.reg_write(CX,0x11335577);v.reg_write(DX,0x22446688)
            v.reg_write(SP,sp+4+4*count);v.reg_write(IP,arg(0))
        if k in (ENTER,LEAVE):
            target=arg(1);i=c.guards[target]
            if k==ENTER:
                check(i==0 or c.stack==[0],'unexpected nested acquisition');c.stack.append(i)
            else:check(c.stack.pop()==i,'non-LIFO release')
            c.events.append(('enter'if k==ENTER else'leave',i))
            return
        if k==DRAIN:
            check(not c.stack and self==PAIR_ADDR,'wrong reset receiver')
            c.events.append(('drain',get(c.read(self+0x70,4)),c.read(self+0xe48,16).hex(),c.read(self+0xecc,32).hex()))
            done();return
        check(c.stack and all(get(c.read(c.addr[q]+44,4))==c.stack.count(i) for i,q in enumerate((BARRIER,TASK))),'unprotected service')
        if k==CURRENT:
            check(self==STORE_PTR+0x10,'status receiver')
            c.events.append(('current',));done(NODE)
        elif k==MODE:
            check(self==NODE,'status call')
            c.events.append(('mode',c.level));done(c.level)
        elif k==ADVANCE:
            check(self==PAIR_ADDR,'party advance receiver')
            c.events.append(('advance',c.progress));done(c.progress)
        elif k==CHECK:
            check(self==STORE_PTR+0x10,'condition receiver')
            c.events.append(('condition',c.condition));done(0x55660000|c.condition)
        elif k==APPEND:
            off=self-PAIR_ADDR;key=arg(1)
            check(off in (0xeb4,0xf28),'unexpected list')
            if off==0xeb4:
                check(key==ORIGIN+SHADOW,'wrong pointer to outbound frame')
                c.events.append(('append',off,c.read(key,16).hex()))
            else:c.events.append(('append',off,key))
            done(count=1)
        elif k==CAPTURE:
            size=arg(1);ptr=arg(2)
            check(size in (4,12,16) and (STACK-65536<=ptr<=STACK-size or PAIR_ADDR<=ptr<=PAIR_ADDR+0x1200-size),'bad local event')
            c.events.append(('event',c.read(ptr,size).hex()))
            done(count=2)
        elif k==NOTIFY:
            check(self==PAIR_ADDR,'notify receiver')
            c.events.append(('notify',));done()
        elif k==ALLOC:
            c.events.append(('alloc',arg(1)));done(ORIGIN+SHADOW,1)
        elif k in STEPS.values():
            check(self==PAIR_ADDR and c.stack==[0,1],'task not double-guarded')
            c.events.append(('step',hex(k),c.result));done(c.result)
        else:raise ValueError('unsupported observer boundary '+hex(k))
    for k in (ENTER,LEAVE,CHECK,APPEND,ALLOC,CAPTURE,NOTIFY,DRAIN,*STEPS.values(),*more):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,intercept,k,begin=p,end=p)
    if c.mode=='R':
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def system(v,p,n,i):
            sp=v.reg_read(SP)
            if i:
                address=get(c.read(sp+4,4))-8
                check(address in c.guards and (address in c.locked)==(i==2),'unexpected OS lock')
                if i==1:c.locked.add(address)
                else:c.locked.remove(address)
            v.reg_write(AX,41 if not i else 0);v.reg_write(SP,sp+(8 if i else 4));v.reg_write(IP,get(c.read(sp,4)))
        for i,name in enumerate(KERNEL):
            items=[a for a,item in c.img.imports.items() if item==('kernel32.dll',name)]
            check(len(items)==1,'unexpected import')
            p=PORT+16*i;v.mem_write(items[0],word(p));v.hook_add(UC_HOOK_CODE,system,i,begin=p,end=p)
    if c.mode!='R':v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    v.mem_write(MODE,b'\xcc')
    v.hook_add(UC_HOOK_CODE,intercept,MODE,begin=MODE,end=MODE)
    for k in (ADVANCE,CURRENT):
        a=c.addr[k]
        v.hook_add(UC_HOOK_CODE,intercept,k,begin=a,end=a)
    view=c.addr[VIEW]
    v.mem_protect(view&~4095,((view+16+4095)&~4095)-(view&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.v.hook_del(c.hook)

def run(seed,n):
    plan,cpus=start();observations={};errors={}
    for c in cpus.values():setup(c)
    for a in EXTENDED:
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h);src=r.randbytes(REGION)
        hooks={};length={};stats=Counter();branches=Counter();bad=0
        ref=hashlib.sha256();tracks={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            p=c.addr[a];length[m]=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+length[m]-1)
        for j in range(n):
            before,after,params,result,events,kind,aux=make(r,j,a,src)
            stats.update(e[0]for e in events);stats['restore_selection']+=aux['selected'];branches[kind]+=1
            selection=[1,2,2 if aux['side']else 1,7]if aux['selected']else[0]*4
            goal=after+repr((result,events,selection)).encode();ref.update(goal)
            for m,c in cpus.items():
                c.condition=aux['condition'];c.level=aux['level'];c.progress=aux['progress']
                c.v.mem_write(c.addr[VIEW],bytes(16));c.v.mem_write(c.addr[DEVICE],word(aux['controls']))
                for k,q in zip(COUNTERS,aux['counters']):c.v.mem_write(c.addr[k],word(q))
                c.write(ORIGIN,before);c.events.clear()
                ret=c.call(a,**params,clobber=j,limit=95000)
                check(not c.outside and not c.locked and not c.stack and all(c.read(z,48)==CLEAN for z in c.guards)and get(c.read(0,4))==MASK,'lock or memory boundary '+str(c.outside[:3]))
                known={0:0,PAIR_ADDR+0x98:1,PAIR_ADDR+0x358:2,c.addr[0x625180]:7}
                pick=[known.get(v,hex(v))for v in struct.unpack('<4I',c.read(c.addr[VIEW],16))]
                final=c.read(ORIGIN,REGION)
                got=final+repr((ret,c.events,pick)).encode();tracks[m].update(got)
                if got!=goal:
                    bad+=1
                    errors.setdefault(h,{}).setdefault(m,dict(case=j,which=kind,offset=mismatch(after,final),returns=[result,ret],selection=[selection,pick],events=events,observed=c.events[:]))
        visited={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);visited[m]=c.seen(a,length[m])['blocks']
        observations[h]=dict(cases=n,models=row['details']['models'],failures=bad,paths=branches,stats=stats,blocks=visited,
            expected=ref.hexdigest(),hashes={m:t.hexdigest()for m,t in tracks.items()},same_observed_blocks=visited['R']==visited['A']==visited['B'])
    return dict(summary=dict(cases=n*len(observations),roots=len(observations),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in observations.values())),observations=observations,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
