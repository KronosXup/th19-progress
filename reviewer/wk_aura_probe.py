"""Independent check of the real controller paths, numeric VM, queues, clocks and child search.
Candidate role factory selection executes through a bounded service. The reference uses a factory,
refresh and logging API model. No actor simulation is credited through this boundary."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from wk_marker_probe import service_writes,first_delta,protect,rd
import resolver_probe as res
import spawn_check as spawn
from wk_aura_inputs import *
METER,INIT,FIND,CHILD,SIGNAL,REFRESH,LOG,TABLE,EVT=0x4e95c0,0x4e9740,0x4caed0,0x4cb0a0,0x40b7e0,0x4e8a20,0x4d6be0,0x5a0280,0x4cb7a0
NAME,CONTEXT=0x5987c4,0x62b06c
FACTORIES=(0x53c140,0x53d660,0x53e480,0x53e850,0x53f660,0x5407d0,0x541840,0x541ea0,0x542300,0x5426e0,0x542b40,0x542e80,0x543340,0x543670,0x543a00,0x543d50,0x5440f0,0x544420,0x544820)
def size(c,plan,h):
    return plan['procedures'][hex(h)]['length']if c.mode=='R'else c.img.procs[c.addr[h]][0][1]
def old_search(seed,n):
    plan,cs=start();h=hex(FIND);row=plan['procedures'][h]
    inputs={'anchors':{k:plan['anchors'][k]for k in ('0x4cb0a0','0x4cb8b0','0x5d19bc')}}
    paths=Counter();expected=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():
        res.setup(c,inputs);c.bad=[];c.v.hook_add(UC_HOOK_MEM_WRITE,res.audit,c)
    rng=keyed(seed,h)
    for j in range(n):
        src,out,args,ret,mask,stats=res.fixture(rng,j,'find_child')
        paths.update(stats);edge=rng.randbytes(32)
        want=edge[:16]+out+edge[16:]+word(ret);expected.update(want)
        for m,c in cs.items():
            c.write(res.P-16,edge[:16]+src+edge[16:])
            value=c.call(FIND,edx=j,clobber=j,**args)
            record=c.read(res.P-16,res.SIZE+32)+word(value&mask)
            check(not c.bad and record==want,'child state '+str((j,m,c.bad[:3],mismatch(want,record))))
            hashes[m].update(record)
    blocks={m:c.seen(FIND,size(c,plan,FIND),[(CHILD,142),(0x4cb8b0,170)])for m,c in cs.items()}
    return dict(cases=n,failures=0,expected=expected.hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},
        paths=paths,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],models=[])
def configure(c,plan,a):
    spawn.setup(c);v=c.v
    c.controller=c.addr[a]
    c.regions.extend([(OWNER,0xd0),(STATE,4)]if a==METER else [(OWNER,0xd0),(TASKS,0x80),(SIDE,60),(SELECT,0x30),(ROLE,0x40)])
    c.host=None
    if c.mode!='R'and a==INIT:
        c.host=c.img.symbols['_aura_host'];protect(c,c.host,44)
    table=c.addr[TABLE]
    check(all(rd(c,table+i*4)==c.addr[fn] and table+i*4 in c.img.reloc for i,fn in enumerate(FACTORIES)) and
          not rd(c,table+76)and table+76 not in c.img.reloc,'role selection table')
    check(c.read(c.addr[NAME],18)==bytes.fromhex('8f898afa89bb82c582ab82dc82b982f10a00'),'error text')
    def write(vm,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        value&=(1<<(8*n))-1
        if c.host and c.host<=p and p+n<=c.host+44:
            check(p>=c.host+4 and n==4,'service input changed')
            c.saved.append((p-c.host,n,value));return
        for q,w in [(spawn.RNG3,24),(spawn.RNG4,24),(spawn.SPEED,4),(spawn.LOCK,48),(spawn.CREATION,48)]:
            if c.addr[q]<=p<c.addr[q]+w:p+=q-c.addr[q];break
        c.stores.append((p,n,value))
    def visit(vm,p,n,k):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX)
        def arg(i):return rd(c,sp+4+4*i)
        def service(value):
            check(c.img.code(rd(c,sp)),'request outside image')
            vm.reg_write(AX,value);vm.reg_write(SP,sp+4);vm.reg_write(IP,rd(c,sp))
        if k in (FIND,CHILD):c.events.append((hex(k),cx,signed(arg(0)),signed(arg(1))))
        elif k==SIGNAL:c.events.append(('fixed',cx,5))
        elif k in (0x4dbe90,0x4da890):c.events.append(('action',hex(k),arg(0),arg(1)))
        elif k in FACTORIES:
            index=FACTORIES.index(k)
            check(rd(c,SELECT+12)==index and rd(c,table+index*4)==p,'wrong dispatched role')
            c.events.append(('role-constructor',index,signed(arg(0))))
            if c.mode=='R':service(0 if c.fail else ROLE)
        elif k==REFRESH:
            check(cx==OWNER,'receiver')
            c.events.append(('refresh',rd(c,cx+0x8c),rd(c,cx+0xb8)))
            if c.mode=='R':service(0)
        elif k==LOG:
            check(arg(1)==c.addr[NAME],'logger argument')
            c.events.append(('logger',arg(0)==c.addr[CONTEXT],c.read(arg(1),18).hex()))
            if c.mode=='R':service(0)
        elif k==EVT:c.events.append(('signal',arg(0),arg(1)))
        elif k=='request':c.forwarded.append((arg(0),arg(1)))
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    for k in ((FIND,CHILD,SIGNAL,0x4dbe90,0x4da890)if a==METER else (*FACTORIES,REFRESH,LOG,EVT)):
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,visit,k,begin=p,end=p)
    if c.host:
        p=c.img.symbols['_aura_construct'];v.hook_add(UC_HOOK_CODE,visit,'request',begin=p,end=p)
    v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.controller,end=c.controller+size(c,plan,a)-1)
def reset(c):
    c.events=[];c.stores=[];c.saved=[];c.forwarded=[];c.os.clear()
def invoke(c,a,data,check_endpoint=True):
    if a==METER:
        base,gs,owner,state,k=data;extras=(owner,state)
        args=(k['id'],k['value'],STATE)
    else:
        base,gs,extras,k=data;args=();c.fail=k['fail']
    spawn.start_frame(c,base+list(extras),gs);reset(c)
    if c.host:
        c.v.mem_write(c.host,word(0 if c.fail else ROLE)+bytes(40));c.regions.append((c.host,44))
    try:out,events,_=spawn.perform(c,dict(addr=a,ecx=OWNER,args=args,clobber=k['j'],limit=600000),None)
    finally:
        if c.host:c.regions.pop()
    if c.host:
        receipt=struct.unpack('<11I',out[-1]);out=out[:-1]
        given=0 if c.fail else ROLE
        if check_endpoint:
            need=(given,max(k['role'],0),k['side'],1,OWNER,given,rd(c,OWNER+0xb8),1,c.addr[CONTEXT]if c.fail else 0,c.addr[NAME]if c.fail else 0,int(c.fail))
            check(receipt==need and c.forwarded==[need[1:3]],'compiled service did not receive the selected call')
            check(sorted(x[0]for x in c.saved)==([4,8,12,16,20,24,28]+([32,36,40]if c.fail else [])),'service store extent')
    return (out,events,tuple(c.events),tuple(c.stores))
def check_initial(data,z,paths):
    base,gs,extras,k=data
    mem,_,events,_=z
    initial_expected(data,z)
    state,tasks,side,stats,actor=map(bytearray,extras)
    for off in (4,68):put(tasks,off,get(tasks,off)|2)
    put(stats,12,max(0,k['role']))
    for j in range(4):
        p=20+j*20
        if not get(state,p+16)&1:put(state,p+12,0)
        put(state,p,-1);put(state,p+4,0);put(state,p+8,0);put(state,p+16,get(state,p+16)|1)
    put(state,0x8c,0 if k['fail']else ROLE);state[0xa8:0xb8]=bytes(16)
    issued=(((get(base[2])+1)&65535)or 1)<<16|4;put(state,0xb8,issued)
    check(tuple(mem[9:])==(state,tasks,side,stats,actor)and get(mem[2])==issued>>16,'controller, task or handle')
    paths['failed'if k['fail']else 'created']+=1
    paths['role_'+str(max(k['role'],0))]+=1;paths['flag_'+str(k['j']%16)]+=1
    paths['signal4']+=1;paths['negative']+=int(k['role']<0)
def direct(seed,n):
    plan,cs=start();obs={};bad={}
    for a,limit in ((METER,n),(INIT,n//2)):
        h=hex(a);row=plan['procedures'][h];paths=Counter();fails=0;proj=hashlib.sha256()
        outcome,writes=({m:hashlib.sha256()for m in cs}for _ in range(2))
        if a!=METER:plan,cs=start()
        for c in cs.values():configure(c,plan,a)
        for j in range(limit):
            data=indicator_fixture(seed,j)if a==METER else initial_fixture(seed,j)
            for m,c in cs.items():
                try:z=invoke(c,a,data)
                except Exception as ex:raise ValueError((h,j,m,str(ex),c.events[:5]))from ex
                outcome[m].update(b''.join(z[0])+repr(z[1:3]).encode())
                writes[m].update(repr(z[3]).encode())
                if m=='R':
                    ref=z;desired,num=service_writes(z[3],c.os);proj.update(repr(desired).encode());paths['os_pairs']+=num
                    if a==INIT:check_initial(data,z,paths)
                    else:
                        indicator_expected(data,z)
                        q=data[-1];status=get(z[0][10]);paths['state_'+str(status)]+=1
                        paths['changed'if status!=q['old']else'held']+=1
                        paths['nested'if q['nested']else'flat']+=1
                        paths['equal_high']+=int(q['value']==q['high'])
                        paths['equal_low']+=int(q['value']==q['low'])
                elif z[:3]!=ref[:3]or z[3]!=desired:
                    problem=dict(case=j,call=first_delta(ref[2],z[2])if z[2]!=ref[2]else None,
                        state=spawn.reason((ref[0],ref[1],None),(z[0],z[1],None)) if z[:2]!=ref[:2]else None,
                        writes=first_delta(desired,z[3])if z[3]!=desired else None)
                    bad.setdefault(h,{}).setdefault(m,dict(n=0,first=problem))['n']+=1;fails+=1
        seen={m:c.seen(a,size(c,plan,a))for m,c in cs.items()}
        obs[h]=dict(cases=limit,failures=fails,hashes={m:z.hexdigest()for m,z in outcome.items()},expected=outcome['R'].hexdigest(),
            paths=paths,blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'],writes={m:z.hexdigest()for m,z in writes.items()},
            with_private_lock=proj.hexdigest(),models=row['details']['models'])
    obs[hex(FIND)]=old_search(seed,max(n,64))
    cases=sum(q['cases']for q in obs.values())
    return dict(observations=obs,differences=bad,summary=dict(roots=3,cases=cases,invocations=cases*3,failures=sum(q['failures']for q in obs.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
