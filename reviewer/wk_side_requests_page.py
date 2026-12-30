"""Call the original menu selector and each rebuilt entry with real numeric
animation templates, active pool lists and separate generation counters."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_side_requests_overlay import *
PAIR=0x4e3df0
SELECTOR=0x5d1a30
RESOURCE=0x62c484
PAGES=DATA+0x41000
def open_menu(c):
    instrument(c)
    for a in (SELECTOR,RESOURCE):c.v.mem_protect(c.addr[a]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(PAGES,0x5a28),(c.addr[SELECTOR],4),(c.addr[RESOURCE],4)])
def sample(seed,j):
    # Each call needs two slots. This is the same three-element free list used
    # for the other overlay clients. Templates 12 and 13 have distinct indexes.
    state,gl,*_=generate(seed,3*j+1,CURSOR);tpl=bytearray(state[10]);bank=bytearray(state[3])
    for n in (12,13):
        block=bytearray(tpl[:WIDTH]);put(block,0x28,n)
        tpl[n*WIDTH:(n+1)*WIDTH]=block
        put(bank,SCRIPTS-ORIGIN+4*n,CODE)
    r=keyed(seed,'selector/'+str(j));menu=r.randbytes(0x5a28)
    return (*state[:3],bytes(bank),*state[4:10],bytes(tpl),*state[11:],menu,word(PAGES),word(ORIGIN)),gl,j
def invoke_page(c,fixture):
    state,gl,j=fixture
    start_frame(c,state,gl);c.issued.clear()
    call=dict(addr=PAIR,ecx=0x11ce0000|j,edx=0xf1230000|j,limit=490000,clobber=j)
    result=perform(c,call,0)
    return result,tuple(c.issued)
def verify_page(fixture,observed):
    state=fixture[0];(after,events,ret),calls=observed
    check(calls==((ORIGIN,12,None,0,MASK,4,0),(ORIGIN,13,None,0,MASK,4,0))and ret==0,'incorrect page templates or result')
    generation=get(state[2]);menu=bytearray(state[12])
    for n,index in enumerate([4,6]):
        generation=((generation+1)&65535)or 1
        value=(generation<<16)|index
        check(get(after[0],mark(index)+0x4d8)==value and get(after[0],mark(index)+0x57c)==4,'handle or launch flag')
        put(menu,0x5a00+n*4,value)
    check(menu==after[12] and generation==get(after[2]),'menu or generation')
    check(after[9:12]==state[9:12] and after[13:]==state[13:],'unrelated selector globals')
    check(get(after[3],0x238)==(get(state[3],0x238)+2)&MASK,'bank count')
    counts=Counter(k[0]for k in events)
    check(all(counts[k]==2 for k in ('create','take','template','run','position','attach')),'real allocation chain')
def marker(value):return trace_hash(value[0])+repr(value[1]).encode()
def direct(seed,n):
    plan,cpus=start();row=plan['procedures'][hex(PAIR)]
    hashes={m:hashlib.sha256()for m in cpus};hooks={};sizes={};stats=Counter();err={};bad=0
    for m,c in cpus.items():
        open_menu(c);p=c.addr[PAIR];size=sizes[m]=row['length']if m=='R'else c.img.procs[p][0][1]
        hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+size-1)
    for j in range(n):
        fixture=sample(seed,j)
        for m,c in cpus.items():
            v=invoke_page(c,fixture)
            if m=='R':
                expected=v;verify_page(fixture,v)
                stats['wrap']+=int((get(fixture[0][2])&65535)>=65534)
                stats['selected_group_'+str(get(fixture[0][0],0x710))]+=1
                stats['uses_stream']+=int(bool(c.draws));stats['created']+=len(v[1])
            if v!=expected:
                bad+=1;diff=err.setdefault(hex(PAIR),{}).setdefault(m,dict(first=j,n=0));diff['n']+=1
            hashes[m].update(marker(v))
    blocks={m:c.seen(PAIR,sizes[m])for m,c in cpus.items()};dig={m:v.hexdigest()for m,v in hashes.items()}
    for m,c in cpus.items():c.v.hook_del(hooks[m])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=bad),
        observations={hex(PAIR):dict(cases=n,failures=bad,hashes=dig,expected=dig['R'],models=row['details']['models'],paths=stats,blocks=blocks,
        same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])},differences=err)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
