"""EX child traversal with controlled callbacks, plus the real Reigeki object in its owner's list."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_chargefx_probe import *
from wk_marker_probe import SIDES,rd,protect,service_writes,first_delta
LOOP,FINISH,UPDATE=0x50d640,0x53b280,0x53b3a0
REAL_TABLE,SLOT0,BASE_TABLE,CLEAN=0x5a8ab8,0x417130,0x5a8b70,0x4068d0
GUARD,FREE,ENTER,LEAVE=0x62ad48,0x4633ed,0x46230c,0x46231d
PARENT=DATA+0x65000;METER=PARENT+0x200;CALLS=PARENT+0x700
TYPED=CALLS+0x400;SIZE=0x1000;V_UPDATE=0x3500020;V_RETIRE=0x3500040
def meter(side):return METER+side*0x200
def make(s,j,side):
    q=bytearray(s.randbytes(SIZE))
    put(q,0xcc,side)
    first=(0,1,98,99,100)[(j//2)%5]
    for k in range(2):
        start=meter(k)-PARENT;put(q,start+64,0xa100+k)
        for t in range(100):put(q,start+68+t*4,(t+100 if t<first else 0))
    return q
def layout(n):return CALLS+0x80*n
def controlled(seed,n):
    plan,cpus=start();h=hex(LOOP);paths=Counter();obs={};bad={}
    for c in cpus.values():
        c.v.hook_del(c.hook)
        c.length=plan['procedures'][h]['length']if c.mode=='R'else c.img.procs[c.addr[LOOP]][0][1]
        c.sidebase=c.addr[SIDES];check(c.addr[SIDES+56]==c.sidebase+56,'side array')
        c.v.mem_map(V_UPDATE&~4095,4096,UC_PROT_READ|UC_PROT_EXEC)
        c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[LOOP],end=c.addr[LOOP]+c.length-1)
        def change(vm,k,p,w,v,c):
            if STACK-65536<=p and p+w<=STACK:return
            check(PARENT<=p and p+w<=PARENT+SIZE,'external write')
            c.stores.append((p,w,v&((1<<(8*w))-1)))
        def invoke(vm,p,w,c):
            t=vm.reg_read(CX);sp=vm.reg_read(SP);d=rd(c,PARENT+0x84);pc=rd(c,sp)
            check(t in c.instances and d<4 and len(c.events)<16 and c.addr[LOOP]<=pc<c.addr[LOOP]+c.length,'callback frame')
            ret=rd(c,t+0x58)if p==V_UPDATE else 0x7520001
            c.events.append(('step'if p==V_UPDATE else 'release',t,d,rd(c,PARENT+0x74+d*4),ret))
            if p==V_UPDATE and rd(c,t+0x5c):c.write(PARENT+0x74+d*4,word(0))
            vm.reg_write(SP,sp+4);vm.reg_write(AX,ret);vm.reg_write(CX,0x43ab);vm.reg_write(DX,0x4cd4);vm.reg_write(IP,pc)
        c.v.hook_add(UC_HOOK_MEM_WRITE,change,c)
        for p in (V_UPDATE,V_RETIRE):c.v.hook_add(UC_HOOK_CODE,invoke,c,begin=p,end=p)
    hashes,writes=({m:hashlib.sha256()for m in cpus}for _ in range(2));truth=hashlib.sha256()
    for j in range(n):
        side=j%2;depth=(j//10)%4;busy=(j//40)%2;count=(j//2+j//10)%7
        r=keyed(seed,h+'/queue/'+str(j));b=make(r,j,side);g=bytearray(r.randbytes(120))
        for s in (0,1):put(g,60*s+56,meter(s))
        put(b,0x84,depth);put(b,0x74+4*depth,CALLS+0x60 if busy else 0)
        put(b,0x64,CALLS+0x60 if count else 0)
        put(b,TYPED-PARENT+8,V_UPDATE);put(b,TYPED-PARENT+20,V_RETIRE)
        for i in range(count):
            q=layout(i)-PARENT
            for at,val in [(0,TYPED),(0x54,int((j+i)%3==2)),(0x58,(0,MASK,1,2)[(i+j)%4]),(0x5c,int((j+i)%17==0)),
                           (0x60,layout(i)),(0x64,layout(i+1)+0x60 if i+1<count else 0)]:put(b,q+at,val)
        expected=bytearray(b);ev=[];base=meter(side)-PARENT
        d=depth
        if busy:
            d=min(3,d+1);put(expected,0x84,d);paths['busy']+=1
            if depth==3:paths['cap']+=1
        place=0x74+d*4
        if not count:put(expected,place,0);paths['empty']+=1
        for i in range(count):
            t=layout(i);q=t-PARENT;nxt=get(b,q+0x64);ret=get(b,q+0x58)
            put(expected,place,nxt);ev.append(('step',t,d,nxt,ret))
            if get(b,q+0x5c):put(expected,place,0);paths['redirect']+=1
            if ret:
                if not get(b,q+0x54):
                    for a in range(base+68,base+468,4):
                        if not get(expected,a):
                            put(expected,a,get(b,base+64));paths['placed']+=1
                            if a==base+464:paths['last']+=1
                            break
                    else:paths['full']+=1
                else:paths['settled']+=1
                ev.append(('release',t,d,get(expected,place),0x7520001))
            else:paths['keep']+=1
            if not get(expected,place):break
        truth.update(expected+repr((ev,0)).encode())
        for m,c in cpus.items():
            c.write(PARENT,b);c.v.mem_write(c.sidebase,bytes(g))
            c.events=[];c.stores=[];c.instances={layout(i)for i in range(count)}
            ret=c.call(LOOP,ecx=PARENT,clobber=j)
            found=c.read(PARENT,SIZE)
            check(c.read(c.sidebase,120)==g,'changed side table')
            hashes[m].update(found+repr((c.events,ret)).encode());writes[m].update(repr(c.stores).encode())
            if m=='R':base_w=c.stores
            if found!=expected or c.events!=ev or ret or c.stores!=base_w:
                check(m!='R','queue expectation '+str((j,mismatch(found,expected),ev,c.events)))
                bad.setdefault(h,{}).setdefault(m,dict(n=0,first=j,delta=mismatch(found,expected)))['n']+=1
    groups={m:c.seen(LOOP,c.length)for m,c in cpus.items()}
    return dict(cases=n,blocks=groups,paths=paths,failures=sum(t['n']for t in bad.get(h,{}).values()),same_observed_blocks=groups['R']==groups['A']==groups['B'],
            models=['Controlled slot 2 and slot 5 callbacks. A separate replay executes both role methods.'],expected=truth.hexdigest(),
            hashes={m:q.hexdigest()for m,q in hashes.items()},writes={m:q.hexdigest()for m,q in writes.items()}),bad
def install(c,obj,retail):
    c.object=obj;c.lock=c.addr[GUARD];v=c.v
    check(c.lock+44==c.addr[GUARD+44],'guard offset')
    c.mutex[c.lock]=2
    c.ticket=c.img.symbols['_actor_heap']if c.mode!='R'else None
    protect(c,c.lock,48)
    if c.ticket:protect(c,c.ticket,12)
    c.regions.extend([(PARENT,SIZE),(c.lock,48)])
    for ix,wordptr in [(0,SLOT0),(1,0x53b920),(2,UPDATE),(5,FINISH)]:
        va=REAL_TABLE+4*ix
        check(va in retail.reloc and rd(c,va)==wordptr and retail.code(wordptr),'slot identity')
    def route(vm,p,n,_):
        a=c.addr[LOOP];caller=rd(c,vm.reg_read(SP))
        check(a<=caller<a+c.img.procs[a][0][1] and vm.reg_read(CX)==obj and rd(c,obj)==REAL_TABLE,'bad child dispatch')
        c.routes.append(p)
        vm.reg_write(IP,c.addr[p])
    def get_event(vm,p,n,h):
        sp=vm.reg_read(SP);arg=rd(c,sp+4);ctx=vm.reg_read(CX)
        if h in (UPDATE,FINISH):
            check(ctx==obj and rd(c,obj)==REAL_TABLE,'role start')
            c.callsites.append(('child_method',h))
        elif h==SLOT0:
            check(ctx==obj and arg==0 and rd(c,obj)==REAL_TABLE,'destructor')
            c.callsites.append(('destroy',ctx,arg))
        elif h==CLEAN:
            check(ctx==obj+0x13c and rd(c,obj)==BASE_TABLE and not rd(c,ctx+0x570)and not rd(c,ctx+0x55c),'embedded resource')
            c.callsites.append(('embedded',ctx))
        elif h==FREE:
            check(arg==obj and c.live and rd(c,obj)==BASE_TABLE and c.read(c.lock+40,8)==word(41)+word(1),'release context')
            check(not any(c.read(obj+0x12c,12)) and not any(c.read(obj+0x77c,12)),'release before detach')
            c.callsites.append(('free',arg));c.live=False
            if c.mode=='R':
                vm.reg_write(AX,0x10913100);vm.reg_write(SP,sp+4);vm.reg_write(IP,rd(c,sp))
    if c.mode!='R':
        for h in (UPDATE,FINISH):v.hook_add(UC_HOOK_CODE,route,None,begin=h,end=h)
    for h in (UPDATE,FINISH,SLOT0,CLEAN,FREE):
        p=h if h in (SLOT0,CLEAN)else c.addr[h]
        v.hook_add(UC_HOOK_CODE,get_event,h,begin=p,end=p)
def arm(state,obj,style=1):
    b=list(state);parent=bytearray(b[26]);unit=bytearray(b[17])
    root=PARENT+0x60;node=obj+0x128
    prev=PARENT+0xc00 if style in (2,3)else root if style else 0
    nxt=PARENT+0xc40 if style in (2,4)else 0
    if prev and prev!=root:put(parent,prev-PARENT+4,node)
    if nxt:put(parent,nxt-PARENT+8,node)
    put(parent,0x64,(prev if prev!=root else node)if style else 0)
    put(parent,0x70,(nxt or node)if style else root)
    check(get(unit,0x128)==obj and unit[0x12c:0x138]==bytes(12),'constructor link')
    unit[0x12c:0x138]=word(nxt)+word(prev)+word(root if style else 0)
    b[17]=bytes(unit);b[26]=bytes(parent)
    return tuple(b)
def retire_seed(b,d,obj,r):
    j=d['j'];item=bytearray(b[17]);ob=bytearray(b[0])
    item[0x128:0x138]=word(obj)+bytes(12)
    for k,i in enumerate((1,2,5)):
        slot=mark(i);value=((0x9120+i)<<16)|i
        flag=(j//(4**k))%4
        put(ob,slot+0x4d8,value);ob[slot+0x644]=int(flag!=3)
        put(item,0x77c+4*k,(value,0,value^65536,value)[flag])
        put(ob,slot+0x540,0)
    if j%3:
        for par,child in [(1,3),(3,0)][:j%3]:
            put(ob,mark(par)+0x540,ptr(child)+0x52c);put(ob,mark(child)+0x540,0)
            dest=mark(child)+0x52c
            ob[dest:dest+16]=word(ptr(child))+word(0)+word(ptr(par)+0x53c)+word(0)
    return arm((bytes(ob),*b[1:17],bytes(item),*b[18:]),obj,j%5)
def projection(w,requests):
    count=0;events=[]
    for p,n,x in w:
        if p==GUARD+40 and x==41:
            events.append((GUARD+8,4,41));count+=1
        events.append((p,n,x))
        if p==GUARD+40 and x==MASK:events.append((GUARD+8,4,0))
    remaining=requests.copy()
    for k in OS_NAMES[1:]:remaining[k]-=count
    z,k=service_writes(events,remaining)
    return z,count+k
def end_check(b,actual,stats,obj,loop=False):
    out,events,ret=actual
    side=get(b[26],0xcc);child=bytearray(b[17]);queue=bytearray(b[26]);ob=bytearray(b[0]);calls=[]
    if loop:
        calls.append(('child_method',UPDATE))
        if not get(child,0x54):
            first=meter(side)-PARENT+68
            for i in range(100):
                at=first+4*i
                if not get(queue,at):
                    put(queue,at,get(queue,first-4));stats['submitted']+=1;break
            else:stats['full']+=1
        else:stats['settled']+=1
    calls.append(('child_method',FINISH))
    def mark_one(k):
        put(ob,k+0x578,1);p=get(ob,k+0x540)
        while p:
            entry=get(ob,p-POOL);calls.append(('child',entry));stats['branch']+=1
            mark_one(entry-POOL);p=get(ob,p-POOL+4)
    for i in range(3):
        h=get(child,0x77c+4*i);calls.append(('lookup',POOL,h))
        k=mark(h&65535)
        if h and get(ob,k+0x4d8)==h and ob[k+0x644]:
            mark_one(k);stats['live']+=1
        else:stats['stale']+=1
        put(child,0x77c+4*i,0)
    nxt,prev,host=struct.unpack_from('<III',child,0x12c)
    if not host:stats['orphan']+=1
    elif get(queue,host-PARENT+16)==obj+0x128:
        put(queue,host-PARENT+16,prev);stats['tail']+=1
    else:stats['non_tail']+=1
    if nxt:put(queue,nxt-PARENT+8,prev)
    if prev:put(queue,prev-PARENT+4,nxt)
    child[0x12c:0x138]=bytes(12)
    for offset,value in [(0,BASE_TABLE),(0x6ac,0),(0x6b0,0),(0x614,0),(0x168,MASK)]:put(child,offset,value)
    calls.extend([('destroy',obj,0),('embedded',obj+0x13c),('enter',2),('free',obj),('leave',2)])
    check(ret==0 and list(events)==calls,'destruction order '+str(first_delta(calls,events))[:252])
    should=list(b);should[17]=bytes(child);should[26]=bytes(queue);should[0]=bytes(ob)
    check(tuple(should)==out,'retirement state '+repr([(i,mismatch(u,v))for i,(u,v)in enumerate(zip(should,out))if u!=v]))
    stats['destructed']+=1
