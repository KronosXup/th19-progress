"""Typed assignment, member selection and two real scalar consumers.
Re-use the same lower release/initialization model as the earlier assignment callers.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_fields_probe import *
from collections import Counter
COPY=0x438e40
ADDR,DEPTH,EXTENTS,KIND=(0x439e10,0x439e50,0x439e60,0x439e70)
RESTRICTED=0x433750
GUARDS={0x435a90:ord('D'),0x43da90:ord('b'),0x447d70:ord('s'),0x448300:ord('o'),0x448330:ord('h'),RESTRICTED:ord('i')}
READ=(0x449100,0x449270)
MAIN=(COPY,*(k for k in GUARDS if k!=RESTRICTED),*READ)
COUNTS=DATA+0x360
def sample(seed,h,j):
    r=keyed(seed,'values-'+str(h)+'-'+str(j))
    b=bytearray(r.randbytes(MINI))
    owner=OBJ if j%7==0 and h not in READ else SRC
    tag=GUARDS.get(h,(ord('i')if h==READ[0]else ord('o')))
    if h==COPY:tag=(99,42,105,68,98,115,111,104,0,0xff)[j%10]
    elif j%4==3:tag=42
    rank=(0,1,2,3,0,0)[j//4%6]
    ext=COUNTS if rank>1 or j%5==2 else 0
    b[owner-DATA+0x24:owner-DATA+0x26]=bytes([tag,(255-j)&255])
    w32(b,owner+0x18,0 if j%3==0 else PAY);w32(b,owner+0x1c,j%5+1)
    w32(b,owner+0x20,ext);w32(b,owner+0x28,rank)
    for i in range(3):w32(b,COUNTS+4*i,2+((j+i)%5))
    for p in (owner+16,PAY):w32(b,p,r.getrandbits(32)|1)
    return snapshot(b),owner

def predicted(h,s,src,stats):
    buf=bytearray(s[0]);calls=[];ev=[]
    tag=buf[src-DATA+36];rank=rd(buf,src+40)
    ptr=rd(buf,src+24);sizes=rd(buf,src+32)or src+28
    data=ptr or (src+16 if tag!=42 and not rank else 0)
    stats['inline' if data==src+16 else 'reference' if data else 'missing']+=1
    stats['extra' if sizes==COUNTS else 'local_count']+=1
    if h in READ:
        calls=[(q,src)for q in (EXTENTS,DEPTH,KIND,ADDR)]
        ok=(tag==(105 if h==READ[0]else 111)and rank==0)
        stats['take'if ok else 'skip']+=1
        ret=(rd(buf,data)if h==READ[0]else buf[data-DATA])if ok else 0
        return s,ret,tuple(calls),()
    if src==OBJ:stats['self']+=1
    if h in GUARDS:
        calls.append((KIND,src))
        if tag!=GUARDS[h]:
            stats['skip']+=1
            return s,OBJ,tuple(calls),()
    stats['take']+=1
    if tag==99:stats['subtag']+=1
    if tag==42:stats['empty']+=1
    letter=buf[src-DATA+37]if tag==99 else 0
    calls.append((COPY,OBJ))
    dims=tuple(rd(buf,sizes+4*k)for k in range(min(3,max(rank,1))))
    def store(a,n,value):
        ev.append(('w',a,n,value))
        buf[a-DATA:a-DATA+n]=value.to_bytes(n,'little')
    ev.append(('release',OBJ,0,0));store(OBJ+24,4,0xaded1023)
    ev.append(('init',OBJ,data,tag,letter,rank,('buffer',sizes),dims,1))
    store(OBJ+24,4,data);store(OBJ+28,4,dims[0]);store(OBJ+36,2,tag|(letter<<8));store(OBJ+40,4,rank)
    return (bytes(buf),*s[1:]),OBJ,tuple(calls),tuple(ev)

def attach(c,h,plan):
    setup(c,plan)
    def enter(v,p,n,role):c.timeline.append((role,v.reg_read(CX)))
    for k in (EXTENTS,DEPTH,KIND,ADDR,COPY):
        p=c.addr[k]
        c.v.hook_add(UC_HOOK_CODE,enter,k,begin=p,end=p)
    c.width=(35 if h==RESTRICTED else plan['procedures'][hex(h)]['length']) if c.mode=='R'else c.img.procs[c.addr[h]][0][1]
def execute(c,h,s,source,j):
    restore(c,s);c.timeline=[];c.events=[];c.reads=[]
    receiver=source if h in READ else OBJ
    value=c.call(h,receiver,args=()if h in READ else(source,),clobber=j,edx=~j&MASK)
    if h==READ[1]:value&=255
    # The callee accepts two unsigned chars. Retain the entire stack words in a separate triple comparison.
    c.full=tuple(c.events)
    def event(t):
        if t[0]!='init':return t
        return t[:3]+(t[3]&255,t[4]&255)+t[5:]
    return save_slot(c),value,tuple(c.timeline),tuple(map(event,c.events))
def paths(c,h,plan):
    a=c.addr[h]
    allow=[]
    for q in (KIND,ADDR,EXTENTS,DEPTH,COPY):
        if h==q:continue
        allow.append((q,({KIND:4,ADDR:22,EXTENTS:11,DEPTH:4,COPY:118}[q]if c.mode=='R'else c.img.procs[c.addr[q]][0][1])))
    c.blocks={(p,n)for p,n in c.blocks if p not in c.exits}
    return c.seen(h,c.width,allow)
def pack(v):return v[0][0]+repr((v[0][1:],*v[1:])).encode()
def examine(seed,n,selection):
    bad={};cases=0;obs={}
    for h in selection:
        plan,cs=start();stats=Counter()
        for c in cs.values():attach(c,h,plan)
        expected=hashlib.sha256();dig={m:hashlib.sha256()for m in cs};details={m:hashlib.sha256()for m in cs}
        for j in range(n):
            data,p=sample(seed,h,j)
            spec=predicted(h,data,p,stats);expected.update(pack(spec))
            for m,c in cs.items():
                result=execute(c,h,data,p,j)
                dig[m].update(pack(result))
                checkpt=(c.full,tuple(c.reads));details[m].update(repr(checkpt).encode())
                if m=='R':original=checkpt
                if result!=spec or checkpt!=original:
                    b=bad.setdefault(hex(h),{}).setdefault(m,dict(n=0,first=j,offset=mismatch(spec[0][0],result[0][0]),
                      before=spec[1:],got=result[1:],calls=checkpt[0]==original[0],reads=checkpt[1]==original[1]))
                    b['n']+=1
        cover={m:paths(c,h,plan)for m,c in cs.items()}
        obs[hex(h)]=dict(cases=n,paths=stats,failures=sum(z['n']for z in bad.get(hex(h),{}).values()),blocks=cover,
            same_observed_blocks=cover['R']==cover['A']==cover['B'],models=[]if h in READ else['tagged receiver'],
            hashes={m:t.hexdigest()for m,t in dig.items()},expected=expected.hexdigest(),calls_and_reads={m:t.hexdigest()for m,t in details.items()})
        cases+=sum(c.calls for c in cs.values())
    return dict(summary=dict(roots=len(selection),invocations=cases,cases=n*len(selection),failures=sum(z['failures']for z in obs.values())),
       differences=bad,observations=obs)
def direct(seed,n):return examine(seed,n,MAIN)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
