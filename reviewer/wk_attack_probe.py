"""Paired attack-pool checks. Independently generate the complete expected topology and byte arena."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from collections import Counter
INIT,RESET,RELEASE=0x54f340,0x54f5e0,0x54f020
S=0x5d1a60
Q=0x40e330
FIND,RETIRE,DISPOSE=0x520240,0x520320,0x4cb3d0
FILL,ENTER,UNLOCK,DELETE=0x465370,0x46230c,0x46231d,0x4633ed
ANIM=0x5d19bc
LOCK=0x62ad48
START=DATA+0x800
PLAYERS=(DATA+0x21000,DATA+0x27000)
REG=(DATA+0x17000,DATA+0x20000)
SCENE=DATA+0x30000
AH,RH,CHILD=(DATA+x0 for x0 in (0x40800,0x42000,0x46000))
SIZE=0x48000
SLOT=0x128
ARENA=0x12940
PORT=0x3500000
IDLE=word(0x101)+bytes(36)+word(MASK)+word(0)
def at(b,p):return get(b,p-DATA)
def set32(b,p,val):put(b,p-DATA,val)
def fill(b,p,n):b[p-DATA:p-DATA+n]=bytes(n)
def disp(i):return SCENE+0x754+i*0x64c
def clocks(b,base,init):
    group=((0x12800,-1),(0x12814,-1),(0x12828,0))
    for off,n in group+(((0x1291c,0),) if init else ()):
        t=base+off
        if at(b,t+16)&1==0:
            set32(b,t+12,0)
            set32(b,t+16,at(b,t+16)|1)
        set32(b,t,n-1);set32(b,t+4,n);set32(b,t+8,fbits(n))
def queue(b,head,objects,delta=0,level=0,busy=False):
    fill(b,head,40)
    nodes=[entry+delta for entry in objects]
    set32(b,head+4,nodes[0]if nodes else 0)
    set32(b,head+16,nodes[-1]if nodes else head)
    set32(b,head+36,level)
    if busy and nodes:set32(b,head+20+level*4,nodes[-1])
    for i,node in enumerate(nodes):
        set32(b,node,objects[i]);set32(b,node+4,nodes[i+1]if i+1<len(nodes)else 0)
        set32(b,node+8,nodes[i-1]if i else head);set32(b,node+12,head)
def prepare(r,j):
    side=j&1;context=S+60*side;user=PLAYERS[side]
    pool=START+4*((j//2)%8)
    b=bytearray(r.randbytes(SIZE));s=bytearray(r.randbytes(120))
    for i,p in enumerate(PLAYERS):put(s,60*i+4,p)
    for k,off in enumerate((0x12800,0x12814,0x12828,0x1291c)):
        p=pool+off+16
        set32(b,p,(at(b,p)&~1)|((j//2>>k)&1))
    out=b.copy();q=pool+0x1283c;free=q+40
    allslots=[pool+i*SLOT for i in range(256)]
    queue(out,q,[]);queue(out,free,allslots)
    pointers=[pool+0x1293c]
    for slot in allslots:
        set32(out,slot+0x11c,side);set32(out,slot+0x120,user+0x22f8)
        set32(out,slot+0x124,context);pointers.append(slot+0x124)
    clocks(out,pool,True)
    for off,val in [(0x1288c,1),(0x1290c,at(b,user+0x2238)),(0x12914,fbits(-single(0x40490fdb)*.5)),(0x12918,0),(0x12938,side),(0x1293c,context)]:
        set32(out,pool+off,val)
    return b,bytes(s),pool,side,pointers,bytes(out),[(Q,q,0),(Q,free,0)]
def fixture(r,a,j):
    b=bytearray(r.randbytes(SIZE));sides=bytearray(r.randbytes(120))
    count=1+(j//3)%6 if a==RELEASE else j%7
    normal=(j//2)&1
    owned_attack=(j%13==0 and count)
    owned_region=(j%13==1 and count)
    disabled=j%9==2 and not owned_region
    pointers=[]
    for side,pool in enumerate(REG):
        put(sides,60*side+48,0 if disabled else pool)
        records=[pool+16+i*0xc8 for i in range(4)]
        if owned_region and side==normal:records[0]=RH
        for i,p in enumerate(records):
            key=(side<<16)|0x80|i
            set32(b,p+0x90,key);set32(b,p,key if p==RH else 0x80000000)
            set32(b,p+0xc4,S+60*side);pointers.append(p+0xc4)
        queue(b,pool+0x6414,records,4,j%4,j%5<2)
        queue(b,pool+0x643c,[pool+16+0xc8*8] if j&1 else [],4)
    for i in range(6):
        p=disp(i)
        set32(b,p+0x4d8,0xe40000+i);set32(b,p+0x540,0)
        b[p-DATA+0x644]=int(i!=4)
    set32(b,disp(1)+0x540,CHILD);set32(b,CHILD,disp(5));set32(b,CHILD+4,0)
    entries=[START+i*SLOT for i in range(count)]
    if owned_attack:entries[0]=AH
    for i,p in enumerate(entries):
        side=(normal+i)%2
        handle=(0,0xe40001,0xe40002,0xe50002,0xe40004)[(i+j)%5]
        rid=(side<<16)|0x80|(i%4)
        if j%7==2:rid=0
        if j%7==3:rid|=0x100
        if owned_region and not i:rid=(normal<<16)|0x80
        flags=0x80 if p==AH else 1
        for k,v in ((0x10,flags),(0x14,handle),(0xdc,rid),(0x118,0x80),(0x120,START),(0x124,S+side*60)):set32(b,p+k,v)
        pointers.append(p+0x124)
    queue(b,START+0x1283c,entries,0,j%4,j%3==0)
    queue(b,START+0x12864,[START+17*SLOT,START+23*SLOT] if j%3==1 else [])
    subject=START if a==RESET else entries[0 if owned_region or owned_attack else j%count]
    return b,bytes(sides),subject,entries,pointers

def predict(b,sides,base,entries,a,stats):
    out=b.copy();events=[]
    def unlink(node,free):
        previous=at(out,node+8);following=at(out,node+4);owner=at(out,node+12)
        if at(out,owner+16)==node:set32(out,owner+16,previous)
        if following:set32(out,following+8,previous)
        if previous:set32(out,previous+4,following)
        for k in (4,8,12):set32(out,node+k,0)
        if not free:return
        top=at(out,free+4)
        set32(out,node+4,top);set32(out,node+8,free);set32(out,free+12,free)
        if top:set32(out,top+8,node)
        set32(out,free+4,node)
        if at(out,free+16)==free:set32(out,free+16,node)
    def deallocate(p):
        events.extend(((ENTER,LOCK),(DELETE,p),(UNLOCK,LOCK)))
    def close_cursor(head):
        level=at(out,head+36)
        used=level+(1 if at(out,head+20+4*level) and level<3 else 0)
        set32(out,head+20+4*used,0);set32(out,head+36,max(0,used-1))
    def remove(key):
        region=get(sides,60*int(bool(key&0xf0000))+48)
        events.append((FIND,region,key))
        if not key:stats['zero']+=1;return
        q=region+0x6414;p=at(out,q+4)
        close_cursor(q)
        while p and at(out,at(out,p)+0x90)!=key:p=at(out,p+4)
        if not p:stats['miss']+=1;return
        e=at(out,p);events.append((RETIRE,e,key))
        heap=bool(at(out,e)&key)
        unlink(p,0 if heap else region+0x643c)
        set32(out,e+20,at(out,e+20)&~1);set32(out,e+0x90,0)
        if heap:deallocate(e)
        stats['region_heap'if heap else'region_reuse']+=1
    if a==RESET and not entries:stats['empty']+=1
    for p in entries if a==RESET else [base]:
        events.append((RELEASE,p));set32(out,p+0x9c,0)
        h=at(out,p+20);events.append((DISPOSE,p+20,h))
        if h:
            match=disp(h&65535)
            if at(out,match+0x4d8)==h and out[match-DATA+0x644]:
                set32(out,match+0x578,1);stats['visible']+=1
                sub=at(out,match+0x540)
                while sub:
                    set32(out,at(out,sub)+0x578,1);stats['child']+=1
                    sub=at(out,sub+4)
            else:stats['stale']+=1
        set32(out,p+20,0)
        if get(sides,at(out,p+0x124)-S+48):remove(at(out,p+0xdc))
        else:stats['disabled']+=1
        heap=bool(at(out,p+16)&at(out,p+0x118))
        unlink(p,0 if heap else at(out,p+0x120)+0x12864)
        set32(out,p+16,0)
        if heap:deallocate(p)
        stats['attack_heap' if heap else 'attack_reuse']+=1
    if a==RESET:
        close_cursor(base+0x1283c);clocks(out,base,False)
        fill(out,base+0x12894,120);events.append((FILL,base+0x12894,0,120))
    return bytes(out),events

def setup(c,full):
    v=c.v
    c.events=[];c.bad=[];c.held=False;c.active=INIT
    def writable(p,n):
        first=p&~4095
        v.mem_protect(first,((p+n+4095)&~4095)-first,UC_PROT_READ|UC_PROT_WRITE)
    writable(c.addr[S],120)
    watch=[Q]
    if full:
        v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
        v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
        writable(c.addr[LOCK],48);writable(c.addr[ANIM],4)
        watch.extend([RELEASE,DISPOSE,RETIRE,FIND,FILL,DELETE,ENTER,UNLOCK])
        if c.mode!='R':
            c.ticket=c.img.symbols['_release_ticket'];writable(c.ticket,12)
        else:
            v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
            # Block sizes inside the OS observer page include bytes decoded
            # past the hook. Check the actual executed addresses separately.
            def endpoint(vm,p,n,_):
                check(p in (PORT,PORT+16,PORT+32),'unregistered OS call')
            v.hook_add(UC_HOOK_CODE,endpoint,begin=PORT,end=PORT+4095)
            def primitive(vm,p,n,index):
                sp=vm.reg_read(SP)
                if index:
                    check(get(c.read(sp+4,4))==c.addr[LOCK]+8 and c.held==(index==2),'system lock')
                    c.held=index==1
                vm.reg_write(AX,0 if index else 41)
                vm.reg_write(SP,sp+(8 if index else 4));vm.reg_write(IP,get(c.read(sp,4)))
            for i,name in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
                ptr,=[a for a,x0 in c.img.imports.items() if x0==('kernel32.dll',name)]
                target=PORT+i*16
                v.mem_write(ptr,word(target));v.hook_add(UC_HOOK_CODE,primitive,i,begin=target,end=target)
    def entered(vm,p,n,fn):
        sp=vm.reg_read(SP);obj=vm.reg_read(CX)
        arg=lambda i:get(c.read(sp+4+i*4,4))
        if fn in (Q,FIND):event=(fn,obj,arg(0))
        elif fn==FILL:event=(fn,arg(0),arg(1),arg(2))
        elif fn==RELEASE:event=(fn,obj)
        elif fn in (RETIRE,DISPOSE):event=(fn,obj,get(c.read(obj+(0x90 if fn==RETIRE else 0),4)))
        elif fn in (ENTER,UNLOCK):
            check(arg(0)==c.addr[LOCK],'wrong guard');event=(fn,LOCK)
        else:
            check(fn==DELETE and arg(0)==c.owned and get(c.read(c.addr[LOCK]+44,4))==1,'invalid heap release')
            event=(fn,arg(0))
            if c.mode=='R':
                vm.reg_write(AX,0);vm.reg_write(SP,sp+4);vm.reg_write(IP,get(c.read(sp,4)))
        c.events.append(event)
    for fn in watch:
        p=c.addr[fn];v.hook_add(UC_HOOK_CODE,entered,fn,begin=p,end=p)
    def store(vm,k,p,n,x0,_):
        if STACK-65536<=p and p+n<=STACK:return
        if c.active==INIT:
            if c.pool<=p and p+n<=c.pool+ARENA:return
        else:
            if p==0 and n==4 or DATA<=p and p+n<=DATA+SIZE:return
            if c.addr[LOCK]<=p and p+n<=c.addr[LOCK]+48:return
            if c.mode!='R' and c.ticket<=p and p+n<=c.ticket+12:return
        if len(c.bad)<3:c.bad.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,store)

def execute(c,a,b,sides,base,side,pointers,owned,j):
    v=c.v;c.events.clear();c.bad.clear();c.active=a;c.pool=base;c.owned=owned
    v.mem_write(c.addr[S],sides)
    data=b.copy()
    if a!=INIT:
        v.mem_write(c.addr[LOCK],IDLE);v.mem_write(c.addr[ANIM],word(SCENE))
        for p in pointers:
            old=at(data,p);check(old in (S,S+60),'invalid fixture')
            set32(data,p,c.addr[S]+old-S)
        ticket=word(owned)+word(0xc8 if owned==RH else SLOT)+word(0)
        if c.mode!='R':v.mem_write(c.ticket,ticket)
    c.write(DATA,data)
    c.call(a,ecx=base,args=(side,) if a==INIT else (),limit=400000,clobber=j)
    actual=bytearray(c.read(DATA,SIZE))
    for p in pointers:set32(actual,p,at(actual,p)-c.addr[S]+S)
    intact=not c.bad and c.read(c.addr[S],120)==sides
    if a!=INIT:
        intact= intact and not c.held and c.read(0,4)==word(MASK) and c.read(c.addr[LOCK],48)==IDLE and c.read(c.addr[ANIM],4)==word(SCENE)
        if c.mode!='R':intact=intact and c.read(c.ticket,12)==(word(0)+ticket[4:8]+word(1) if owned else ticket)
    return bytes(actual),c.events[:],intact

def cover(c,a,plan):
    measured=load('retail' if c.mode=='R'else c.mode)['observed']
    n=measured[hex(c.addr[a])]['n']
    if a==INIT:return c.seen(a,n,[(Q,115)])
    allowed=[]
    for h in (DISPOSE,0x4cb710,0x4cb8b0,ENTER,UNLOCK,DELETE,FILL,FIND,RETIRE,RELEASE):
        if h==a:continue
        if c.mode=='R':sz=load('retail')['observed'][hex(h)]['n']
        else:sz=c.img.procs[c.addr[h]][0][1]
        allowed.append((h,sz))
    if c.mode=='R':
        for p,w in [(0x46233b,300),(0x462f2d,9),(PORT,4096)]:
            c.addr[p]=p;allowed.append((p,w))
    return c.seen(a,n,allowed)

def packed(row):return row[0]+repr(row[1:]).encode()
def direct(seed,count):
    plan,cpus=start();obs={};issues={};full=hex(RELEASE) in plan['procedures']
    for c in cpus.values():setup(c,full)
    for a in ([INIT,RELEASE,RESET]if full else[INIT]):
        h=hex(a);r=keyed(seed,'wk_attack/'+h)
        hashes={m:hashlib.sha256()for m in cpus};truth=hashlib.sha256();paths=Counter();failed=0
        for j in range(count):
            if a==INIT:
                b,sides,pool,side,pointers,want,order=prepare(r,j)
                paths['side_'+str(side)]+=1
            else:
                b,sides,pool,entries,pointers=fixture(r,a,j);side=None
                want,order=predict(b,sides,pool,entries,a,paths)
            releases=[k[1]for k in order if k[0]==DELETE]
            check(len(releases)<=1,'multiple test tickets')
            owned=releases[0]if releases else 0
            expected=(want,order,True);truth.update(packed(expected))
            for m,c in cpus.items():
                got=execute(c,a,b,sides,pool,side,pointers,owned,j)
                hashes[m].update(packed(got))
                if got!=expected:
                    failed+=1
                    pos=mismatch(got[0],want)
                    first=dict(case=j,off=pos,at=hex(DATA+pos)if pos!=None else None,
                        bytes=[s[pos:pos+8].hex()for s in (got[0],want)]if pos!=None else None,
                        events=[got[1][:9],order[:9]],outside=c.bad[:],intact=got[2])
                    if m=='R':raise ValueError('native '+h+' '+str(first))
                    entry=issues.setdefault(h,{}).setdefault(m,dict(first=first,n=0));entry['n']+=1
        blocks={m:cover(c,a,plan)for m,c in cpus.items()}
        obs[h]=dict(cases=count,failures=failed,expected=truth.hexdigest(),hashes={m:d.hexdigest()for m,d in hashes.items()},
            blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=paths,
            models=[] if a==INIT else ['OS thread, allocation lock and heap ownership boundary; static dependency 54F020 unresolved'])
    calls=sum(c.calls for c in cpus.values())
    check(calls==count*len(obs)*3,'joint call count')
    return dict(summary=dict(cases=count*len(obs),invocations=calls,roots=len(obs),failures=sum(o['failures']for o in obs.values())),observations=obs,differences=issues)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
