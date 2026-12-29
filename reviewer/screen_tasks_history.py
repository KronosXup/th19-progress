"""Start at the public request ABI. Execute the two actual chain members via their registered pointers.
An update return of 7 uses the registered auxiliary. Two held overlays are explicitly cancelled."""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_probe import *
def capture(c):
    return snapshot(c),c.read(MANAGER,MN),book(c),c.typed
def rewind(c,stored,cfg):
    state,manager,records,typed=stored
    prepare(c,state,cfg);c.write(MANAGER,manager)
    c.typed=typed;stage(c,records);c.task_mode=True
    check(capture(c)==stored,'not all bytes restored')
def digest(c):
    data,view,stream,cache=snapshot(c)
    cleaned,manager,records=readstate(c)
    raw=data[:OBJ-DATA]+cleaned+data[OBJ-DATA+CAP:]
    return hashlib.sha256(raw+view+stream+cache+manager+repr(records).encode()).digest()
def verify_owner(c,a,args,step):
    state=(*readstate(c),c.typed)
    predicted,value,calls,tags=predict(a,state,args)
    actual,result,trace=invoke_owner(c,a,args,step)
    check(actual==predicted and result==value and calls==[x for x in trace if x[0]!='write'],'owner operation mismatch')
    return hashlib.sha256(pack_state(actual,result,trace)).digest()
def locate(c,draw):
    cell=get(c.read(OBJ+8+draw*4,4))
    if not cell:return None
    root=MANAGER+20+draw*40
    for n in range(12):
        q=get(c.read(root+4,4))
        check(q and get(c.read(q+8,4))==root,'broken link')
        if q==cell+20:
            check(get(c.read(q,4))==cell and get(c.read(cell+36,4))==OBJ and get(c.read(cell+4,4))&2,'unbound task')
            return statement(c,get(c.read(cell+8,4)))
        root=q
    raise ValueError('registered method missing')
def cleanup(c,j):
    t=get(c.read(OBJ+8,4));fn=statement(c,get(c.read(t+16,4)));ptr=get(c.read(t+36,4))
    check(fn==EXIT and ptr==OBJ,'bad auxiliary')
    h=verify_owner(c,fn,dict(args=(ptr,),pop=0),j)
    check(not any(c.addresses)and get(c.read(OBJ,4))==c.addr[BASE_TABLE],'unfinished object')
    return h
def actual_step(c,slot,cfg,j):
    step_fn,draw_fn=locate(c,0),locate(c,1)
    check((step_fn,draw_fn)==PAIRS[slot],'other pair')
    def run(fn):
        c.task_mode=False
        pred,ret,events,_=simulate(fn,snapshot(c),cfg)
        out,r,logs,tr=invoke(c,fn,cfg,j)
        c.task_mode=True
        check((out,r,logs)==(pred,ret,events)and not c.bad,'callback state or endpoint')
        check(not c.held_tasks and not c.locks,'nested storage state')
        return r,hashlib.sha256(digest(c)+repr((r,logs,tr)).encode()).digest()
    r,b=run(step_fn)
    if r==7:return False,b+cleanup(c,j)
    check(r==1,'illegal update code')
    if draw_fn:
        value,t=run(draw_fn)
        check(value==1,'unexpected draw stop');b+=t
    return True,b
def finish(c,slot,cfg):
    frames=[];manual=slot in (6,7)
    for j in range(1,16):
        live,mark=actual_step(c,slot,cfg,j);frames.append(mark)
        if not live:
            check(not manual,'hold unexpectedly ended')
            return frames
        if manual and j==6:
            frames.append(cleanup(c,j));return frames
    raise ValueError('no finish')
