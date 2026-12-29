"""Validate list construction, ordering, lock lifetime and the two final device service call sites.
Each guest owns its memory. Only the real reference's two output services and kernel imports are
substituted. No guest receives a constructed list, cache invalidation, count or return value."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
A=DATA+0x1000
SIZE=0x6000
MANAGER=0x5d19bc
GUARD=0x62aec8
ROUTE=0x4cc5a0
PREPARE=0x4cc030
SUBMIT=0x4c50f0
ENTER=0x46230c
LEAVE=0x46231d
LOCK_INIT=word(0x101)+bytes(36)+word(-1)+word(0)
OS_BASE=0x3500000
NAMES=['GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive']
def setup(c):
    v=c.v;v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0x24,word(41))
    guard=c.addr[GUARD]
    check(guard>=c.img.code_end,'lock page')
    v.mem_protect(guard&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(guard,LOCK_INIT);c.held=False;c.trace=[];c.bad=[];c.depth=0
    def watch(v,k,p,n,val,unused):
        if STACK-65536<=p and p+n<=STACK:return
        if A<=p and p+n<=A+SIZE:return
        if guard<=p and p+n<=guard+48:return
        if p==0 and n==4:return
        c.bad.append((hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,watch)
    def record(v,p,size,a):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if a in (ENTER,LEAVE):
            check(get(c.read(sp+4,4))==guard,'wrong lock')
            c.depth+=1 if a==ENTER else -1
            check(c.depth==(1 if a==ENTER else 0),'bad nesting')
            c.trace.append(('open',)if a==ENTER else('close',));return
        remote=get(c.read(c.addr[MANAGER],4))
        count=get(c.read(remote+0xd4,4));cache=get(c.read(remote+0x70c,4))
        if a==ROUTE:
            c.trace.append(('group',cx,get(c.read(sp+4,4)),cache,count))
            return
        check(c.depth==1 and get(c.read(guard+44,4))==1,'work outside lock')
        n=2 if a==PREPARE else 1
        args=struct.unpack('<'+'I'*n,c.read(sp+4,n*4))
        c.trace.append(('prepare'if n==2 else 'submit',cx,*args,cache,count))
        if c.mode=='R':
            v.reg_write(AX,0);v.reg_write(SP,sp+4+n*4);v.reg_write(IP,get(c.read(sp,4)))
    for key in (ENTER,LEAVE,ROUTE,PREPARE,SUBMIT):
        p=c.addr[key];v.hook_add(UC_HOOK_CODE,record,key,begin=p,end=p)
    if c.mode!='R':return
    v.mem_map(OS_BASE,4096,UC_PROT_READ|UC_PROT_EXEC)
    def os_call(v,p,n,i):
        sp=v.reg_read(SP)
        if i:
            check(get(c.read(sp+4,4))==guard+8,'unrelated OS call')
            check(c.held==(i==2),'unbalanced OS lock')
            c.held=i==1
        v.reg_write(AX,41 if i==0 else 0);v.reg_write(SP,sp+(8 if i else 4));v.reg_write(IP,get(c.read(sp,4)))
    for i,n in enumerate(NAMES):
        slot=[p for p,x in c.img.imports.items()if x==('kernel32.dll',n)]
        check(len(slot)==1,'wrong import')
        target=OS_BASE+16*i;v.mem_write(slot[0],word(target))
        v.hook_add(UC_HOOK_CODE,os_call,i,begin=target,end=target)
def primary(x):return {43:26,**dict(zip(range(44,52),range(29,37)))}.get(x,x)
def secondary(x):return {26:43,**dict(zip(range(29,37),range(44,52)))}.get(x,45)
def initial(r,j,key,meta):
    direct=key in (0x4cc840,0x4cc8e0)
    # Use a separate receiver and global on half the cases. All heads and nodes are real linked objects.
    remote=(j&1)*0x800;data=bytearray(r.randbytes(SIZE))
    counter=r.choice([0,1,0xfffffffe,0xffffffff,r.getrandbits(32)])
    put(data,remote+0xd4,counter);put(data,remote+0x70c,r.getrandbits(32))
    rate=meta.get('layer',r.choice([*range(52),-1,52,-0x80000000,0x7fffffff]))
    objects=r.sample(range(12),12);lists=[];events=[]
    for k in range(4):
        group=0x714+0x20*(k//2);head=group+8*(k&1)
        n=0 if j%17==0 else 3 if j%4==0 else r.randrange(4)
        members=[];fn=secondary if k%2 else primary
        choices=[z for z in range(-1,55)if fn(z)==rate]
        if fn(rate)==rate:choices.append(rate)
        for i in range(n):
            offset=0x1000+objects.pop()*0x600
            level=r.choice(choices) if choices and (j%4==0 or i==0) else r.choice([r.randrange(-4,56),-2147483648,2147483647])
            status=0 if j%4==0 or i==0 else r.choice([0,1,2,MASK])
            put(data,offset+0x18,level);put(data,offset+0x578,status)
            members.append((offset,fn(level)==rate and status==0))
        links=[A+o+0x50c for o,_ in members]
        put(data,head,links[0]if links else 0);put(data,head+4,links[-1]if links else 0)
        for i,(o,_)in enumerate(members):
            data[o+0x50c:o+0x51c]=word(A+o)+word((links+[0])[i+1])+word(links[i-1]if i else 0)+word(0)
        lists.append([o for o,test in members if test])
    out=bytearray(data)
    if not direct:
        if meta['invalidate']:put(out,remote+0x70c,-1)
        cache=get(out,remote+0x70c)
        events.extend([('group',A,rate,cache,counter),('open',)])
    side=j%2;selected=2*side+(key==0x4cc840)
    for k in ([selected]if direct else range(4)):
        group=0x714+(k//2)*0x20;header=group+0x10
        current=lists[k]
        out[header:header+16]=word(A+group)+bytes(12)
        prior=header
        for o in current:
            node=o+0x51c
            put(out,prior+4,A+node)
            out[node:node+16]=word(A+o)+word(0)+word(A+prior)+word(0)
            prior=node
        if not direct and current:
            events.append(('prepare',A,rate,k//2,cache,counter))
            for o in current:
                events.append(('submit',A+remote,A+o,cache,counter));counter=(counter+1)&MASK
            put(out,remote+0xd4,counter)
    if not direct:events.append(('close',))
    params=dict(ecx=A+0x714+side*0x20,args=(rate,)) if direct else dict(ecx=0x66778899,args=(A,),pop=0)
    return data,A+remote,params,out,events,(len(lists[selected])if direct else 1)
def pack(buf,trace,result):return bytes(buf)+word(result)+repr(trace).encode()
def test(seed,per_callback,per_select):
    plan,cpus=start();obs={};errors={};total=0
    for c in cpus.values():setup(c)
    for h,row in plan['procedures'].items():
        a=int(h,16);meta=row['details'];r=keyed(seed,h);direct='layer'not in meta
        n=per_select if direct else per_callback
        digests={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256();failed=0;counts=Counter()
        for j in range(n):
            initial_data,remote,params,output,events,expected=initial(r,j,a,meta)
            want=pack(output,events,expected);ref.update(want);total+=1
            counts['separate_global']+=remote!=A
            counts.update(t[0]for t in events)
            if direct:counts['matched_'+str(expected)]+=1
            for m,c in cpus.items():
                c.v.mem_write(c.addr[MANAGER],word(remote));c.v.mem_write(0,word(MASK));c.write(A,initial_data);c.trace.clear()
                result=c.call(a,**params,clobber=j,limit=36000)
                check(not c.held and not c.depth and c.read(0,4)==word(MASK)and c.read(c.addr[GUARD],48)==LOCK_INIT,'unbalanced return')
                got=pack(c.read(A,SIZE),c.trace,result);digests[m].update(got)
                if got!=want or c.bad:
                    failed+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,offset=mismatch(got,want),wanted=events[:7],seen=c.trace[:7],ret=[expected,result],outside=c.bad[:3]))
                    c.bad.clear()
        blocks={}
        for m,c in cpus.items():
            p=c.addr[a];length=row['length']if m=='R'else c.img.procs[p][0][1]
            points=sorted((x-p,n)for x,n in c.blocks if p<=x<p+length)
            check(points and all(x+n<=length for x,n in points),'invalid observed root')
            if direct:check(len(points)==len(c.blocks),'leaf escaped')
            c.blocks.clear();blocks[m]=points
        obs[h]=dict(cases=n,failures=failed,models=meta.get('models',[]),counts=counts,expected=ref.hexdigest(),hashes={m:t.hexdigest()for m,t in digests.items()},
                    blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=total,invocations=sum(x.calls for x in cpus.values()),roots=len(obs),failures=sum(v['failures']for v in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],*map(int,sys.argv[2:]))))
