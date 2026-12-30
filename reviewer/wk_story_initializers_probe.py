"""Verify each original story constructor, including normal and out-of-range difficulty.
A construction writes a compiler-generated vptr. Compare its identity through
the registered data symbol and independently check both the relocation and the
actual target of the virtual update. Never write a vptr into a constructed object."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
import wk_story_actions_probe as actions
BUILDERS=(0x4f8660,0x4f8320,0x4f80a0,0x4f7dc0,0x4f7ad0,0x4f76e0)
LEVELS=(10,15,50,100)
EDGE=(-2147483648,-1,0,1,2,3,4,99998,99999,100000,2147483647)
P,SIZE,STORY,STATS=actions.P,actions.SIZE,actions.STORY,actions.STATS
RANK,PROFILE=actions.RANK,actions.PROFILE
TABLES,STAGES=actions.TABLES,actions.STAGES
def verify_layout(c,plan):
    check(c.addr[RANK]==c.addr[actions.PROGRESS]+0x190,'difficulty alias')
    tables={}
    for i,(a,vt,s) in enumerate(zip(BUILDERS,TABLES,STAGES)):
        t=c.addr[vt];image=c.img;d=plan['procedures'][hex(a)]['details']
        check(d['stage']==i+1 and d['update']==hex(s)and d['table']==hex(vt),'bad constructor group')
        check(t in image.reloc and t+4 in image.reloc and image.ptr(t+4)==c.addr[s]and
              image.code(image.ptr(t)) and not image.code(t),'vtable pairing')
        if c.mode=='R':check(image.ptr(t)==0x40e9b0,'destructor association')
        else:check(image.procs[image.ptr(t)][0][1]==36,'deleting destructor inspection')
        tables[hex(a)]=dict(table=hex(t),slot0=hex(image.ptr(t)),slot1=hex(image.ptr(t+4)))
    return tables
def prepare(c,plan):
    v=c.v;c.rank=c.addr[RANK]
    v.mem_protect(c.rank&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(c.addr[PROFILE],word(STATS))
    def record(v,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(n==4 and (P<=p<=P+SIZE-4 or p==c.rank),'out of range')
        if p==STORY:
            check(val==c.addr[c.expected_table],'wrong table on write')
            val=c.expected_table
        c.log.append(('write',RANK if p==c.rank else p,val&MASK))
    v.hook_add(UC_HOOK_MEM_WRITE,record)
    return verify_layout(c,plan)
def fixture(seed,i,j):
    rnd=keyed(seed,hex(BUILDERS[i])+'|construct|'+str(j))
    rank=EDGE[j%len(EDGE)]if j%13<11 else signed(rnd.getrandbits(32))
    src=bytearray(rnd.randbytes(SIZE));put(src,STATS+0x98-P,rnd.randrange(200,1200))
    return bytes(src),rank,rnd.getrandbits(32)
def expected(i,initial):
    src,rank,reply=initial;raw=bytearray(src);log=[]
    for p,value in ((STORY+4,0),(STORY+8,0),(STORY,TABLES[i])):
        put(raw,p-P,value);log.append(('write',p,value))
    rank=max(0,min(rank,99999));log.append(('write',RANK,rank))
    if rank<4:
        put(raw,STATS+0x98-P,LEVELS[rank]);log.append(('write',STATS+0x98,LEVELS[rank]))
    return (bytes(raw),rank,log),STORY
def canonical(c,i):
    buf=bytearray(c.read(P,SIZE));actual=get(buf,STORY-P)
    check(actual==c.addr[TABLES[i]] and actions.rd(c,actual+4)==c.addr[STAGES[i]],'live table drift')
    put(buf,STORY-P,TABLES[i])
    return bytes(buf),signed(actions.rd(c,c.rank))
def build(c,i,state,j):
    c.expected_table=TABLES[i];actions.restore(c,state);c.log=[]
    ptr=c.call(BUILDERS[i],ecx=STORY,clobber=j)
    buf,rank=canonical(c,i)
    return (buf,rank,c.log),ptr
def direct(seed,n):
    p,cs=start();obs={};bad={}
    tables={m:prepare(c,p)for m,c in cs.items()}
    for i,a in enumerate(BUILDERS):
        h=hex(a);stats=Counter();truth=hashlib.sha256();hs={m:hashlib.sha256()for m in cs};fail=0
        for j in range(n):
            state=fixture(seed,i,j);want,where=expected(i,state)
            stats['rank_'+str(want[1]) if want[1]<4 else 'unchanged']+=1
            if state[1]<0:stats['low']+=1
            if state[1]>99999:stats['high']+=1
            truth.update(actions.digest(want)+word(where))
            for m,c in cs.items():
                got,ptr=build(c,i,state,j)
                hs[m].update(actions.digest(got)+word(ptr))
                if got!=want or ptr!=where:
                    fail+=1;e=bad.setdefault(h,{}).setdefault(m,dict(first=j,count=0,delta=actions.error(want,got),ptr=ptr))
                    e['count']+=1
        blocks={m:c.seen(a,p['procedures'][h]['length'])for m,c in cs.items()}
        obs[h]=dict(cases=n,failures=fail,expected=truth.hexdigest(),hashes={m:t.hexdigest()for m,t in hs.items()},paths=stats,
          blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],models=p['procedures'][h]['details'].get('models',[]))
    return dict(tables=tables,observations=obs,differences=bad,summary=dict(roots=len(obs),cases=6*n,invocations=sum(c.calls for c in cs.values()),failures=sum(t['failures']for t in obs.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
