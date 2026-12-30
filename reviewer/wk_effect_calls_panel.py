"""Actual animation pool, per-script templates, numeric VM and handle assignment.
The only external models are spawn_check's thread identity and locks."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *

CURSOR,PART=0x410850,0x4167f0
SECONDARY=0x5d1a34
TEMPL=DATA+0x10000
DISPLAY=DATA+0x20000
D_SIZE=0x19800
INDICES=(0,4,5,6)
def instrument(c):
    setup(c)
    g=c.addr[SECONDARY]
    c.v.mem_protect(g&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.regions.extend([(DISPLAY,D_SIZE),(TEMPL,18*WIDTH),(g,4)])
    c.issued=[]
    def record(v,p,n,arg):
        sp=v.reg_read(SP)
        out,file,number,point,angle,layer,opts,direct=struct.unpack('<8I',c.read(sp+4,32))
        check(STACK-65536<=out<STACK,'output not on caller stack')
        if point:check(STACK-65536<=point<=STACK-12,'unexpected position')
        xyz=struct.unpack('<3I',c.read(point,12))if point else None
        c.issued.append((v.reg_read(CX),number,xyz,angle,layer,opts,direct))
    p=c.addr[CREATE]
    c.v.hook_add(UC_HOOK_CODE,record,begin=p,end=p)
def generate(seed,j,a):
    state,gl,params,ret,info=seed_state(seed,j,CREATE)
    random=keyed(seed,'overlay/'+hex(a)+'/'+str(j))
    owner=bytearray(random.randbytes(D_SIZE))
    table=bytearray(random.randbytes(18*WIDTH))
    bank=bytearray(state[3])
    s=ORIGINALS-ORIGIN+info['chosen']*WIDTH
    block=bytearray(bank[s:s+WIDTH])
    for k in (17,*INDICES):
        put(block,0x28,k)
        table[k*WIDTH:(k+1)*WIDTH]=block
        put(bank,SCRIPTS-ORIGIN+4*k,CODE)
    put(bank,0x210,TEMPL)
    put(owner,0x12c,ORIGIN)
    put(owner,0x197b8,ORIGIN)
    code=17 if a==CURSOR else INDICES[j%4]
    stale=0 if a==PART or j%3 else 0x11220005
    put(owner,0x197c0,stale)
    x,y=(480.,392.) if j%4<=1 else (random.uniform(-384.,640.),random.uniform(-256.,480.))
    x,y=fbits(x),fbits(y)
    opts=0 if a==CURSOR else 4
    changed=0x197c0 if a==CURSOR else 0x100+4*code
    handle=((((get(state[2])+1)&65535)or 1)<<16)|4
    point=(fbits(single(x)*2),fbits(single(y)*2),0)if a==CURSOR else None
    args=dict(addr=a,ecx=DISPLAY if a==PART else random.getrandbits(32),clobber=j,limit=200000)
    if a==CURSOR:args['fp']=(random.getrandbits(32),x,y)
    else:args['args']=(code,)
    state=(*state[:3],bytes(bank),*state[4:],bytes(owner),bytes(table),word(DISPLAY))
    expected=bytes(owner) if stale else paint(owner,changed,handle)
    requested=[] if stale else [(ORIGIN,code,point,0,MASK,opts,0)]
    return state,gl,args,expected,requested,handle
def invoke(c,case):
    state,gl,params,expected,requested,handle=case
    start_frame(c,state,gl);c.issued.clear()
    value=perform(c,params,None)
    if c.mode=='R':
        check(value[0][9]==expected and c.issued==requested,'wrong issue or publication')
        if requested:
            check(get(value[0][0],mark(4)+0x4d8)==handle and get(value[0][1],4)==get(state[0],mark(4)+0x638),'slot assignment')
            events=Counter(p[0]for p in value[1])
            check(all(events[k]==1 for k in ('create','take','template','run','position','attach')),'allocation chain')
        else:check(value[0]==state and not value[1],'repeated creation or stray write')
    return trace_hash(value)+repr(c.issued).encode()
def direct(seed,n):
    plan,cpu=start()
    for c in cpu.values():instrument(c)
    obs={};errors={}
    for a in (CURSOR,PART):
        h=hex(a);paths=Counter();hashes={m:hashlib.sha256()for m in cpu};bad=0
        hooks={};sizes={}
        for m,c in cpu.items():
            p=c.addr[a];size=sizes[m]=plan['procedures'][h]['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+size-1)
        for j in range(n):
            case=generate(seed,j,a)
            for m,c in cpu.items():
                result=invoke(c,case)
                if m=='R':
                    wanted=result
                    paths['script_'+str(c.issued[0][1]) if c.issued else 'occupied']+=1
                    if a==CURSOR and c.issued:paths['retail_xy' if j%4<=1 else 'varied_xy']+=1
                    paths['randomized']+=int(bool(c.draws))
                if result!=wanted:
                    bad+=1
                    d=errors.setdefault(h,{}).setdefault(m,dict(case=j,n=0,first=mismatch(wanted,result)));d['n']+=1
                hashes[m].update(result)
        blocks={m:c.seen(a,sizes[m])for m,c in cpu.items()}
        for m,c in cpu.items():c.v.hook_del(hooks[m])
        digests={m:x.hexdigest()for m,x in hashes.items()}
        obs[h]=dict(cases=n,failures=bad,paths=paths,blocks=blocks,models=['OS thread and lock'],
                    hashes=digests,expected=digests['R'],same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=2,cases=2*n,invocations=sum(c.calls for c in cpu.values()),failures=sum(d['failures']for d in obs.values())),
                observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
