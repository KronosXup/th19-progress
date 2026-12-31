"""Direct scoped RNG, guard and scalar roots. All observations come from actual images."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from credit_probe import *
from wk_dot_player_collision_probe import direct as player,GOALS
from wk_dot_vector_measures_probe import direct as vector
LOW=0x401960;LEN=231;STREAMS=(RNG1,RNG4)
def configure(c,plan):
    cpu_setup(c,plan);c.inject=False;c.exception=None
    def injected(vm,pc,n,_):
        if c.inject:
            sp=vm.reg_read(SP)
            check(get(c.read(sp+4,4))==c.addr[LOCK],'actual lock receiver')
            vm.reg_write(AX,3);vm.reg_write(SP,sp+4);vm.reg_write(IP,get(c.read(sp,4)))
    def terminal(vm,pc,n,_):
        c.exception=get(c.read(vm.reg_read(SP)+4,4));vm.emu_stop()
    for a,fn in [(0x46230c,injected),(0x4627e2,terminal)]:
        p=c.addr[a];c.v.hook_add(UC_HOOK_CODE,fn,begin=p,end=p)
def reset_streams(c,source):
    for a,b in zip(STREAMS,source):c.v.mem_write(c.addr[a],bytes(b))
    c.v.mem_write(c.addr[LOCK],LOCK_INIT);c.held=False;c.ops.clear();c.os.clear();c.inject=False;c.exception=None
def residue(buf):
    v=bytearray(buf);n=(get(v,4)*48271)%2147483647;put(v,4,n);put(v,20,n);return v,n&65535
def snapshot(c):
    return tuple(c.read(c.addr[a],24)for a in STREAMS),c.read(c.addr[LOCK],48),tuple(c.ops)
def read_case(c,source,j,exception=0):
    reset_streams(c,source)
    prep=0
    if exception==6:
        before=c.calls
        check(c.call(0x46230c,args=(c.addr[LOCK],),pop=0)==0,'real owning thread')
        prep=c.calls-before
        c.v.mem_write(c.addr[LOCK]+44,word(0x7ffffffe))
    c.ops.clear();c.blocks.clear();c.inject=exception==5
    before=c.calls;streams=[bytearray(x)for x in source];index=j%2
    if exception:
        try:
            c.call(LOW,ecx=c.addr[STREAMS[index]],clobber=j)
            raise RuntimeError('terminal path unexpectedly returned')
        except ValueError as e:
            check(c.exception is not None and 'stack or return error'in str(e),'unexpected terminal path '+str(e))
        result=(c.exception,get(c.read(c.addr[LOCK]+44,4)),tuple(c.read(c.addr[a],24)for a in STREAMS),tuple(c.ops))
        expected=(exception,0 if exception==5 else 0x7ffffffe,tuple(bytes(v)for v in streams),(('enter',),))
    else:
        streams[index],res=residue(streams[index])
        result=(c.call(LOW,ecx=c.addr[STREAMS[index]],clobber=j)&65535,*snapshot(c))
        expected=(res,tuple(bytes(v)for v in streams),LOCK_INIT,(('enter',),('leave',)))
    check(c.calls-before==1,'separate direct calls')
    a=c.addr[LOW];hits={(p-a,min(n,a+LEN-p))for p,n in c.blocks if a<=p<a+LEN}
    check(hits,'actual execution')
    return result,expected,hits,prep
def rng_direct(seed,n,control=False):
    plan,cs=start()
    for c in cs.values():configure(c,plan)
    hits={m:set()for m in cs};digs={m:hashlib.sha256()for m in cs};prep=Counter();measured=Counter();parts=Counter();bad={}
    states={m:Counter()for m in cs}
    r=keyed(seed,'native-low-word')
    for j in range(n):
        source=[bytearray(r.randbytes(24)),bytearray(r.randbytes(24))]
        for i,b in enumerate(source):put(b,4,[1,2147483646,65536,48271,r.randrange(1,2147483647)][(j+i)%5])
        ex=5 if j==n-2 else 6 if j==n-1 else 0
        data={}
        for m,c in cs.items():
            before=c.calls;got,want,coverage,pre=read_case(c,source,j,ex)
            measured[m]+=c.calls-before-pre;prep[m]+=pre;hits[m].update(coverage);digs[m].update(repr(got).encode())
            states[m]['error'+str(ex) if ex else 'stream'+str(j%2)]+=1
            if m=='R':
                check(got==want,'reference arithmetic, lock or terminal observation')
            elif got!=data['R']:
                a=bad.setdefault(m,dict(first=j,failures=0));a['failures']+=1
            data[m]=got
    b={m:dict(body=LEN,covered=len({x for a,n0 in z for x in range(a,a+n0)}),blocks=sorted(z))for m,z in hits.items()}
    h={m:z.hexdigest()for m,z in digs.items()}
    check(set(measured.values())=={n}and all(v==states['R']for v in states.values()),'actual count')
    return dict(cases=n,measured_calls=dict(measured),preparation_calls=dict(prep),hashes=h,expected=h['R'],blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],paths=dict(states['R']),actual_events={m:dict(v)for m,v in states.items()},failures=len(bad),models=['actual low-word RNG in both streams; normal and terminal branch up to explicit CRT exception boundary; original OS lock model, real candidate lock backend']),bad
def direct(seed,n,control=False):
    r,bad=rng_direct(seed,n,control)
    peer=player(seed+'|guard direct',n,control,selection={GOALS[0]})
    scalar=vector(seed+'|scalar direct',n,{0x40e040})
    obs={hex(LOW):r}|peer['observations']|scalar['observations'];diff=({hex(LOW):bad}if bad else {})|peer['differences']|scalar['differences']
    return dict(observations=obs,differences=diff,summary=dict(roots=len(obs),cases=sum(v['cases']for v in obs.values()),invocations=sum(sum(v['measured_calls'].values())for v in obs.values()),failures=len(diff)))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
