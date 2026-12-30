"""Actual animation creation, lookup, storage guard, allocator call and per-vertex writes.
The pre-existing operating-system/thread model and original CRT heap endpoint are the only mocks."""
import sys
sys.path[:0]=['/judge','/libpy']
from feedback_probe import *
FIXED,VAR=0x534860,0x534920
BANK=0x62c484
TEMPL=DATA+0xa000
RESERVE=0x4d7440
SCRIPTS_USED=(127,129,131)
COUNTS=(2,3,4,7,8,15,16,32,64,95,128,146)
def prepare(c,a):
    setup(c)
    c.mutex[c.addr[ALLOC_LOCK]]=2
    protect(c,c.addr[ALLOC_LOCK],48);protect(c,c.addr[BANK],4)
    c.arena=None if c.mode=='R' else c.img.symbols['_arena']
    if c.arena:protect(c,c.arena,12)
    c.regions.extend([(SCRATCH-16,SPACE+32),(c.addr[ALLOC_LOCK],48),(c.addr[BANK],4),(TEMPL,WIDTH)])
    if c.arena:c.regions.append((c.arena,12))
    def record(v,p,n,k):
        sp=v.reg_read(SP);amount=get(c.read(sp+4,4))
        if k==TAKE_HEAP:
            check(c.claim==0 and 0<amount<=SPACE,'invalid heap request')
            c.claim=amount;c.callsites.append(('allocate',amount))
            if c.mode=='R':
                ret=get(c.read(sp,4));check(c.img.code(ret),'invalid return')
                v.reg_write(AX,SCRATCH);v.reg_write(SP,sp+4);v.reg_write(IP,ret)
        elif k==RESERVE:
            c.callsites.append(('reserve',amount))
        elif k==CREATE:
            out,file,s,loc,angle,layer,opts,direct=struct.unpack('<8I',c.read(sp+4,32))
            c.callsites.append(('request',v.reg_read(CX),out,s,loc,angle,layer,opts,direct))
    def vertex(v,op,p,n,value,key):
        c.writes.append((p-SCRATCH,n,value&MASK))
    for k in (TAKE_HEAP,RESERVE,CREATE):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,record,k,begin=p,end=p)
    c.v.hook_add(UC_HOOK_MEM_WRITE,vertex,begin=SCRATCH-16,end=SCRATCH+SPACE+15)
    p=c.addr[a]
    c.n=load('plan')['procedures'][hex(a)]['length'] if c.mode=='R' else c.img.procs[p][0][1]
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
def fixture(seed,j,a,count=None):
    state,gl,kw,ret,info=seed_state(seed,j,CREATE)
    n=COUNTS[j%len(COUNTS)] if count is None else count
    r=keyed(seed,'segment/'+str(a)+'/'+str(j))
    script=105 if a==FIXED else SCRIPTS_USED[(j//2+j//len(COUNTS))%3]
    q=list(state);ob=bytearray(q[0]);bank=bytearray(q[3]);k=ORIGINALS-ORIGIN+info['chosen']*WIDTH
    template=bytearray(bank[k:k+WIDTH])
    put(bank,0x210,TEMPL);put(bank,0x20c,132);put(bank,SCRIPTS-ORIGIN+4*script,CODE)
    put(template,0x28,script);struct.pack_into('<h',template,0x45c,script)
    template[0x4c2]=r.choice([0,1,2,3,4,5]);template[0x4b7]=0
    put(ob,mark(4)+0x570,0);put(ob,mark(4)+0x574,0)
    q[0]=bytes(ob);q[3]=bytes(bank)
    q.extend([r.randbytes(SPACE+32),LOCK_INIT,word(ORIGIN),bytes(template)])
    info.update(opts=0,direct=0,script=script,count=n)
    params=dict(addr=a,args=(OUTPUT,n,r.getrandbits(32) if a==FIXED else script),ecx=ORIGIN,clobber=j,limit=300000)
    return tuple(q),gl,params,info
def run(c,case):
    state,gl,params,info=case
    c.regions[12]=(TEMPL+info['script']*WIDTH,WIDTH)
    private=(struct.pack('<3I',SCRATCH,SPACE,0),) if c.arena else ()
    start_frame(c,state+private,gl)
    c.claim=0;c.writes=[]
    after,events,ret=perform(c,params,OUTPUT)
    if c.arena:
        check(after[-1]==struct.pack('<3I',SCRATCH,SPACE,c.claim),'private allocator ticket')
        after=after[:-1]
    return (after,events,ret),tuple(c.writes)
def validate(a,case,value):
    state,gl,params,info=case
    result,writes=value
    after,events,ret=result
    # Retain the complete spawn_check invariants over its original region inventory.
    expect(state[:9],info,(after[:9],events,ret),OUTPUT)
    n=info['count'];size=n*56
    k=mark(4);token=get(after[3],OUTPUT-ORIGIN)
    check(events.count(('request',ORIGIN,OUTPUT,info['script'],0,0,39 if a==FIXED else 40,0,0))==1,'creation request')
    check(('lookup',POOL,token) in events and tuple(events[-4:])==(('reserve',size),('enter',2),('allocate',size),('leave',2)),'allocation sequence '+str(events[-6:]))
    check(get(after[0],k+0x570)==SCRATCH and get(after[0],k+0x574)==size,'buffer ownership')
    check(after[0][k+0x4b7]==(12 if n>2 else 0),'segment style')
    check(after[0][k+0x4c2]==(3 if a==FIXED and n>2 else state[12][0x4c2]),'style index')
    if n>2:check(get(after[0],k+0x460)==n,'segment count')
    expected=bytearray(state[9]);trace=[]
    if n>2:
        for j in range(n*2):
            for offset,v in ((8,0),(12,fbits(1.)),(16,MASK)):
                put(expected,16+28*j+offset,v);trace.append((28*j+offset,4,v))
    check(tuple(trace)==writes and after[9]==expected,'vertex values, order or canary')
    check(state[10:]==after[10:],'template, bank or allocation guard changed')
def digest(v):
    return trace_hash(v[0])+hashlib.sha256(repr(v[1]).encode()).digest()
def direct(seed,n):
    failures=0;obs={};diffs={}
    for a in [FIXED,VAR]:
        h=hex(a);plan,cpu=start();stats=Counter();bad=0
        for c in cpu.values():prepare(c,a)
        hashes={m:hashlib.sha256()for m in cpu}
        for j in range(n):
            case=fixture(seed,j,a)
            for m,c in cpu.items():
                try:v=run(c,case)
                except Exception as exc:raise ValueError((h,j,m,str(exc),c.callsites[-8:]))from exc
                if m=='R':
                    validate(a,case,v);ref=v
                    info=case[-1];stats['points_'+str(info['count'])]+=1
                    stats['script_'+str(info['script'])]+=1;stats['vertex_writes']+=len(v[1])
                    stats['group_'+str(info['pref'])]+=1
                    stats['wrapped']+=int((info['generation']&65535)==65535)
                if v!=ref:
                    bad+=1
                    row=diffs.setdefault(h,{}).setdefault(m,dict(n=0,case=j,first=reason(ref[0],v[0])))
                    row['n']+=1
                hashes[m].update(digest(v))
        blocks={m:c.seen(a,c.n)for m,c in cpu.items()}
        lengths={m:d.hexdigest()for m,d in hashes.items()}
        obs[h]=dict(cases=n,failures=bad,blocks=blocks,paths=stats,models=['OS thread and lock','original CRT heap, private candidate arena'],expected=lengths['R'],hashes=lengths,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
        failures+=bad
    return dict(summary=dict(roots=2,cases=n*2,invocations=n*6,failures=failures),observations=obs,differences=diffs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
