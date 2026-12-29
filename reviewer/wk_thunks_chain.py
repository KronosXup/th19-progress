"""Actual task construction, update/draw insertion, indirect callback and own-image rewind.

The test provides the public caller inputs (handler, owner, queue, priority).
Only member returns, reference allocator and OS calls are modeled. It never
substitutes a callback pointer for the result of the real task creator.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_probe import *
import wk_thunks_probe as direct


def expected(state,handler,owner,priority,draw):
    pool,manager,ledger,typed=state
    ids,sizes,tasks,used,new=ledger
    cell=POOL+used
    record=(ids+(cell,),sizes+(40,),tasks+(cell,),used+aligned(40),new+1)
    created=bytearray(pool)
    for index,value in enumerate((0,1,handler,0,0,cell,0,0,0,0)):
        put(created,used+index*4,value)
    linked=created.copy();links=bytearray(manager);notes=[]
    expected_node(linked,links,cell,handler,priority,draw,notes)
    # These are caller inputs rather than the ScreenEffect wrapper fields.
    slot=12 if draw else 8
    put(linked,slot,get(pool,slot))
    put(linked,used+4,1)
    put(linked,used+36,owner)
    return (bytes(created),manager,record),(bytes(linked),bytes(links),record),notes


def bind_task(c,state,handler,owner,priority,draw,j,created,linked):
    install(c,state);c.trace.clear();c.os.clear();c.private.clear()
    cell=c.call(TASK_NEW,args=(c.addr[handler],),clobber=j)
    validate(c)
    check(cell==POOL+state[2][3] and readstate(c)==created,'task creation or entry mismatch')
    check(get(c.read(cell+8,4))==c.addr[handler] and get(c.read(cell+36,4))==0,'unexpected ownership')
    # This is the caller's separate receiver assignment. Do not inject any handler.
    c.write(cell+36,word(owner))
    insert=ADD_DRAW if draw else ADD_STEP
    status=c.call(insert,args=(cell,priority),clobber=j)
    validate(c)
    calls=[event for event in c.trace if event[0]!='write']
    check(calls==[(TASK_NEW,handler),(ALLOCATE,40,4),(ENTER,ALLOC),(NATIVE_NEW,40,cell),(LEAVE,ALLOC),
            (insert,cell,priority),(ENTER,CHAIN),(LEAVE,CHAIN)],'wrong service order '+repr(calls))
    check(status==0 and readstate(c)==linked,'insertion or order changed')
    return cell


def invoke_selected(c,draw,cell,reply,j):
    before=readstate(c)
    address=MANAGER+draw*40+20
    for _ in range(8):
        nxt=get(c.read(address+4,4))
        check(nxt and get(c.read(nxt+8,4))==address,'broken chain')
        task=get(c.read(nxt,4))
        if task==cell:
            check(nxt==task+20,'task link mismatch')
            method=statement(c,get(c.read(task+8,4)))
            owner=get(c.read(task+36,4))
            result,target,receiver,depth=direct.invoke(c,method,owner,reply,j)
            check((depth==-12)==(c.mode=='R' and method in (0x4e7860,0x4ec1b0,0x546060)),'unexpected transfer')
            validate(c)
            check(readstate(c)==before,'callback modified queue or storage')
            return (method,result,target,receiver)
        address=nxt
    raise ValueError('missing callback registration')


def simulate(c,state,a,b,owner,other,priority,draw,reply,j,first,second,callbacks,hist):
    initial,linked,_=first
    cell=bind_task(c,state,a,owner,priority,draw,j,initial,linked)
    mid=readstate(c)+(c.typed,)
    ans=invoke_selected(c,draw,cell,reply,j)
    check(ans==(a,reply,callbacks[a],owner),'initial callback')
    cell2=bind_task(c,state,b,other,priority,draw,j,second[0],second[1])
    check(cell2==cell,'different allocation order')
    forecast=invoke_selected(c,draw,cell,reply,j)
    check(forecast==(b,reply,callbacks[b],other) and ans!=forecast,'alternate input not observable')
    stale={i:c.read(cell+i,4) for i in (8,36)}
    for off,key in ((8,'omitted_handler'),(36,'omitted_owner')):
        install(c,mid)
        check(c.read(cell+off,4)!=stale[off],'stale field did not differ')
        c.write(cell+off,stale[off])
        bad=invoke_selected(c,draw,cell,reply,j)
        check(bad!=ans and bad==((b,reply,callbacks[b],owner) if off==8 else (a,reply,callbacks[a],other)),'omitted field undetected')
        hist[key]+=1
    install(c,mid)
    check(invoke_selected(c,draw,cell,reply,j)==ans and readstate(c)==linked,'diverged after own snapshot')
    hist['restored']+=1
    c.blocks.clear()
    return pack_state(readstate(c),ans,forecast)


def test(seed,count):
    plan,images=start()
    callbacks=direct.roots(plan);addresses=sorted(callbacks)
    check(len(addresses)==19,'missing target')
    for c in images.values():
        init(c,plan)
        for a in addresses:
            check(c.addr[a] not in c.reverse,'address alias')
            c.reverse[c.addr[a]]=a
        direct.install_members(c,callbacks)
    expected_hash=hashlib.sha256()
    hashes={k:hashlib.sha256() for k in images}
    hist=Counter();total=0
    for i,a in enumerate(addresses):
        r=keyed(seed,'task node '+hex(a))
        for j in range(count):
            state,_,_=fixture_owner(r,j,REGISTER)
            draw=j%2
            priority=(24,-11,0,9,120,150,23,-10)[j%8]
            reply=(0,1,7,MASK,0x80000000,0x7fffffff)[j] if j<6 else r.getrandbits(32)
            b=addresses[(i+1+j%18)%len(addresses)]
            owner=DATA+0x10000+4*r.randrange(1024)
            other=DATA+0x20000+4*r.randrange(1024)
            first=expected(state,a,owner,priority,draw)
            second=expected(state,b,other,priority,draw)
            want=pack_state(first[1],(a,reply,callbacks[a],owner),(b,reply,callbacks[b],other))
            expected_hash.update(want)
            total+=1;hist.update(first[2]);hist['draw' if draw else 'update']+=1
            for m,c in images.items():
                try:
                    actual=simulate(c,state,a,b,owner,other,priority,draw,reply,j,first,second,callbacks,hist)
                except Exception as e:
                    raise ValueError((m,hex(a),j,str(e),c.trace[-6:],c.bad[:3]))from e
                check(actual==want,'different callback trace')
                hashes[m].update(actual)
    check(sum(c.calls for c in images.values())==total*3*9,'incomplete invocation')
    return dict(summary=dict(cases=total,windows=total,roots=len(callbacks),invocations=total*3*9,failures=0),
        expected=expected_hash.hexdigest(),hashes={k:d.hexdigest() for k,d in hashes.items()},
        history=hist,differences={},additional_credit=0,
        domain='Synthetic public registration inputs. Actual allocation helper, two list insertions and callback bodies. No member internals or device activity.')


if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
