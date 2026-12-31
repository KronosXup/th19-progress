"""Repeated actual draws and genuine recursive lock acquisition; all calls counted."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_role_siblings_probe import *
def run(seed,n):
    plan,cs=start();digs={m:hashlib.sha256()for m in cs};draws=Counter();prepares=Counter();releases=Counter();state={m:Counter()for m in cs};errors={}
    for c in cs.values():configure(c,plan)
    r=keyed(seed,'recursive-low-word')
    for j in range(n):
        source=[bytearray(r.randbytes(24)),bytearray(r.randbytes(24))]
        for i,b in enumerate(source):put(b,4,[1,2147483646,65536,48271,r.randrange(1,2147483647)][(i+j)%5])
        depth=j%5;route=([0,1,0,1,1],[1,1,0],[1,0,0,1],[0])[j%4];rows={}
        for m,c in cs.items():
            reset_streams(c,source);streams=[bytearray(a)for a in source];before=c.calls
            for _ in range(depth):check(c.call(0x46230c,args=(c.addr[LOCK],),pop=0)==0,'real acquire')
            prepares[m]+=c.calls-before
            lock=c.read(c.addr[LOCK],48);check(get(lock,44)==depth,'genuine depth')
            c.ops.clear();trace=[]
            for i in route:
                before=c.calls
                streams[i],want=residue(streams[i])
                got=c.call(LOW,ecx=c.addr[STREAMS[i]],clobber=j)&65535
                draws[m]+=c.calls-before
                check(got==want and tuple(c.read(c.addr[a],24)for a in STREAMS)==tuple(bytes(b)for b in streams),'same real independent stream')
                check(c.read(c.addr[LOCK],48)==lock,'recursive lock preserved')
                trace.append((got,tuple(bytes(b)for b in streams)))
            check(c.ops==[('enter',),('leave',)]*len(route),'actual lock call ordering')
            before=c.calls
            for _ in range(depth):check(c.call(0x46231d,args=(c.addr[LOCK],),pop=0)==0,'real release')
            releases[m]+=c.calls-before
            check(c.read(c.addr[LOCK],48)==LOCK_INIT and not c.held,'unlocked')
            trace.append(LOCK_INIT)
            rows[m]=trace;digs[m].update(repr(trace).encode());state[m]['owning' if depth else 'uncontended']+=1
            if m!='R' and rows[m]!=rows['R']:errors.setdefault('0x401960',{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
    actual={m:c.calls for m,c in cs.items()};check(all(actual[m]==draws[m]+prepares[m]+releases[m]for m in actual),'complete measured calls')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(actual.values()),failures=len(errors)),differences=errors,details=dict(actual=actual,draws=dict(draws),prepares=dict(prepares),releases=dict(releases),scenarios={m:dict(v)for m,v in state.items()},digests={m:z.hexdigest()for m,z in digs.items()}))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
