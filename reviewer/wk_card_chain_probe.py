"""Traverse the real card list and dispatch to the pinned slot 10/11 implementations.
The 41 original tables select the same two callback pairs as the compiler output.
The gap at 407B30 is compared in full as an unscored helper, never registered."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter

DEFAULT=0x409920
PREVIOUS=0x4dd3f0
ADJUST=0x4dd490
COLLECT=0x4dd4d0
NORMAL=0x407b30
BOOST=0x408230
TABLE=0x5a739c
STRIDE=0x60
COUNT=41
BOOST_KIND=39
BUFFER=DATA+0x1000
WATCH=BUFFER+0x40
ROOT=WATCH+0x1c
NODES=BUFFER+0x200
ENEMY=BUFFER+0x2000
LOCAL_VTABLES=BUFFER+0x8000
SIZE=0x9400

def initialise(c,a,plan):
    c.v.hook_del(c.hook)
    c.trace=[];c.writes=[]
    check(c.img.code(c.addr[NORMAL]),'callback target')
    for k in (NORMAL,BOOST):
        q=plan['anchors'][hex(k)]
        p=c.addr[k]
        check(sha(c.read(p,q['width']))==q['required_digest'],'callback changed')
        if c.mode!='R':
            check([b for _,b in c.img.procs[p]]==[q['body']] and min(x for x in c.img.starts if x>p)-p==q['width'],'callback interval')
    if c.mode=='R':
        for i in range(COUNT):
            loc=TABLE+i*STRIDE+40
            check(loc in c.img.reloc and loc+4 in c.img.reloc,'nonrelocatable vtable slot')
            check(struct.unpack('<2I',c.read(loc,8))==(NORMAL,BOOST if i==BOOST_KIND else DEFAULT),'unexpected original virtual slot')
    def record(v,p,n,k):
        sp=v.reg_read(SP)
        args=struct.unpack('<I' if k==NORMAL else '<2I',c.read(sp+4,4 if k==NORMAL else 8))
        c.trace.append((k,v.reg_read(CX),*args))
    for k in (NORMAL,DEFAULT,BOOST):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,record,k,begin=p,end=p)
    def watch(v,ty,p,n,val,u):
        if STACK-65536<=p and p+n<=STACK:return
        c.writes.append((p,n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,watch)
    p=c.addr[a];c.n=plan['procedures'][hex(a)]['length'] if c.mode=='R'else c.img.procs[p][0][1]
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
def setup(seed,j,a):
    r=keyed(seed,'watch/'+hex(a)+'/'+str(j))
    count=(0,1,2,3,4,7,11,16,39,41)[j%10]
    kinds=list(range(COUNT))
    r.shuffle(kinds)
    if count and (j%3==0 or count==1):
        b=kinds.index(BOOST_KIND)
        kinds[0],kinds[b]=kinds[b],kinds[0]
    kinds=kinds[:count]
    flags=[r.getrandbits(16)&~8 for _ in kinds]
    selected=-1 if not count or j%5==0 else (0 if j%4==1 else r.randrange(count))
    if j%6==1 and selected>=0:flags[selected]|=8
    if j%6>1:
        for i in range(count):
            if r.randrange(3):flags[i]|=8
    records=[NODES+0x80*i for i in range(count)]
    r.shuffle(records)
    amount=(-17,-1,0,1,2,5,103,4097)[(j//4)%8]
    mask=(0,0x100000,0x200000,0x400000,0x700000,0x800000)[(j//3)%6]
    event=r.getrandbits(32)
    d=bytearray(r.randbytes(SIZE))
    put(d,ROOT-BUFFER,0);put(d,ROOT-BUFFER+4,records[0]+12 if records else 0)
    put(d,ROOT-BUFFER+8,0);put(d,ROOT-BUFFER+12,0)
    put(d,WATCH-BUFFER+0x2c,count)
    put(d,ENEMY-BUFFER+0x5170,mask)
    for i,v in enumerate(records):
        p=v-BUFFER
        put(d,p+4,kinds[i]);put(d,p+0x54,flags[i])
        prev=records[i-1]+12 if i else ROOT if j%2 else 0
        nxt=records[i+1]+12 if i+1<count else 0
        struct.pack_into('<4I',d,p+12,v,nxt,prev,ROOT)
    params=dict(ecx=WATCH,clobber=j);calls=[];stats=Counter()
    stats['nonempty'if count else'empty']+=1
    if a==PREVIOUS:
        start=records[selected] if selected>=0 else 0
        params['args']=(start,event)
        value=0
        for k in range(1,count+1):
            idx=((selected if selected>=0 else 0)-k)%count
            if flags[idx]&8:
                if idx!=selected:value=records[idx]
                else:stats['same']+=1
                break
        stats['found'if value else 'miss']+=1
        stats['selected'if start else 'initial']+=1
    elif a==DEFAULT:
        params.update(ecx=NODES,args=(ENEMY,amount))
        calls.append((DEFAULT,NODES,ENEMY,amount&MASK))
        value=amount
    elif a==ADJUST:
        params['args']=(ENEMY,amount)
        value=amount
        for ptr,kind in zip(records,kinds):
            cb=BOOST if kind==BOOST_KIND else DEFAULT
            calls.append((cb,ptr,ENEMY,value&MASK))
            if cb==BOOST and mask&0x700000:stats['bonus']+=1;value=int(3*value/2)
            if value<0:stats['clamp']+=1;value=0
    else:
        params['args']=(event,)
        value=0
        calls.extend((NORMAL,p,event)for p in records)
    stats['methods']+=len(calls)
    return bytes(d),records,kinds,params,calls,value&MASK,stats
def bound(c,request):
    raw,records,kinds=request[:3]
    d=bytearray(raw)
    for i in range(COUNT):
        if c.mode!='R':
            struct.pack_into('<2I',d,LOCAL_VTABLES-BUFFER+i*STRIDE+40,
                             c.addr[NORMAL],c.addr[BOOST if i==BOOST_KIND else DEFAULT])
    table=TABLE if c.mode=='R'else LOCAL_VTABLES
    for p,kind in zip(records,kinds):put(d,p-BUFFER,table+kind*STRIDE)
    return bytes(d)
def execute(c,a,case):
    d=bound(c,case)
    c.write(BUFFER,d);c.writes.clear();c.trace.clear()
    ret=c.call(a,**case[3],limit=50000)
    check(not c.writes and c.read(BUFFER,SIZE)==d,'unexpected list write')
    return ret,c.trace[:]
def direct(seed,n):
    obs={};differences={}
    for a in (DEFAULT,PREVIOUS,ADJUST,COLLECT):
        plan,cpu=start();h=hex(a)
        for c in cpu.values():initialise(c,a,plan)
        bad=0;stats=Counter();expect=hashlib.sha256();digests={m:hashlib.sha256()for m in cpu}
        for j in range(n):
            case=setup(seed,j,a)
            desired=(case[5],case[4])
            stats.update(case[6]);expect.update(repr(desired).encode())
            for m,c in cpu.items():
                got=execute(c,a,case)
                digests[m].update(repr(got).encode())
                if desired!=got:
                    bad+=1
                    row=differences.setdefault(h,{}).setdefault(m,dict(case=j,n=0,expected=desired,actual=got))
                    row['n']+=1
        blocks={m:c.seen(a,c.n)for m,c in cpu.items()}
        obs[h]=dict(cases=n,failures=bad,models=[],paths=stats,blocks=blocks,
                    same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
                    hashes={m:v.hexdigest()for m,v in digests.items()},expected=expect.hexdigest())
    return dict(summary=dict(roots=4,cases=4*n,invocations=12*n,failures=sum(q['failures']for q in obs.values())),observations=obs,differences=differences)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
