"""Control, order and memory checks for the selector and the expanded panel.
Only valid trees and linked option chains of length 0..512, plus negative counts."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
CLEAR,ALL,PAIR,HIDE,OPTIONS,OVERLAY,PANEL=ROOTS=(0x409f40,0x40a000,0x40a110,0x40a250,0x4e0ee0,0x4e4160,0x50fac0)
HIDE_PANEL=0x50fc90
BASE=DATA+0x4000
SELECT=BASE+0x500
TILES=0x5a00+SELECT-BASE
WIDE=0x6180
OPTIONS_BASE=BASE+0x14000
SOURCE=0x2000
NODES=0x2100
STRIDE=0x64c
OBJ=0x754
LINKS=0x4900
GUEST_POINTERS={0x5d19bc:BASE,0x5d1a30:SELECT,0x5d1a80:OPTIONS_BASE+SOURCE}
LOOKUP=0x4cb8b0
VISUAL=0x4b5
SCALE=fbits(.67)
def configure(c):
    c.wrong=[];c.lookups=[];c.callsites=[]
    for a,p in GUEST_POINTERS.items():
        q=c.addr[a]
        check(not c.img.code(q)and any(s.Characteristics&0x80000000 and c.img.base+s.VirtualAddress<=q<=c.img.base+s.VirtualAddress+max(s.Misc_VirtualSize,s.SizeOfRawData)-4 for s in c.img.pe.sections),'pointer outside data')
        c.v.mem_write(q,word(p))
    def stores(v,k,p,n,value,ctx):
        if STACK-65536<=p and p+n<=STACK:return
        if not(c.write_area<=p and p+n<=c.write_end):c.wrong.append([hex(p),n])
    def record(v,p,n,ctx):
        check(v.reg_read(CX)==BASE,'wrong animation pool')
        c.lookups.append(get(c.read(v.reg_read(SP)+4,4)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,stores)
    q=c.addr[LOOKUP];c.v.hook_add(UC_HOOK_CODE,record,begin=q,end=q)
def family(r,j):
    state=bytearray(r.randbytes(0x6280))
    handles=[(i+1)<<16|i for i in range(10)];handles[8:]=[0x153affff,0x189bffff]
    table={};children=[[]for _ in handles]
    for i,h in enumerate(handles):
        a=OBJ+STRIDE*i
        state[a+VISUAL]=r.randrange(2);state[a+0x644]=int(i not in (6,8))
        put(state,a+0x4d8,h);put(state,a+0x540,0)
        if i!=6:table[h]=i
    for i in range(1,10):
        if j%7==0:continue
        parent=0 if j%7==1 else i-1 if j%7==2 else r.randrange(i)
        children[parent].append(i)
        pos=LINKS+8*i;slot=OBJ+STRIDE*parent+0x540
        put(state,pos,BASE+OBJ+STRIDE*i);put(state,pos+4,get(state,slot));put(state,slot,BASE+pos)
    for k in (0,8,32,40):put(state,0x714+k,0)
    slot=0x714+32*(j%2)+8*(j//2%2)
    put(state,slot,BASE+LINKS+128)
    for i in (0,1):
        off=LINKS+128+8*i;put(state,off,BASE+OBJ+STRIDE*(i+8));put(state,off+4,BASE+off+8 if not i else 0)
    choices=handles+[0,0xdead0001,0x3000ffff,0x50003]
    for p,n in [(TILES,10),(WIDE+0x40,20)]:
        for i in range(n):
            v=0 if j%13==0 else handles[0]if j%13==1 else handles[i%10]if j%13==2 else r.choice(choices)
            put(state,p+4*i,v)
    return bytes(state),table,children
def expectation(state,table,children,action):
    result=bytearray(state);ids=[];stats=Counter()
    def apply(k,op):
        offset=OBJ+STRIDE*k
        if op=='scale':
            put(result,offset+0x54,SCALE);put(result,offset+0x58,SCALE)
            return
        if op=='release':put(result,offset+0x578,1)
        else:result[offset+VISUAL]=int(op=='show')
        for nxt in children[k]:apply(nxt,op)
    def change(i,op):
        p=(WIDE+0x40 if action in (PANEL,HIDE_PANEL) else TILES)+4*i
        h=get(result,p);ids.append(h)
        if not h:stats['null']+=1
        elif h not in table:stats['invalid']+=1
        else:
            stats['linked' if h&65535==65535 else 'direct']+=1
            apply(table[h],op)
        if op=='release':put(result,p,0)
    if action in (PANEL,HIDE_PANEL):
        for i in [0,4,1,5,2,6,3,7,8,9,13,10,14,11,15,12,16,17,18,19]:
            change(i,'show'if action==PANEL else'hide')
    elif action==CLEAR:
        for i in range(10):change(i,'release')
    elif action in (PAIR,HIDE,ALL):
        for i in range(7):
            change(i,'show' if action==ALL else 'hide')
            if action==ALL:change(i,'scale')
        if action==PAIR:change(0,'show');change(0,'scale')
        change(7,'show'if action==PAIR else'hide')
        if action!=HIDE:change(7,'scale')
        change(9,'hide')
    elif action==OVERLAY:change(9,'hide')
    else:raise ValueError(hex(action))
    return bytes(result),ids,stats
def listing(r,j):
    n=[0,1,2,3,7,-1,32,511,512,r.randrange(513),r.randrange(100),-19][j%12]
    forward=[0,1,0,2,0,1,0,0x80000000][j//12%8]
    state=bytearray(r.randbytes(0x3200));put(state,0x17b8,forward)
    cells=r.sample(range(512),max(0,n))
    put(state,SOURCE+0x20,OPTIONS_BASE+NODES+8*cells[0] if cells else 0)
    put(state,SOURCE+0x2c,n)
    rows=[]
    for i,k in enumerate(cells):
        p=NODES+8*k
        v=0 if i%19==0 else DATA+4*r.randrange(1024)
        put(state,p,v);rows.append(v)
        put(state,p+4,0 if i+1==n else OPTIONS_BASE+NODES+8*cells[i+1])
    expected=bytearray(state);put(expected,0x3a4,n)
    for i,v in enumerate(rows if forward else rows[::-1]):put(expected,0xfb8+i*4,v)
    return bytes(state),bytes(expected),Counter({'forward' if forward else 'reverse':1,'n_'+str(n)if n in (-19,-1,0,1,511,512)else'other':1})
def inputs(a,j):
    this=BASE+WIDE if a in (PANEL,HIDE_PANEL) else SELECT if a==OVERLAY else OPTIONS_BASE if a==OPTIONS else 0
    args=(0x1a000000+j,0x35000000-j) if a==OVERLAY else (j^0xaacd9123,) if a==ALL else ()
    return this,args
def perform(c,a,j):
    c.lookups.clear()
    this,args=inputs(a,j)
    return c.call(a,this,args=args,limit=55000,clobber=j)
def record(b,ids,result=None):
    return b+word(len(ids))+b''.join(map(word,ids))+(b''if result==None else word(result))
def load_region(c,base,b,red):
    c.write_area=base;c.write_end=base+len(b);c.write(base-16,red[:16]+b+red[16:])
def observed(c,base,size,red):
    b=c.read(base-16,size+32)
    check(not c.wrong and b[:16]+b[-16:]==red,'unexpected write '+str(c.wrong[:3]))
    return b[16:-16]
def run(seed,n):
    plan,cpus=start();tests={};errors={}
    for c in cpus.values():configure(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h);ref=hashlib.sha256();hashes={k:hashlib.sha256()for k in cpus};bad=0;stats=Counter()
        for j in range(n):
            red=r.randbytes(32)
            if a==OPTIONS:
                initial,want,counts=listing(r,j);base=OPTIONS_BASE;ids=[]
            else:
                initial,tab,children=family(r,j)
                want,ids,counts=expectation(initial,tab,children,a);base=BASE
            stats.update(counts);sample=record(want,ids,0 if a==OPTIONS else None);ref.update(sample)
            for m,c in cpus.items():
                load_region(c,base,initial,red);v=perform(c,a,j)
                got=observed(c,base,len(want),red)
                data=record(got,c.lookups,v if a==OPTIONS else None);hashes[m].update(data)
                if data!=sample:
                    bad+=1;errors.setdefault(h,dict(mode=m,index=j,offset=mismatch(sample,data),ids=c.lookups[:],want=ids,value=v))
        visits={}
        for m,c in cpus.items():
            nbytes=plan['procedures'][h]['length']if m=='R'else c.img.procs[c.addr[a]][0][1]
            visits[m]=c.seen(a,nbytes,[(LOOKUP,170),(0x4cb420,34),(0x4cb450,34),(0x4cb710,56)])
        tests[h]=dict(cases=n,failures=bad,models=[],paths=stats,expected=ref.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
            image_blocks=visits,same_observed_blocks=visits['R']==visits['A']==visits['B'])
    return dict(summary=dict(roots=len(tests),cases=len(tests)*n,invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in tests.values())),observations=tests,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
