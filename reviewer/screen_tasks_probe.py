"""Predict each task node and the linked-list operation before executing the original and the two compiled units."""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_vm import *
def pack_state(current,result,events):
    pool,manager,reg=current
    return pool+manager+repr((reg,result,events)).encode()
def seed_lists(r,j):
    block=bytearray(r.randbytes(MN))
    for draw in [0,1]:
        sentinel=40*draw
        before=sentinel+20
        put(block,before,MANAGER+sentinel);put(block,before+4,0);put(block,before+8,0);put(block,before+12,0)
        levels=sorted(r.choices([-10,0,9,23,24,25,103,120],k=(j+draw)%5))
        for idx,k in enumerate(levels):
            cell=0x100+0x200*draw+0x40*idx
            put(block,cell,k);put(block,cell+20,MANAGER+cell);put(block,cell+24,0);put(block,cell+28,MANAGER+before)
            put(block,cell+32,0);put(block,before+4,MANAGER+cell+20);before=cell+20
    put(block,0x50,0);put(block,0x54,0)
    return block
def expected_node(pool,manager,address,method,priority,draw,stats,owned=True):
    def read(p):return get(pool,p-POOL)if POOL<=p<POOL+CAP else get(manager,p-MANAGER)
    def store(p,v):
        if POOL<=p<POOL+CAP:put(pool,p-POOL,v)
        else:put(manager,p-MANAGER,v)
    s=MANAGER+40*draw+20;previous=s
    while read(previous+4)and signed(read(read(read(previous+4))))<priority:previous=read(previous+4)
    follow=read(previous+4)
    if follow and signed(read(read(follow)))==priority:stats.append('before_equal')
    stats.append('head'if previous==s else 'middle'if follow else 'tail')
    node=address+20
    for j,n in enumerate((priority,2+int(owned),method,0,0,address,follow,previous,0,POOL)):store(address+4*j,n)
    if follow:store(follow+8,node)
    store(previous+4,node)
    store(POOL+(12 if draw else 8),address)
def unlink(pool,manager,address,ids,notes):
    def read(p):return get(pool,p-POOL)if POOL<=p<POOL+CAP else get(manager,p-MANAGER)
    def store(p,v):
        if POOL<=p<POOL+CAP:put(pool,p-POOL,v)
        else:put(manager,p-MANAGER,v)
    item=address+20
    if read(MANAGER+0x50)==item:
        store(MANAGER+0x50,read(item+4));notes.append('cursor')
    next=read(item+4);prev=read(item+8)
    check(prev and not read(item+12),'invalid initial neighbors')
    if next:store(next+8,prev)
    store(prev+4,next)
    for p in [item+4,item+8,item+12,address+8]:store(p,0)
    if read(address+4)&1:
        store(address+12,0);store(address+16,0)
        ids[ids.index(address)]=0;notes.append('retired')
    else:notes.append('kept')
