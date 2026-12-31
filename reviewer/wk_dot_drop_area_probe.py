import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
import wk_spawn_clock_probe as world
H=0x411d70;MEMSET=0x465370;SIZE=208
want=bytearray(SIZE)
put(want,0xb4,-1);put(want,0xc4,1);put(want,0xc8,fbits(32));put(want,0xcc,fbits(32))
want=bytes(want)
expected_writes=[(0xcc,4,fbits(32)),(0xc8,4,fbits(32)),(0xb8,4,0),(0xbc,4,0),(0xc0,4,0),(0xc4,4,1),(0xb8,4,0),(0xbc,4,0),(0xb4,4,MASK)]
def attach(c):
    c.root=c.addr[H];c.target=None;c.clear=[];c.own=[];c.cover=set();c.stats=Counter()
    def clear(v,p,n,_):
        if c.target is None:return
        sp=v.reg_read(SP);c.clear.append(tuple(get(c.read(sp+4+4*i,4))for i in range(3)))
        c.stats['clear']+=1
    def write(v,access,p,n,value,_):
        ip=v.reg_read(IP)
        if c.target is not None and c.root<=ip<c.root+121 and c.target-16<=p<c.target+SIZE+16:
            c.own.append((p-c.target,n,value&((1<<(n*8))-1)))
    c.v.hook_add(UC_HOOK_CODE,clear,None,begin=c.addr[MEMSET],end=c.addr[MEMSET]);c.v.hook_add(UC_HOOK_MEM_WRITE,write)
def reset(c,j,addr,before,check_output=True):
    c.target=addr;c.clear=[];c.own=[];c.blocks.clear()
    c.write(addr-16,before)
    c.call(H,ecx=addr,clobber=j,limit=25000)
    actual=c.read(addr-16,len(before))
    c.cover.update(k for a,n in c.blocks if c.root<=a<c.root+121 for k in range(a-c.root,a-c.root+n))
    check(c.clear==[(addr,0,SIZE)],'actual full native memset call')
    check(actual[:16]==before[:16]and actual[-16:]==before[-16:],'canaries')
    ok=actual==before[:16]+want+before[-16:] and c.own==expected_writes
    if check_output:check(ok,'object or own write sequence '+c.mode)
    c.target=None;c.stats['resets']+=1;c.stats['root_writes']+=len(c.own)
    return actual,tuple(c.own),ok
def direct(seed,n):
    plan,cs=start()
    for c in cs.values():attach(c)
    hashes={m:hashlib.sha256()for m in cs};obs={};blocks={};paths=Counter()
    for j in range(n):
        data=keyed(seed,'direct-drop-'+str(j)).randbytes(SIZE+32);addr=DATA+0x21000-(j%43)*17
        ref=None
        for m,c in cs.items():
            got=reset(c,j,addr,data)
            if m=='R':ref=got
            else:check(got==ref,'actual complete object and direct write order')
            hashes[m].update(repr(got).encode())
        paths['dirty_object']+=1
    for c in cs.values():
        world.setup(c,plan);c.before_world=[]
        addr=c.addr[world.SLOW]
        c.v.hook_add(UC_HOOK_CODE,lambda v,a,n,c:c.before_world.append(c.read(DATA+world.ACT+0x6254,SIZE)),c,begin=addr,end=addr)
    for j in range(n):
        s=world.fixture(seed+'-actual-drop',world.REQUEST,j);obj=DATA+world.ACT+0x6254;ref=None
        for m,c in cs.items():
            world.restore(c,s);c.before_world.clear();c.events=[];c.writes=[];c.models=set()
            got=reset(c,j,obj,c.read(obj-16,SIZE+32))
            before=c.read(DATA+world.REQ,84)
            v,glob,digest,ev,w=world.run(c,world.REQUEST,j);after=c.read(obj,SIZE)
            expected=bytearray(want);expected[4:8]=before[16:20]
            check(c.before_world and c.before_world[0]==expected and after[:0xb4]==expected[:0xb4]and after[0xc8:]==expected[0xc8:],'packet application and timer')
            pair=(got,v,glob,digest,after,ev,w)
            if m=='R':ref=pair
            else:check(pair==ref,'real request chain '+m)
            hashes[m].update(repr(pair).encode());c.stats['request']+=1
        paths['real_request']+=1
    facts={m:d.hexdigest()for m,d in hashes.items()};cov={m:sorted(c.cover)for m,c in cs.items()}
    check(all(x==list(range(121))for x in cov.values())and len(set(facts.values()))==1,'complete original body and output')
    a=hex(H);counts={m:dict(c.stats)for m,c in cs.items()}
    return dict(summary=dict(roots=1,cases=2*n,invocations=sum(c.calls for c in cs.values()),failures=0),
                observations={a:dict(cases=2*n,failures=0,expected=facts['R'],hashes=facts,same_observed_blocks=cov['R']==cov['A']==cov['B'],coverage={m:len(x)for m,x in cov.items()},blocks=cov,actual_events=counts,paths=dict(paths),models=['actual clear function in each image, actual root writes and real opposing spawn packet application; old declared world terminal boundaries'])},differences={})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
