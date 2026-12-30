"""Execute both lookup bodies, their real comparators and the caller-facing typed accessors."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
RECORD=0x55e390;PAYLOAD=0x55e690;CMP=0x47d37c
NAMES=(RECORD,PAYLOAD)
CHAR,DATA_PTR,ADDRESS,DEPTH,COUNTS,KIND=(0x439e00,0x439e10,0x439e30,0x439e50,0x439e60,0x439e70)
LEAVES=(CHAR,DATA_PTR,ADDRESS,DEPTH,COUNTS,KIND)
TYPED={0x449040:(ord('b'),1),0x449070:(ord('i'),1),0x4490a0:(ord('s'),1),0x4490d0:(ord('h'),0)}
INTEGER=0x449100;OCTET=0x449270
CLIENTS=(INTEGER,OCTET)
ALL=(*NAMES,*LEAVES,*TYPED)
P=DATA+0x1800;SIZE=0x600
TABLE=0x30;ITEMS=0x80;KEY=0x130;POOL=0x1a0
OBJ=0x310;OTHER=0x440;ARRAY=0x4c0

def write_string(b,at,s):b[at:at+len(s)+1]=s+b'\0'
def read_string(b,at):return b[at:b.index(0,at)]
def table_data(seed,j):
    r=keyed(seed,'name|'+str(j));buf=bytearray(r.randbytes(SIZE));k=j%12
    count=(-1,0,4,6,5,5,6,2,5,4,4,5)[k]
    put(buf,TABLE,0 if k==2 else P+ITEMS);put(buf,TABLE+4,count)
    query=(b'Alpha',b'trace-19',b'item',b'Cost',b'Quest',b'TAG',b'name',b'',b'\x81Ab',b'Delta',b'v',b'A'*52)[k]
    write_string(buf,KEY,query)
    for i in range(6):
        slot=ITEMS+16*i;name=POOL+56*i
        put(buf,slot,P+name);put(buf,slot+8,0 if i==2 and j%3==1 else P+ARRAY+8*i)
        field=b'q'+str(i).encode()+query[:18]
        if k==3 and i in(1,4)or k==4 and i==4 or k==5 and i==2 or k==7 and i==0 or k==10 and i==2:
            field=query
        if (k==6 and i in (2,4) or k==8 and i==3 or k==9 and i==0 or k==11 and i==4):
            field=query.swapcase()
        if k==9 and i==1:field=query
        if k==8 and i==2:field=b'\x82ab'
        if k==11 and i<4:field=field[:1]+query[:49]
        write_string(buf,name,field)
    return bytes(buf)
def object_data(seed,j):
    r=keyed(seed,'tag|'+str(j));b=bytearray(r.randbytes(SIZE))
    b[OBJ+0x24]=(ord('b'),ord('i'),ord('s'),ord('h'),ord('*'),ord('c'),ord('o'),0,0x80,0xff)[j%10]
    b[OBJ+0x25]=(j//10*29+137)&255
    put(b,OBJ+0x28,(0,1,2,0xffffffff)[j//10%4])
    put(b,OBJ+0x18,P+OTHER if j//40%2 else 0)
    put(b,OBJ+0x20,P+ARRAY if j//80%2 else 0)
    return bytes(b)
def expected(h,b,paths):
    if h in NAMES:
        base=get(b,TABLE);n=signed(get(b,TABLE+4));key=read_string(b,KEY);sequence=[];hit=0
        if not base:paths['empty_table']+=1
        if n<=0:paths['no_records']+=1
        if base:
            for i in range(n):
                index=base-P+16*i;name=get(b,index)
                sequence.append((CMP,P+KEY,name));p=read_string(b,name-P)
                if key.lower()!=p.lower():continue
                if key!=p:paths['folded']+=1
                if any(q>=128 for q in key):paths['high']+=1
                hit=P+index;break
        paths['hit' if hit else 'miss']+=1
        if hit and h==PAYLOAD:
            hit=get(b,hit-P+8)
            if not hit:paths['null_payload']+=1
        return hit,tuple(sequence)
    tag=b[OBJ+0x24];n=get(b,OBJ+0x28);external=get(b,OBJ+0x18)
    ptr=external or (P+OBJ+0x10 if tag!=42 and not n else 0)
    loc=P+OBJ+0x18 if n else ptr
    paths['reference'if n else 'scalar']+=1
    paths['pointer' if external else 'null' if not ptr else 'local']+=1
    if h in LEAVES:
        data={CHAR:b[OBJ+0x25]if tag==99 else 0,DATA_PTR:ptr,ADDRESS:loc,DEPTH:n,
              COUNTS:get(b,OBJ+0x20)or P+OBJ+0x1c,KIND:tag}
        if h==CHAR and tag==99 and data[h]>=128:paths['high']+=1
        return data[h],()
    if h in TYPED:
        kind,rank=TYPED[h];calls=[KIND];out=0
        if tag==kind:
            calls.append(DEPTH)
            if rank==n:calls.append(ADDRESS);out=loc
        paths['hit'if out else 'miss']+=1
    else:
        calls=[COUNTS,DEPTH,KIND,DATA_PTR]
        ok=not n and tag==(ord('i') if h==INTEGER else ord('o'))
        if ok:out=get(b,ptr-P)if h==INTEGER else b[ptr-P]
        else:out=0
        paths['hit'if ok else 'miss']+=1
    return out,tuple((k,P+OBJ)for k in calls)

def hook(c,plan,h):
    c.fired=[];c.forbidden=[]
    def write(v,kind,p,n,value,_):
        if not STACK-65536<=p<=p+n<=STACK:c.forbidden.append((p,n))
    def call(v,p,n,k):
        if k==CMP:
            sp=v.reg_read(SP);args=c.read(sp+4,8)
            c.fired.append((k,get(args),get(args,4)))
        else:c.fired.append((k,v.reg_read(CX)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
    dependencies=()
    if h in NAMES:
        dependencies=(CMP,)
        if c.mode=='R':check(get(c.read(0x5d0f68,4))==0,'original locale is not C')
    elif h in TYPED or h in CLIENTS:dependencies=LEAVES
    for k in dependencies:
        if k in c.addr:
            p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,call,k,begin=p,end=p)
    if h in CLIENTS:c.length=56
    elif c.mode=='R':c.length=plan['procedures'][hex(h)]['length']
    else:c.length=c.img.procs[c.addr[h]][0][1]
def invoke(c,h,b,j):
    c.fired=[];c.forbidden=[]
    c.write(P,b)
    ret=c.call(h,ecx=P+(TABLE if h in NAMES else OBJ),args=(P+KEY,)if h in NAMES else (),edx=j,clobber=j)
    check(not c.forbidden and c.read(P,SIZE)==b,'read-only input mutated')
    return ret&(255 if h in (CHAR,KIND,OCTET)else MASK),tuple(c.fired)
def blocks(c,plan,h):
    permit=[]
    if h in NAMES:
        if c.mode=='R':permit=[(CMP,73),(0x47d343,57)];c.addr[0x47d343]=0x47d343
        else:permit=[(CMP,c.img.procs[c.addr[CMP]][0][1])]
    if h in TYPED or h in CLIENTS:
        permit=[(k,plan['procedures'][hex(k)]['length']if c.mode=='R'else c.img.procs[c.addr[k]][0][1])for k in LEAVES]
    return c.seen(h,c.length,permit)
def examine(seed,n,roots):
    bad={};obs={};total=0
    for h in roots:
        plan,cs=start();paths=Counter()
        for c in cs.values():hook(c,plan,h)
        truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs};failed=0
        for j in range(n):
            b=table_data(seed,j)if h in NAMES else object_data(seed,j)
            wanted=expected(h,b,paths);truth.update(repr(wanted).encode())
            for m,c in cs.items():
                result=invoke(c,h,b,j);hashes[m].update(repr(result).encode())
                if result!=wanted:
                    failed+=1
                    row=bad.setdefault(hex(h),{}).setdefault(m,dict(n=0,j=j,expected=wanted,got=result))
                    row['n']+=1
        report={m:blocks(c,plan,h)for m,c in cs.items()}
        obs[hex(h)]=dict(cases=n,failures=failed,models=[],paths=paths,expected=truth.hexdigest(),
              hashes={k:v.hexdigest()for k,v in hashes.items()},blocks=report,same_observed_blocks=report['R']==report['A']==report['B'])
        total+=sum(c.calls for c in cs.values())
    return dict(observations=obs,differences=bad,summary=dict(cases=n*len(roots),roots=len(roots),invocations=total,failures=sum(o['failures']for o in obs.values())))
def direct(seed,n):return examine(seed,n,ALL)
if __name__=='__main__':
    mode=sys.argv[3] if len(sys.argv)>3 else 'main'
    print(json.dumps(examine(sys.argv[1],int(sys.argv[2]),{'main':ALL,'compare':NAMES,'address':(ADDRESS,),'caller':CLIENTS}[mode])))
