"""Six original input-entry families. Full-object comparison includes the two uncounted physical slots,
previous input, unrelated bytes and both output buffers. No replacement services."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE
PRIME=0x432260
CONTAINS=0x4323d0
READ=0x432400
RESET=0x432990
POP=0x55ea20
PUSH=0x55ead0
UPDATE=0x402260
SUBMIT=0x432ce0
CLEAR=0x465370
ORIGIN=DATA+0x120
PAIR=0x80
QUEUE=PAIR+0xf40
HISTORY=PAIR+0x1058
INPUT=PAIR+0x1180
OUTPUT=PAIR+0x11c0
SIZE=0x1300
IDS=(PRIME,CONTAINS,READ,RESET,POP,PUSH)
def position(side,i):return QUEUE+120*side+12*i
def count_pos(side):return QUEUE+0x108+4*side
def prime(data):
    for i in range(20):
        p=QUEUE+12*i;put(data,p,0);put(data,p+8,0)
    data[QUEUE+0x108:QUEUE+0x114]=data[QUEUE+0x114:QUEUE+0x118]*2+word(1)
def reset(data):
    prime(data)
    for p in (0x1058,0x48,0x38,0x4c,0x50,0x58,0x54,0x618,0x61c,0x88,0x8c,0x3c,0x40,0xea4):put(data,PAIR+p,0)
    data[HISTORY+4:HISTORY+68]=word(-1)*8+word(0)*8
    data[PAIR+0x98:PAIR+0x618]=bytes(2*704)
    put(data,PAIR+0x94,120);put(data,PAIR+0xf10,-1)
def push(data,side,packet):
    n=get(data,count_pos(side));k=signed(get(packet,4))
    check(0<=n<=8,'bounded queue length')
    at=position(side,0)
    if k>10 and any(get(data,at+12*i+4)==k for i in range(n)):return 'duplicate'
    new=min(8,n+1)
    if signed(get(data,at+4))>k:
        data[at+12:at+12+12*new]=data[at:at+12*new]
        data[at:at+12]=packet
        state='front'
    else:
        data[at+12*n:at+12*n+12]=packet
        state='tail'
    put(data,count_pos(side),new)
    return state+('_full'if n==8 else'_empty'if n==0 else '')
def pop(data,side,out):
    n=get(data,count_pos(side))
    if n==0:return 0
    check(0<n<=8,'bounded pop')
    src=position(side,0);saved=QUEUE+0xf0+12*side
    packet=data[src:src+12]
    data[saved:saved+12]=packet
    data[src:src+12*n]=data[src+12:src+12*(n+1)]
    put(data,src+(n-1)*12+4,-1)
    put(data,count_pos(side),n-1)
    data[out:out+12]=packet
    return ORIGIN+saved
def build_case(r,j,a,src):
    d=bytearray(src);ans=None;args=()
    if a in (PRIME,RESET):
        point=QUEUE if a==PRIME else PAIR
        delay=[0,1,2,7,8,9,-1,0x7fffffff][j%8]
        put(d,QUEUE+0x114,delay)
        after=bytearray(d)
        (prime if a==PRIME else reset)(after);tag='delay_'+str(delay)
    elif a in (CONTAINS,READ):
        point=HISTORY
        ids=r.sample(range(-10,665),8);cursor=r.randrange(8)
        if j%5==2:ids[6]=ids[1];cursor=6
        if j%5==3:ids[7]=-1;cursor=7
        key=(ids[cursor] if j%5 else r.randint(2000,3000))
        for i,num in enumerate(ids):put(d,point+4+4*i,num)
        args=(key,)
        if key not in ids:tag='absent';ans=0
        else:
            idx=ids.index(key);tag='first_'+str(idx)
            ans=1 if a==CONTAINS else get(d,point+36+4*idx)
        after=d
    else:
        point=QUEUE;side=j%2;n=j//2%9
        base=position(side,0);put(d,count_pos(side),n)
        for i in range(10):put(d,base+12*i+4,10+i)
        if a==POP:
            to=OUTPUT+12*side
            if j%7==0:to=QUEUE+0xf0+12*side
            after=bytearray(d);ans=pop(after,side,to);args=(side,ORIGIN+to)
            tag='pop_'+str(n)
        else:
            check(a==PUSH,'unexpected operation')
            k=j//18%9;id=[-1,0,9,10,11,12,17,99,2**31-1][k]
            if not n:put(d,base+4,r.choice([-1,100,10]))
            put(d,INPUT+4,id);after=bytearray(d)
            tag=push(after,side,d[INPUT:INPUT+12]);args=(side,ORIGIN+INPUT)
            if k==3 and n:tag+='_repeat10'
    return bytes(d),bytes(after),dict(ecx=ORIGIN+point,args=args),ans,tag
def guard(c):
    c.bad=[]
    def write(v,k,p,n,val,t):
        if STACK-65536<=p and p+n<=STACK:return
        if ORIGIN<=p and p+n<=ORIGIN+SIZE:return
        c.bad.append((hex(p),n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    check(set(plan['procedures'])=={hex(a)for a in IDS},'incomplete list')
    for c in cpus.values():guard(c)
    for a in IDS:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);bad=0;branches=Counter()
        ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
        for j in range(n):
            before,after,params,ans,kind=build_case(r,j,a,src)
            branches[kind]+=1;ref.update(after+(word(ans)if ans is not None else b''))
            for m,c in cpus.items():
                c.write(ORIGIN,before);value=c.call(a,**params,clobber=j,limit=80000)
                result=c.read(ORIGIN,SIZE)
                hashes[m].update(result+(word(value)if ans is not None else b''))
                if result!=after or (ans is not None and ans!=value)or c.bad:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,branch=kind,offset=mismatch(after,result),returned=value,wanted=ans,escaped=c.bad[:3]))
                    c.bad.clear()
        seen={}
        for m,c in cpus.items():
            def length(k):
                if m!='R':return c.img.procs[c.addr[k]][0][1]
                return 346 if k==CLEAR else plan['procedures'][hex(k)]['length']
            seen[m]=c.seen(a,length(a),[(k,length(k))for k in (PRIME,CLEAR)]if a==RESET else [])
        if a==PUSH:check({'tail_full','front_full','duplicate','tail_empty','front_empty'}<=branches.keys(),'missing queue cases')
        obs[h]=dict(cases=n,failures=bad,models=[],paths=branches,blocks=seen,expected=ref.hexdigest(),
            hashes={m:q.hexdigest()for m,q in hashes.items()},same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(observations=obs,differences=errors,summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