def sequence(c,slot,starting,common,inputs,alternate,stats):
    env,cfg=common
    prepare(c,env,cfg);install(c,starting)
    before=capture(c)
    create=verify_owner(c,CREATE,inputs,0)
    live,one=actual_step(c,slot,cfg,0);check(live,'too short')
    mid=capture(c)
    direct=finish(c,slot,cfg);endpoint=capture(c)
    rewind(c,before,cfg)
    bad=verify_owner(c,CREATE,alternate,0);check(bad!=create,'wrong type invisible')
    wrong_live,wrong=actual_step(c,alternate['ecx'],cfg,0)
    check(wrong!=one,'different task did not diverge')
    rewind(c,before,cfg)
    check(verify_owner(c,CREATE,inputs,0)==create,'allocation order changed')
    check(actual_step(c,slot,cfg,0)==(live,one) and capture(c)==mid,'initial restore')
    check(finish(c,slot,cfg)==direct and capture(c)==endpoint,'entry correction')
    stats['restored']+=1
    fast=cfg|dict(rate=fbits(2.))
    rewind(c,mid,fast)
    forecast=finish(c,slot,fast)
    check(forecast!=direct,'rate change did not diverge')
    stale=capture(c);saved_clock=c.read(OBJ+0x30,20)
    rewind(c,mid,cfg)
    check(saved_clock!=c.read(OBJ+0x30,20),'wrong clock unaffected')
    c.write(OBJ+0x30,saved_clock)
    _,clock=actual_step(c,slot,cfg,1);check(clock!=direct[0],'lost time not detected')
    stats['omitted_clock']+=1
    other=b''
    if slot in (1,8):
        check(mid[0][2]!=stale[0][2],'drawless forecast')
        rewind(c,mid,cfg);c.v.mem_write(c.addr[RNG],stale[0][2])
        _,other=actual_step(c,slot,cfg,1);check(other!=direct[0],'rng omission invisible');stats['omitted_rng4']+=1
    rewind(c,mid,cfg)
    replay=finish(c,slot,cfg)
    check(replay==direct and capture(c)==endpoint,'midpoint correction')
    stats['midpoint']+=1
    return hashlib.sha256(create+one+b''.join(direct)+bad+wrong+b''.join(forecast)+clock+other+b''.join(replay)).digest()
def inputs_for(seed,slot,j):
    r=keyed(seed,'both/'+str(slot)+'/'+str(j))
    state,_,_=fixture_owner(r,j,CREATE)
    local,cfg=fixture(r,j,PAIRS[slot][0])
    data,g,stream,pending=map(bytearray,local)
    put(data,0x940,0);put(stream,4,r.randint(1,0x7ffffffe));put(stream,16,65536);put(pending,20,j%4+1)
    cfg.update(end=0,paused=PAUSED,scale=fbits(r.choice([.5,1.,1.5])),rate=fbits([.75,1.,1.25][j%3]),hook=True)
    def request(k):
        a,b=2,5
        if k==4:b=0xefa0b1c2
        return dict(ecx=k,edx=3 if k==4 else 5,args=(a,b,r.getrandbits(32),r.choice([-10,24,103,990]),j%2),pop=0)
    return state,(tuple(map(bytes,(data,g,stream,pending))),cfg),request(slot),request((slot+1+j%9)%10)
def history(seed,n):
    plan,cpus=start()
    for c in cpus.values():init(c,plan)
    stats=Counter();hashes={m:hashlib.sha256()for m in cpus}
    for slot in range(10):
        for j in range(n):
            args=inputs_for(seed,slot,j)
            stats['manual_cancel'if slot in (6,7)else'end_code']+=1
            stats['slot_'+str(slot)]+=1
            for m,c in cpus.items():
                try:h=sequence(c,slot,*args,stats)
                except Exception as e:raise ValueError((m,slot,j,str(e),c.trace[-3:],c.bad[:2]))from e
                if m=='R':gold=h
                check(gold==h,'changed chronology')
                hashes[m].update(h)
    check(stats['restored']==stats['midpoint']==stats['omitted_clock']==30*n and stats['omitted_rng4']==6*n,'missing history')
    out={m:h.hexdigest()for m,h in hashes.items()}
    return dict(summary=dict(roots=5,cases=10*n,windows=10*n,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
         history=stats,expected=out['R'],hashes=out,differences={},
         domain='Beginning at 4B9F00 in an available finite arena. Invoke the registered calls on the new task only. Two held kinds are explicitly cancelled. Device projection and command endpoints, native heap and OS calls modeled.')
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