def fixture_owner(r,j,a):
    initial=bytearray(r.randbytes(CAP));mgr=seed_lists(r,j)
    kind=j%10;limit=r.randint(1,10);first=r.randint(0,10);second=r.getrandbits(32)
    noise=r.getrandbits(32);priority=r.choice([-32,-1,0,10,24,25,103,120,200]);side=(j//10)%2
    age=r.getrandbits(32);put(initial,0x40,age)
    ids=[];sizes=[];slots=[];used=0;tags=[];typed=False
    args=dict(ecx=POOL)
    if a!=CREATE:
        ids.append(POOL);sizes.append(72);used=80
    if a not in (CREATE,INIT_OBJ):
        typed=True
        put(initial,0,SCREEN_TABLE);put(initial,4,2);put(initial,8,0);put(initial,12,0)
        put(initial,0x44,side)
    if a in (REMOVE,DELETE):
        for draw in [0,1]:
            if not ((j//2)&(1<<draw)):continue
            address=POOL+used;used+=48
            ids.append(address);sizes.append(40);slots.append(address)
            owned=r.randrange(2)
            expected_node(initial,mgr,address,0x4ba790 if draw else 0x4ba7f0,priority if draw else 24,draw,tags,owned)
            if not draw:put(initial,address-POOL+16,EXIT)
            if j%3:put(mgr,0x50,address+20)
        if a==DELETE:args.update(args=(r.getrandbits(31)*2+(j&1),))
    if a==REGISTER:args.update(args=(kind,limit,first,second,noise,priority))
    if a==CREATE:args=dict(ecx=kind,edx=limit,args=(first,second,noise,priority,side),pop=0)
    return (bytes(initial),bytes(mgr),(tuple(ids),tuple(sizes),tuple(slots),used,0),typed),args,tags
def predict(a,state,args):
    pool=bytearray(state[0]);manager=bytearray(state[1])
    ids,sizes,tasks,used,new=state[2];ids=list(ids);sizes=list(sizes);tasks=list(tasks)
    ret=None;notes=[];calls=[]
    def allocate(n):
        nonlocal used,new
        p=POOL+used;used+=aligned(n);new+=1;ids.append(p);sizes.append(n)
        calls.extend([(ALLOCATE,n,4),(ENTER,ALLOC),(NATIVE_NEW,n,p),(LEAVE,ALLOC)])
        if n==40:tasks.append(p)
        return p
    if a in (INIT_OBJ,CREATE):
        if a==CREATE:check(allocate(72)==POOL,'not first allocation')
        calls.append((INIT_OBJ,))
        pool[:72]=word(SCREEN_TABLE)+word(2)+bytes(64)
        ret=POOL
    if a in (REGISTER,CREATE):
        if a==CREATE:
            kind=args['ecx'];limit=args['edx'];first,second,spare,priority,side=args['args']
            put(pool,0x44,side)
        else:kind,limit,first,second,spare,priority=args['args']
        calls.append((REGISTER,kind,limit,first,second,priority&MASK))
        notes.append('kind_'+str(kind));notes.append('side_'+str(get(pool,0x44)))
        if kind==3:put(pool,0x18,255)
        for draw,method in enumerate(PAIRS[kind]):
            if not method:continue
            calls.append((TASK_NEW,method))
            addr=allocate(40);prio=priority if draw else 24
            calls.extend([(ADD_DRAW if draw else ADD_STEP,addr,prio),(ENTER,CHAIN),(LEAVE,CHAIN)])
            expected_node(pool,manager,addr,method,prio,draw,notes)
        put(pool,get(pool,8)-POOL+16,EXIT)
        flags=get(pool,0x40)
        if not flags&1:put(pool,0x3c,0);notes.append('start')
        put(pool,0x40,flags|1);put(pool,0x30,MASK);put(pool,0x34,0);put(pool,0x38,0)
        for off,value in ((0x10,kind),(0x1c,limit),(0x20,first),(0x24,second),(0x28,0)):put(pool,off,value)
    if a in (DELETE,REMOVE,EXIT):
        if a==EXIT:calls.append((EXIT,POOL));ret=0
        if a in (DELETE,EXIT):
            flag=args['args'][0]if a==DELETE else 0
            calls.append((DELETE,flag))
        calls.append((REMOVE,))
        for off in (8,12):
            node=get(pool,off)
            if not node:continue
            calls.extend([(ENTER,CHAIN),(TASK_KILL,node),(UNLINK,node+20)])
            if get(pool,node-POOL+4)&1:calls.extend([(ENTER,ALLOC),(NATIVE_FREE,node,40),(LEAVE,ALLOC)])
            calls.append((LEAVE,CHAIN))
            unlink(pool,manager,node,ids,notes)
        put(pool,0,BASE_TABLE)
        if a==DELETE:
            ret=POOL
            if flag&1:
                notes.append('sized');ids[0]=0;calls.append((NATIVE_SIZED,POOL,72))
        if a==EXIT:
            ids[0]=0;calls.extend([(ENTER,ALLOC),(NATIVE_FREE,POOL,72),(LEAVE,ALLOC)])
    return (bytes(pool),bytes(manager),(tuple(ids),tuple(sizes),tuple(tasks),used,new)),ret,calls,notes
def root_test(seed,count):
    plan,cpus=start();errors={};obs={};total=0
    for c in cpus.values():init(c,plan)
    for a in FRESH:
        h=hex(a);r=keyed(seed,h);row=plan['procedures'][h];stats=Counter()
        expected=hashlib.sha256();sums={m:hashlib.sha256()for m in cpus};fails=0
        for j in range(count):
            state,args,paths=fixture_owner(r,j,a)
            want,ret,events,tags=predict(a,state,args);stats.update(paths+tags);total+=1
            for m,c in cpus.items():
                try:
                    install(c,state)
                    after,result,records=invoke_owner(c,a,args,j)
                except Exception as e:raise ValueError((m,h,j,str(e),c.trace[-5:],c.bad[:2]))from e
                calls=[v for v in records if v[0]!='write']
                if m=='R':
                    correct=records;value=pack_state(want,ret,correct);expected.update(value)
                data=pack_state(after,result,records);sums[m].update(data)
                if data!=value or calls!=events:
                    fails+=1;pos=mismatch(data,value)
                    earlier=events if calls!=events else correct;current=calls if calls!=events else records
                    k=mismatch(earlier,current);i=max(0,(k if k is not None else min(len(current),len(earlier)))-1)
                    errors.setdefault(h,{}).setdefault(m,dict(case=j,offset=pos,want=earlier[i:i+4],got=current[i:i+4],
                                  result=[ret,result],before=None if pos is None else [z[pos:pos+12].hex()for z in [value,data]]))
        blocks={m:coverage_owner(c,plan,a)for m,c in cpus.items()}
        obs[h]=dict(cases=count,models=row['details'].get('models',[]),failures=fails,paths=stats,expected=expected.hexdigest(),
                 hashes={m:v.hexdigest()for m,v in sums.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),invocations=sum(c.calls for c in cpus.values()),cases=total,failures=sum(z['failures']for z in obs.values())),differences=errors,observations=obs)
if __name__=='__main__':print(json.dumps(root_test(sys.argv[1],int(sys.argv[2]))))
