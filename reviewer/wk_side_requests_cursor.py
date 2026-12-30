"""Use the existing independent slot allocator, numeric command tape, two real
banks and two distinct caller ABIs. Only OS lock and thread calls are modeled."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_side_requests_overlay import *
CALLBACK,TICK=0x530f60,0x531080
TASK=DATA+0x40000
ICON_BANK=DATA+0x50000
LENGTH=0x668
def setup_task(c):
    instrument(c)
    c.regions.extend([(TASK,LENGTH),(ICON_BANK,0x240)])
def task_input(seed,j,fresh=False):
    # Existing free list [4,6,7] allows both jobs on one tick. Numeric scripts
    # and free-slot publication come from the existing independent fixture.
    k=3*j+1
    state,gl,*_=generate(seed,k,CURSOR)
    r=keyed(seed,'sequential-task/'+str(j))
    task=bytearray(r.randbytes(LENGTH));panel=bytearray(state[9]);bank=bytearray(state[3][:0x240])
    icon_phase=1 if fresh else [0,1,2,1,3,1][j%6]
    cursor_phase=1 if fresh else [0,1,2,1][j//6%4]
    current=0 if fresh or j//24%2==0 else 0x87650005
    put(panel,0x197c0,current)
    put(task,0x654,0 if j%2 else 0x87650005)
    put(task,0x658,ICON_BANK);put(task,0x65c,icon_phase);put(task,0x660,cursor_phase);put(task,0x664,r.randrange(30000))
    put(bank,0x238,r.randrange(1000))
    return (*state[:9],bytes(panel),*state[10:],bytes(task),bytes(bank)),gl,j
def run_task(c,a,fixture):
    state,gl,j=fixture
    start_frame(c,state,gl);c.issued.clear()
    params=dict(addr=a,ecx=TASK if a==TICK else 0xc10c0000|j,edx=0x80db0000|j,args=(TASK,)if a==CALLBACK else (),pop=0,clobber=j,limit=480000)
    value=perform(c,params,1)
    return value,tuple(c.issued)
def predict(state):
    task=bytearray(state[12]);panel=bytearray(state[9]);generation=get(state[2]);requests=[]
    def request(bank,kind,where):
        nonlocal generation
        free=(4,6)[len(requests)]
        generation=((generation+1)&65535)or 1
        requests.append((bank,kind,where,0,MASK,0,0))
        return (generation<<16)|free
    if get(task,0x65c)==1:
        put(task,0x654,request(ICON_BANK,0,None));put(task,0x65c,2)
    if get(task,0x660)==1:
        if not get(panel,0x197c0):put(panel,0x197c0,request(ORIGIN,17,(fbits(960.),fbits(784.),0)))
        put(task,0x660,2)
    put(task,0x664,get(task,0x664)+1)
    return bytes(task),bytes(panel),generation,tuple(requests)
def validate(candidate,state):
    (after,events,ret),record=candidate
    task,panel,generation,requests=predict(state)
    check(ret==1 and record==requests,'ABI or queue requests '+str((record,requests)))
    check(after[12]==task and after[9]==panel and get(after[2])==generation,'wrong ownership or counter')
    check(get(after[13],0x238)==get(state[13],0x238)+int(any(k[0]==ICON_BANK for k in record)),'wrong icon bank count')
    check(get(after[3],0x238)==(get(state[3],0x238)+int(any(k[0]==ORIGIN for k in record)))&MASK,'wrong panel bank count')
    events=Counter(q[0]for q in events)
    check(all(events[k]==len(requests)for k in ('create','take','template','run','position','attach')),'actor did not execute')
    if not requests:check(after[:12]==tuple((*state[:9],panel,*state[10:12]))and after[13]==state[13] and not events,'unexpected repeated issue')
def proof(value):return trace_hash(value[0])+repr(value[1]).encode()
def direct(seed,n):
    plan,cpus=start();obs={};errors={};pairs={};states={}
    for c in cpus.values():setup_task(c)
    for a in (CALLBACK,TICK):
        h=hex(a);row=plan['procedures'][h];hashes={m:hashlib.sha256()for m in cpus}
        metrics=Counter();hooks={};sizes={};failures=0;raw_state=hashlib.sha256()
        def note_sp(v,p,width,c):
            c.frame_entry=v.reg_read(SP)
        start_pc=cpus['R'].addr[a]
        entry=cpus['R'].v.hook_add(UC_HOOK_CODE,note_sp,cpus['R'],begin=start_pc,end=start_pc)
        for m,c in cpus.items():
            address=c.addr[a];size=sizes[m]=row['length']if m=='R'else c.img.procs[address][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=address,end=address+size-1)
        for j in range(n):
            fixture=task_input(seed,j);before=fixture[0]
            for m,c in cpus.items():
                actual=run_task(c,a,fixture)
                if m=='R':
                    expected=actual;validate(actual,before)
                    machine,requests=actual
                    after,trace,ret=machine
                    # The callback takes one explicit argument and the member does not.
                    # Both use a local Vec. Keep its actual address in every ABI-specific
                    # digest above and independently verify its observed frame relation.
                    expected_vec=c.frame_entry-(20 if a==CALLBACK else 24)
                    for visit in trace:
                        if visit[0]=='create' and visit[2]==17:
                            check(visit[3]==expected_vec,'position not in the original caller frame')
                            metrics['stack_position']+=1
                    raw_state.update(hashlib.sha256(b''.join(after)+repr((ret,requests)).encode()).digest())
                    count=len(actual[1]);metrics['issued_'+str(count)]+=1
                    metrics['icon']+=int(get(before[12],0x65c)==1)
                    metrics['cursor']+=int(get(before[12],0x660)==1)
                    metrics['occupied']+=int(get(before[12],0x660)==1 and bool(get(before[9],0x197c0)))
                    metrics['epoch_wrap']+=int(count and (get(before[2])&65535)==65535)
                    metrics['used_random']+=int(bool(c.draws))
                if actual!=expected:
                    failures+=1;t=errors.setdefault(h,{}).setdefault(m,dict(n=0,first=j));t['n']+=1
                hashes[m].update(proof(actual))
        blocks={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);blocks[m]=c.seen(a,sizes[m])
        cpus['R'].v.hook_del(entry)
        states[h]=raw_state.hexdigest()
        pairs[h]=dig={k:v.hexdigest()for k,v in hashes.items()}
        obs[h]=dict(cases=n,failures=failures,paths=metrics,hashes=dig,expected=dig['R'],blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],models=row['details']['models'])
    check(states[hex(CALLBACK)]==states[hex(TICK)],'callback/member states or position contents differ')
    check(pairs[hex(CALLBACK)]['R']!=pairs[hex(TICK)]['R'],'unaltered traces must expose distinct frame addresses')
    return dict(summary=dict(roots=2,cases=2*n,invocations=sum(c.calls for c in cpus.values()),failures=sum(v['failures']for v in obs.values())),
        observations=obs,differences=errors,same_reference_inputs=True,reference_state_digests=states,identical_cross_abi_raw_traces=False)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
