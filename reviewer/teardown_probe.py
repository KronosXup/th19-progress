"""Observe receivers, removal order, all public writes and actual private release.
Never execute native APIs, heap calls or display routines. Model virtual endpoints and OS synchronization."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
DIRECT=(0x4e3740,0x4e54d0,0x4ecba0,0x51a6e0,0x523840,0x5376f0,0x553e60,0x55c150)
SIDES={0x4dd9e0:0x5d1a80,0x4eda10:0x5d1a7c,0x4f7160:0x5d1a70,0x505e40:0x5d1a88,0x50b440:0x5d1a68,0x51fd30:0x5d1a90,0x521af0:0x5d1a6c,0x5535e0:0x5d1a84}
SINGLE={0x507c40:0x5d1a40,0x51e090:0x5d1bdc,0x55bc40:0x5d1c18}
BASE=0x5d1a60
PAUSED_EXIT=0x516cf0
EXIT=0x4b9fa0
CHAIN=0x4133d0
DETACH=0x418bd0
PLAIN=0x4078c0
CLOSE=0x4077b0
RECEIVER=0x402860
ROOTS=(*DIRECT,*SIDES,*SINGLE,PAUSED_EXIT,EXIT,CHAIN,DETACH,PLAIN,RECEIVER)
TASK=DATA+0x100
ITEM=DATA+0x300
TABLE=DATA+0x1880
HEAD=DATA+0x1b00
BEFORE=DATA+0x1b40
AFTER=DATA+0x1b80
ARENA=0x1c00
BLOCK=0x200
PAUSE=0x5d1a54
FLAG=0x62eef0
GUARD=0x62ad48
ENTER=0x46230c
LEAVE=0x46231d
RELEASE=0x4633ed
IMPORT=0x57b058
COOKIE=0x462f2d
PORT=0x3500000
FINISH=PORT
HIGH=PORT+16
HANDLE=PORT+32
LOCK_OS=PORT+64
INIT=word(0x101)+bytes(36)+word(-1)+word(0)
KERNEL=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
SIZES={BASE:120,FLAG:4,PAUSE:4,**{p:4 for p in SINGLE.values()}}
def protected(c,p,n):
    check(p>=c.img.code_end,'writable address overlaps code')
    c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
def setup(c):
    v=c.v
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0x24,word(41));v.mem_write(0,word(MASK))
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(PORT,b'\xcc'*4096)
    for k,n in SIZES.items():protected(c,c.addr[k],n)
    protected(c,c.addr[GUARD],48)
    c.registry=None
    if c.mode!='R':
        c.registry=c.img.symbols['_ownership'];protected(c,c.registry,132)
    c.locked=False;c.depth=0;c.trace=[];c.bad=[];c.os=Counter();c.done=[]
    def write(vm,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if c.addr[GUARD]<=p and p+n<=c.addr[GUARD]+48:return
        if c.registry and c.registry+4<=p and p+n<=c.registry+132:
            if n!=4 or value!=0:c.bad.append(('ticket',p-c.registry,n,value))
            return
        if DATA<=p and p+n<=DATA+ARENA:loc=p
        else:
            loc=next((base+p-c.addr[base]for base,size in SIZES.items()if c.addr[base]<=p and p+n<=c.addr[base]+size),None)
            if loc is None:c.bad.append(('outside',hex(p),n));return
        c.trace.append(('write',loc,n,value&((1<<(n*8))-1)))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    def intercept(vm,p,n,k):
        sp=v.reg_read(SP);arg=get(c.read(sp+4,4))
        if k in (ENTER,LEAVE):
            check(arg==c.addr[GUARD] and c.depth==int(k==LEAVE),'bad lock order')
            c.depth=1-c.depth;c.trace.append(('enter'if k==ENTER else'leave',));return
        if k==RELEASE:
            check(c.depth==1 and arg not in c.done and arg in c.original,'invalid or duplicated release')
            c.trace.append(('free',arg));c.done.append(arg)
            if c.mode!='R':return
            pop=0
        elif k in (FINISH,HIGH):
            check(not c.depth,'cleanup inside lock')
            obj=v.reg_read(CX);check(obj in c.original and obj not in c.done,'stale cleanup target')
            c.trace.append(('finish',34 if k==HIGH else 0,obj,arg));pop=4
        elif k==HANDLE:
            check(not c.depth,'native close inside lock')
            c.trace.append(('close',arg));pop=4
        else:raise AssertionError(k)
        v.reg_write(CX,0x40500000|len(c.trace));v.reg_write(DX,0x40540000|len(c.trace))
        v.reg_write(AX,c.reply);v.reg_write(SP,sp+4+pop);v.reg_write(IP,get(c.read(sp,4)))
    for k in (ENTER,LEAVE,RELEASE,FINISH,HIGH):
        if k in (FINISH,HIGH,HANDLE):c.addr[k]=k
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,intercept,k,begin=p,end=p)
    if c.mode=='R':
        def os(v,p,n,k):
            sp=v.reg_read(SP)
            if k:
                check(get(c.read(sp+4,4))==GUARD+8 and c.locked==(k==2),'unexpected OS lock')
                c.locked=k==1
            c.os[k]+=1
            v.reg_write(AX,41 if not k else 0);v.reg_write(SP,sp+(8 if k else 4));v.reg_write(IP,get(c.read(sp,4)))
        for j,name in enumerate(KERNEL):
            matches=[k for k,t in c.img.imports.items()if t==('kernel32.dll',name)]
            check(len(matches)==1,'unexpected OS endpoint')
            p=LOCK_OS+16*j;v.mem_write(matches[0],word(p));v.hook_add(UC_HOOK_CODE,os,j,begin=p,end=p)
def fixture(r,j,a):
    buf=bytearray(r.randbytes(ARENA));globals0={k:r.randbytes(n)for k,n in SIZES.items()}
    ptr=ITEM if j%3 else 0;instances=[ptr]if ptr else []
    param={};tags=[];level=j%4;limit=0
    def write(p,val):put(buf,p-DATA,val)
    def link(p,value,next,prev,owner):
        for k,v in enumerate([value,next,prev,owner]):write(p+4*k,v)
    for k in range(35):write(TABLE+4*k,FINISH if k==0 else HIGH if k==34 else 0)
    write(ITEM,TABLE)
    if a in DIRECT:param=dict(ecx=ptr)
    elif a in SIDES:
        side=j%2;off=SIDES[a]-BASE+60*side
        globals0[BASE]=paint(globals0[BASE],off,ptr);param=dict(ecx=side);tags.append('side_'+str(side))
    elif a in SINGLE:globals0[SINGLE[a]]=word(ptr)
    elif a==PAUSED_EXIT:globals0[PAUSE]=word(ptr)
    elif a in (PLAIN,RECEIVER,CLOSE,EXIT):
        param=dict(args=(ptr,),pop=int(a!=EXIT))
        if a==CLOSE:
            write(ITEM+0x78,r.choice([0,1,1,2,MASK]))
            write(ITEM+0x8c,r.choice([0,0xf00d,MASK,r.getrandbits(32)]))
    elif a==DETACH:
        instances=[ITEM];ptr=ITEM;param=dict(ecx=ITEM)
        me=ITEM+0x128
        owner=HEAD if j%4 else 0;left=BEFORE if j&1 else 0;right=AFTER if j&2 else 0
        link(me,ITEM,right,left,owner)
        if left:write(left+4,me)
        if right:write(right+8,me)
        write(HEAD+16,me if j%5 else BEFORE)
    elif a==CHAIN:
        limit=[0,1,2,3,4,5,7,8][(j//4)%8];instances=[ITEM+k*BLOCK for k in range(limit)]
        r.shuffle(instances);ptr=TASK;param=dict(ecx=TASK)
        owner=TASK+0x10;nodes=[item+8 for item in instances]
        link(owner,0,nodes[0]if nodes else 0,0,0);write(owner+16,nodes[-1]if nodes else owner)
        for k,(item,node) in enumerate(zip(instances,nodes)):
            write(item,TABLE)
            link(node,item,nodes[k+1]if k+1<limit else 0,nodes[k-1]if k else owner,owner)
        write(TASK+0x34,level);write(TASK+0x24+4*level,0 if j%7 in [0,1,2]else owner)
        tags.extend(['level_'+str(level),'length_'+str(limit)])
    else:raise ValueError('unknown release')
    tags.append('owned'if instances else'empty')
    original=list(instances);r.shuffle(original)
    return (bytes(buf),globals0,original),param,tags,r.getrandbits(32)
def predict(a,state,param):
    b,g,original=state;out=bytearray(b);glob=g.copy();events=[];labels=[];released=[]
    def read(p):return get(out,p-DATA)
    def write(p,v):
        if DATA<=p<DATA+ARENA:put(out,p-DATA,v)
        else:
            base=next(k for k in SIZES if k<=p and p+4<=k+SIZES[k])
            glob[base]=paint(glob[base],p-base,v)
        events.append(('write',p,4,v&MASK))
    def unlink(node):
        to=read(node+4);frm=read(node+8);parent=read(node+12)
        if parent and read(parent+16)==node:
            write(parent+16,frm);labels.append('repair_tail')
        if to:write(to+8,frm)
        if frm:write(frm+4,to)
        for k in [4,8,12]:write(node+k,0)
    def dispose(p,slot=0):
        if not p:return
        if slot is not None:events.append(('finish',slot,p,0))
        events.extend([('enter',),('free',p),('leave',)]);released.append(p)
    ret=0 if a in (EXIT,DETACH)else None
    if a in DIRECT:dispose(param['ecx'])
    elif a in (PLAIN,RECEIVER,CLOSE,EXIT):
        p=param['args'][0]
        if a==CLOSE and p and read(p+0x78)==1:
            events.append(('close',read(p+0x8c)));write(p+0x8c,MASK);labels.append('close_handle')
        dispose(p,None if a in (CLOSE,PLAIN)else 0)
    elif a in SINGLE:dispose(get(glob[SINGLE[a]]))
    elif a==PAUSED_EXIT:
        write(FLAG,0);dispose(get(glob[PAUSE]))
    elif a in SIDES:
        p=SIDES[a]+60*param['ecx'];obj=get(glob[BASE],p-BASE)
        dispose(obj)
        if obj or a not in (0x50b440,0x51fd30):write(p,0);labels.append('slot_cleared')
        else:labels.append('no_write')
    elif a==DETACH:
        unlink(ITEM+0x128);dispose(ITEM)
    elif a==CHAIN:
        index=read(TASK+0x34)
        if read(TASK+0x24+4*index):
            index+=1;write(TASK+0x34,index)
            if index>=4:index=3;write(TASK+0x34,3);labels.append('clamp')
        pending=TASK+0x24+4*index
        node=read(TASK+0x14)
        if not node:write(pending,0)
        visited=set()
        while node:
            check(node not in visited,'cycle in supplied list');visited.add(node)
            obj=read(node);successor=read(node+4)
            write(pending,successor);unlink(obj+8);dispose(obj,34);node=successor
        write(pending,0)
        if index>0:write(TASK+0x34,index-1)
        write(TASK+0x38,0)
    check(sorted(released)==sorted(original),'oracle did not drain ownership')
    return (bytes(out),glob,[0]*len(original)),ret,events,labels
def restore(c,state,reply):
    b,g,owners=state;c.reply=reply;c.original=owners
    c.write(DATA,b)
    for k,d in g.items():c.v.mem_write(c.addr[k],d)
    c.v.mem_write(c.addr[GUARD],INIT)
    if c.registry:c.v.mem_write(c.registry,word(len(owners))+b''.join(word(z) for z in owners)+bytes([0xa7])*(128-4*len(owners)))
def snapshot(c):
    owners=[0 if p in c.done else p for p in c.original]
    if c.registry:
        d=word(len(owners))+b''.join(word(z)for z in owners)+bytes([0xa7])*(128-4*len(owners))
        check(c.read(c.registry,132)==d,'storage ownership mismatch')
    return c.read(DATA,ARENA),{k:c.read(c.addr[k],n)for k,n in SIZES.items()},owners
def call(c,a,param,j):
    c.done.clear();c.os.clear();c.trace.clear()
    value=c.call(a,**param,clobber=j)
    check(c.depth==0 and not c.locked and c.read(c.addr[GUARD],48)==INIT,'allocation lock not released')
    if c.mode=='R':check(c.os[1]==c.os[2]==len(c.done)and bool(c.os[0])==bool(c.done),'OS calls not balanced')
    return snapshot(c),value if a in (EXIT,DETACH)else None,list(c.trace)
def cover(c,plan,a):
    def length(t):
        if c.mode!='R':return c.img.procs[c.addr[t]][0][1]
        if hex(t)in plan['procedures']:return plan['procedures'][hex(t)]['length']
        return {RELEASE:5,ENTER:17,LEAVE:30,COOKIE:9}[t]
    allow=[(t,length(t))for t in (ENTER,LEAVE,RELEASE)]
    if c.mode=='R':
        allow.append((COOKIE,length(COOKIE)))
        for t,n in [(0x46233b,300),(LOCK_OS,48)]:
            c.addr[t]=t;allow.append((t,n))
    if a==CLOSE:allow.append((HANDLE,1))
    elif a!=PLAIN:allow.append((HIGH if a==CHAIN else FINISH,1))
    # The final CC is part of the required PDB extent, never an executed instruction.
    # Preserve both checks and forbid entering the CC byte in either executable.
    row=plan['procedures'][hex(a)]
    check(row['pdb']==row['length']+1,'terminal rule')
    if c.mode!='R':check(length(a)==row['pdb'],'unexpected compiler extent')
    check(c.img.read(c.addr[a]+row['length'],1)==b'\xcc','missing trap')
    return c.seen(a,row['length'],allow)
def bundle(state,value,events):
    b,g,items=state
    return b+b''.join(g[k]for k in sorted(g))+b''.join(map(word,items))+(word(value)if value is not None else b'')+repr(events).encode()
def run(seed,n):
    plan,cpus=start();obs={};errors={};count=0
    for c in cpus.values():setup(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h)
        stats=Counter();expected=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};fails=0
        for j in range(n):
            initial,param,paths,reply=fixture(r,j,a)
            predicted,ret,events,tags=predict(a,initial,param);data=bundle(predicted,ret,events)
            expected.update(data);count+=1;stats.update(paths);stats.update(tags)
            for m,c in cpus.items():
                restore(c,initial,reply)
                try:actual,got,trace=call(c,a,param,j)
                except Exception as e:raise ValueError((hex(a),m,j,c.trace[:4],str(e)))from e
                result=bundle(actual,got,trace);hashes[m].update(result)
                if result!=data or c.bad:
                    fails+=1;index=mismatch(trace,events);k=0 if index is None else max(0,index-1)
                    errors.setdefault(h,{}).setdefault(m,dict(index=j,first=mismatch(result,data),event=index,actual=trace[k:k+4],expected=events[k:k+4],ret=[ret,got],outside=c.bad[:2]))
                    c.bad.clear()
        blocks={m:cover(c,plan,a)for m,c in cpus.items()}
        obs[h]=dict(cases=n,models=plan['procedures'][h]['details']['models'],failures=fails,paths=stats,expected=expected.hexdigest(),
                 hashes={m:v.hexdigest()for m,v in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=count,invocations=sum(c.calls for c in cpus.values()),roots=len(obs),failures=sum(z['failures']for z in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
