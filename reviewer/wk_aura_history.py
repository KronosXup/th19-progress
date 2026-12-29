"""A full call to the retail Aura refresh with real children and the paired controller methods.
No animation is injected after the caller has started. The test scene contains an idle charge meter,
no bonus display, ten child nodes and two input states. Keep the phase state across each frame."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_aura_probe import *
from copy import copy
INPUT=0x62bb14
KIDS=DATA+0x20000
STRIDE=0x650
USER=DATA+0x19200
CONTROL=DATA+0x19600
SOURCE=DATA+0x19800
def kid(id_):return KIDS+(id_-3)*STRIDE
def link_child(c,reference,plan):
    configure(c,plan,METER);v=c.v
    c.parent=copy(c);c.parent.addr={REFRESH:REFRESH}
    c.regions.extend([(SIDE,60),(USER,64),(CONTROL,64),(SOURCE,0xc4),(KIDS,STRIDE*10)])
    if c.mode!='R':
        base=reference.base;end=0x5d2000
        check(base<reference.code_start<reference.code_end<end<=c.img.base,'code overlap')
        v.mem_map(base,end-base,UC_PROT_READ)
        v.mem_write(base,reference.read(base,end-base))
        v.mem_protect(reference.code_start,(reference.code_end-reference.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
        check(not (c.img.base<=INPUT<c.img.base+len(c.img.data)),'input page')
        v.mem_map(INPUT&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        v.mem_write(spawn.ANM,word(spawn.POOL))
    def at_entry(vm,p,n,_):
        sp=vm.reg_read(SP);pc=rd(c,sp)
        check(REFRESH<=pc<REFRESH+2971,'not called by the refresh')
        if p==METER:
            check(vm.reg_read(CX)==OWNER,'meter owner')
            c.pairs.append(struct.unpack('<3I',c.read(sp+4,12)))
        if p==FIND:
            check(vm.reg_read(CX)==OWNER+0xb8,'indicator owner')
            c.reads.append(struct.unpack('<2I',c.read(sp+4,8)))
        if c.mode!='R':vm.reg_write(IP,c.addr[p])
    # On R, Handle::find_child is also used inside the child pair method.
    def lookup(vm,p,n,arg):
        pc=rd(c,vm.reg_read(SP))
        if METER<=pc<METER+382:
            check(c.mode=='R','retail child unexpectedly ran inside the candidate')
        else:at_entry(vm,p,n,arg)
    v.hook_add(UC_HOOK_CODE,at_entry,begin=METER,end=METER)
    v.hook_add(UC_HOOK_CODE,lookup,begin=FIND,end=FIND)
def parent_input(seed,j):
    base,g,owner,unused,q=indicator_fixture(seed,j)
    r=keyed(seed,'actual panel/'+str(j));root=bytearray(base[0])
    put(root,obj(4)+0x540,kid(3)+0x54c)
    base[0]=bytes(root)
    c=bytearray(owner);side=bytearray(60);player=bytearray(64);ctrl=bytearray(64)
    profile=bytearray(r.randbytes(0xc4));children=bytearray(r.randbytes(STRIDE*10))
    for i in range(3,13):
        off=kid(i)-KIDS
        struct.pack_into('<h',children,off+0x45c,i)
        for k,v in ((0x604,0),(0x53c,kid(i)),(0x540,0),(0x54c,kid(i)),
                    (0x550,kid(i+1)+0x54c if i<12 else 0),
                    (0x554,kid(i-1)+0x54c if i>3 else spawn.ptr(4)+0x53c),(0x558,0),
                    (0x454,0)):
            put(children,off+k,v)
    for off,v in ((4,USER),(0x1c,CONTROL),(0x2c,SOURCE)):put(side,off,v)
    put(ctrl,0x18,0);put(player,0x18,(j//2)%2)
    for k in range(4):put(c,0xa8+4*k,(j+k)%4)
    for off,v in ((0xcc,SIDE),(0xc8,j%2),(0xbc,0),(0xc0,0),(0xc4,j%2),(0x94,0),(0x98,fbits((j*67)%2501))):
        put(c,off,v)
    return base+list(map(bytes,(c,unused,side,player,ctrl,profile,children))),g
def snapshot(c):return tuple(c.read(p,n)for p,n in c.regions)
def back(c,values):
    for (p,n),v in zip(c.regions,values):
        check(len(v)==n,'snapshot width')
        c.v.mem_write(p,v)
    check(snapshot(c)==values and not c.held,'restore')
def frame(c,j,t,wrong=False):
    reset(c);c.pairs=[];c.reads=[];c.callsites.clear();c.bad.clear()
    idx=j%2
    values=[(-1,0,500,2500,3000)[(j+t)%5],(0,60,600,6000)[(j+t)%4],(-1,450,2000)[(j+t)%3],-(t+1),0]
    if wrong:values[:3]=[2000,800,900]
    for i,value in enumerate(values):c.write(SOURCE+0x24+4*i,word(value))
    button=8 if (j+t)%3 else 0
    c.v.mem_write(INPUT+idx*4,word(button))
    before=snapshot(c)
    c.parent.call(REFRESH,ecx=OWNER,clobber=j+t,limit=1000000)
    check(not c.bad and not c.held and not c.os and rd(c,0)==MASK,'unexpected service')
    ob=bytearray(before[9]);profile=bytearray(before[14]);nodes=bytearray(before[15])
    safe=[max(0,min(2500,x))for x in values]
    for i,val in enumerate(safe):put(profile,0x24+i*4,val)
    put(ob,0xa4,safe[0])
    expected_calls=[]
    for i,v in enumerate(safe[1:]):
        ident=5+2*i;expected_calls.append((ident,v,OWNER+0xa8+4*i))
        state=3 if v<=0 else 2 if v<=safe[0]else 1
        for child in (ident,ident+1):
            base=kid(child)-KIDS
            put(nodes,base+0x614,fbits(fl(fl(v*224.)/2500.)-112.))
            if state!=get(ob,0xa8+i*4):put(nodes,base+0x454,{1:5,2:3,3:2}[state])
        put(ob,0xa8+4*i,state)
    check(c.pairs==expected_calls,'four calls '+str(c.pairs))
    extra=False
    if button:
        new=int(get(before[12],0x18)!=1)
        if new!=get(ob,0xc4):
            extra=True;put(ob,0xc4,new);put(nodes,0x454,2 if new else 3)
    check(c.reads==[(3,0),(4,0)]+([(3,0)]if extra else []),'final source lookup')
    for i,value in enumerate((float(safe[0]),single(get(ob,0x98)))):
        off=STRIDE*i;put(nodes,off+0x54,fbits(value/2500.));put(nodes,off+0x58,fbits(1.));nodes[off+0x4b9]=1
    actual=snapshot(c);expected=list(before)
    expected[9]=bytes(ob);expected[14]=bytes(profile);expected[15]=bytes(nodes)
    check(actual==tuple(expected),'caller output '+str([(i,hex(mismatch(x,y)))for i,(x,y)in enumerate(zip(expected,actual))if x!=y]))
    return hashlib.sha256(b''.join(actual)+repr((c.pairs,c.reads,c.stores)).encode()).digest()
def parent_window(c,seed,j):
    rows,globals_=parent_input(seed,j)
    spawn.start_frame(c,rows,globals_);initial=snapshot(c)
    warm=frame(c,j,0);mid=snapshot(c)
    path=frame(c,j,1);end=frame(c,j,2);final=snapshot(c)
    back(c,mid);bad=frame(c,j,1,True)
    check(bad!=path,'prediction equal')
    back(c,mid);check(frame(c,j,1)==path and frame(c,j,2)==end and snapshot(c)==final,'midpoint or replay changed')
    back(c,initial);check(frame(c,j,0)==warm and snapshot(c)==mid,'first step')
    return warm+path+end+bad
def parent(seed,n):
    plan,cs=start()
    for c in cs.values():link_child(c,cs['R'].img,plan)
    hashes={m:hashlib.sha256()for m in cs}
    for j in range(n):
        for m,c in cs.items():
            try:r=parent_window(c,seed,j)
            except Exception as ex:raise ValueError((j,m,str(ex),c.pairs,c.reads))from ex
            if m=='R':ref=r
            check(r==ref,'parent observer mismatch')
            hashes[m].update(r)
    check(all(c.parent.calls==7*n for c in cs.values()),'refresh calls')
    return {m:x.hexdigest()for m,x in hashes.items()}
def indicator_window(c,seed,j):
    data=indicator_fixture(seed,j*12+1);k=data[-1]
    invoke(c,METER,data);c.v.mem_write(STATE,word(3));saved=snapshot(c)
    def step(value):
        c.callsites.clear();c.bad.clear();reset(c)
        rows,ev,_=spawn.perform(c,dict(addr=METER,ecx=OWNER,args=(k['id'],value,STATE),clobber=j,limit=400000),None)
        packed=[]
        for p,n,x in c.stores:
            for i,(a,w)in enumerate(c.regions):
                if a<=p and p+n<=a+w:
                    packed.append((i,p-a,n,x));break
            else:raise ValueError('unaccounted indicator write')
        return b''.join(rows)+repr((list(ev),c.events,packed)).encode()
    def route(wrong=False):
        v=k['low']+1 if wrong else k['high']
        return hashlib.sha256(step(v)+step(v)).digest()
    good=route();back(c,saved);bad=route(True)
    check(good!=bad,'incorrect prediction not observed')
    back(c,saved);check(route()==good,'state restoration')
    back(c,saved);route(True);back(c,(*saved[:10],c.read(STATE,4)))
    check(route()!=good,'state omitted')
    return good
def observe_position(c):
    def enter(v,p,n,_):
        c.origin_sp=v.reg_read(SP);c.position_arg=None
    def create(v,p,n,_):
        sp=v.reg_read(SP);address=rd(c,sp+16)
        check(rd(c,sp)==c.addr[INIT]+0x1ef and c.position_arg is None,'wrong creation site')
        check(address==c.origin_sp-0x18 and address==v.reg_read(x.UC_X86_REG_EBP)-0x14,'position lifetime')
        c.position_arg=(address,c.read(address,12))
    for addr,callback in ((c.addr[INIT],enter),(c.addr[spawn.CREATE],create)):
        c.v.hook_add(UC_HOOK_CODE,callback,begin=addr,end=addr)
def initial_window(c,seed,j):
    original=initial_fixture(seed,j);base,g,extra,k=original
    calls=[]
    def step(inputs):
        got=invoke(c,INIT,inputs)
        writes=service_writes(got[3],c.os)[0] if c.mode=='R'else got[3]
        # The CPU deliberately changes the caller's stack top for every invocation.
        # Check the exact argument address relative to live EBP and the entire Vec before
        # replacing the absolute stack pointer in this cross-invocation digest.
        address,pos=c.position_arg
        check(pos==struct.pack('<3f',476. if k['side']else 164.,456.,0.),'different coordinate payload')
        check(len([e for e in got[1]if e[0]=='create'and e[3]==address])==1,'unchecked stack argument')
        events=tuple((*e[:3],(address-c.origin_sp,pos),*e[4:])if e[0]=='create'else e for e in got[1])
        got=got[0],events,got[2],got[3]
        calls.append((got[0],got[1]+got[2],writes))
        return got[0],hashlib.sha256(b''.join(got[0])+repr((got[1:3],writes)).encode()).digest()
    rows,normal=step(original)
    other=(max(k['role'],0)+1)%19
    changed=(*extra[:3],paint(extra[3],12,other),extra[4])
    predicted,wrong=step((base,g,changed,dict(k,role=other,fail=not k['fail'])))
    check(wrong!=normal,'undetected factory divergence')
    if step(original)!=(rows,normal):
        x,events,stores=calls[0];y,obs,actual=calls[2]
        raise ValueError((j,c.mode,[(i,mismatch(a,b))for i,(a,b)in enumerate(zip(x,y))if a!=b],
          first_delta(events,obs)if events!=obs else None,first_delta(stores,actual)if stores!=actual else None))
    b=base.copy();b[2]=predicted[2]
    check(step((b,g,extra,k))[1]!=normal,'generation omission')
    return normal+wrong
def history(seed,n):
    import wk_aura_native as native
    result=native.verify(seed)
    all_runs={};calls=result['invocations']
    all_runs['original_factories']=result['hashes']
    for a,measure in [(METER,indicator_window),(INIT,initial_window)]:
        plan,cs=start();hashes={m:hashlib.sha256()for m in cs}
        for c in cs.values():
            configure(c,plan,a)
            if a==INIT:observe_position(c)
        for j in range(n):
            for m,c in cs.items():
                out=measure(c,seed,j)
                if m=='R':ref=out
                check(out==ref,'window mismatch')
                hashes[m].update(out)
        calls+=sum(c.calls for c in cs.values())
        all_runs[hex(a)]={m:t.hexdigest()for m,t in hashes.items()}
    all_runs['refresh']=parent(seed,n)
    calls+=7*n*3
    check(all(len(set(t.values()))==1 for t in all_runs.values()),'cross-machine results')
    hashes={m:hashlib.sha256(''.join(t[m]for t in all_runs.values()).encode()).hexdigest()for m in 'RAB'}
    return dict(summary=dict(roots=3,cases=3*n+38,windows=3*n,invocations=calls,failures=0),history=dict(
       corrected=9*n,miss_indicator=3*n,miss_generation=3*n,paired_refresh=7*n*3,scale_calls=28*n*3,native_roles=38),
       sources=all_runs,factories=result['factories'],hashes=hashes,expected=hashes['R'],differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
