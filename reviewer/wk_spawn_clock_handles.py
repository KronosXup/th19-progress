"""Check all bytes of a mutable manager, list links, handle invalidation and returned values."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
P=DATA+0x4000
SIZE=0x8800
VALUE=0x7100
HANDLE=0x7150
VEC=0x7160
OUTPUT=0x71c0
GROUP=0x7300
FILE=0x7480
LINK=0x5800
PTRS=P+0x64c0780
DRAW=P+0x64c0f64
CURSOR=P+0x80c0f68
ATTR=P+0x8200f74
EPOCH=P+0x8200f7c
def slot(i):return 0x754+0x64c*i
def setup(c,plan):
    proof={}
    for h,r in plan['anchors'].items():
        q=c.addr[int(h,16)]
        if r['code']:
            check(sha(c.read(q,r['width']))==r['required_digest'],'changed dependency '+h)
            if c.mode!='R':
                check([k[1]for k in c.img.procs[q]]==[r['body']] and min(v-q for v in c.img.starts if v>q)==r['width'],'dependency boundary '+h)
            proof[h]=r['required_digest']
        else:
            check(q==c.addr[0x5d19bc] and not c.img.code(q) and c.read(q,4)==bytes(4),'initial pool pointer')
            c.v.mem_write(q,word(P))
    for page in sorted({k&~4095 for k in (PTRS,DRAW,CURSOR,ATTR,EPOCH)}):
        c.v.mem_map(page,4096,UC_PROT_READ|UC_PROT_WRITE)
    return proof
def graph(i,buf,r):
    ids=[(3+k)*65536+k for k in range(9)];ids[6]=0x77ffff;ids[7]=0x28ffff
    valid={ids[k]:k for k in range(8)}
    children=[[] for k in range(9)];nodes=[]
    for k in range(9):
        base=slot(k);put(buf,base+0x4d8,ids[k])
        buf[base+0x644]=int(k!=8)
        put(buf,base+0x53c,P+slot(k))
        put(buf,base+0x540,0)
        put(buf,base+0x578,0)
        buf[base+0x4b5]=i&1;buf[base+0x4b8]=0
        value=r.choice([-2,-1,0,2,3,4]) if k else (-2 if i%5==0 else 12)
        struct.pack_into('<h',buf,base+0x45c,value)
        nodes.append(value)
    for g in range(2):
        put(buf,0x714+32*g,0)
        put(buf,0x71c+32*g,0)
    starts=[]
    for g in range(4):
        j=g+4
        n=LINK+16*g
        starts.append(n)
        put(buf,n,P+slot(j));put(buf,n+4,0)
        put(buf,0x714+(g//2)*32+(g%2)*8,P+n)
    for j in range(1,9):
        if i%7==0:continue
        parent=0 if i%7==1 else j-1 if i%7==2 else r.randrange(j)
        children[parent].insert(0,j)
        n=LINK+16*(5+j)
        put(buf,n,P+slot(j));put(buf,n+4,get(buf,slot(parent)+0x540))
        put(buf,slot(parent)+0x540,P+n)
    return ids,valid,children,nodes
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE
Q=0x5b00
def fixture(r,i,k):
    buf=bytearray(r.randbytes(SIZE));ids,valid,kids,types=graph(i,buf,r)
    pool=[0,ids[0],ids[2],ids[4],ids[6],ids[7],ids[8],0x33ffff,0x180005]
    now=pool[i%len(pool)];obj=valid.get(now)
    put(buf,HANDLE,now);out=buf.copy()
    def init(offset,value):
        put(buf,offset,value);put(out,offset,value)
    def child(at,want,skip):
        for pos,j in enumerate(kids[at]):
            if types[j]==want or want==-1:
                if not skip:return j
                skip-=1
            nested=child(j,want,skip)
            if nested is not None:return nested
            if types[at]==-2 and pos+1==len(kids[at]):return j
        return None
    args=();pop=None;fp=();ret=None;mask=MASK;cx=P+HANDLE
    extra=Counter()
    if k in ('is_live','get_default','alpha','set_color','resolve','find_child','find_child_handle'):
        if obj is None:
            put(out,HANDLE,0);extra['failed_lookup']+=1
        else:extra['list' if(now&65535)==65535 else 'slot']+=1
        if k=='is_live':ret=int(obj is not None)
        elif k in ('resolve','get_default'):ret=(P+0xd8 if k=='get_default' else 0)if obj is None else P+slot(obj)
        elif k=='alpha':
            mask=255;ret=0 if obj is None else out[slot(obj)+0x4af]
        elif k=='set_color':
            args=(r.getrandbits(32),)
            if obj is not None:put(out,slot(obj)+0x4ac,args[0])
        else:
            want=r.choice([-1,0,2,3,4,99]);skip=i%5 if k=='find_child'else 0
            hit=None if obj is None else child(obj,want,skip)
            extra['matching_child']+=hit is not None
            if k=='find_child':
                args=(want,skip);ret=0 if hit is None else P+slot(hit)
            else:
                args=(P+OUTPUT,want,i);ret=P+OUTPUT
                put(out,OUTPUT,0 if hit is None else ids[hit])
    elif k in ('item_exists','get_item'):
        item=r.randrange(32);args=(item,);cx=P+Q
        offset=Q+(0x1364 if k=='get_item'else 0x628)+4*item
        init(offset,now)
        if k=='get_item':
            if obj is None:put(out,offset,0)
            ret=0 if obj is None else P+slot(obj)
        else:ret=int(obj is not None)
        extra['valid']+=obj is not None
    elif k=='set_heading':
        obj=r.randrange(9);v=r.getrandbits(32);fp=(0,v);cx=P+slot(obj)
        put(out,slot(obj)+0x44,v);out[slot(obj)+0x4b8]=1
    elif k=='scan_slots':
        old=1023 if i%5==0 else r.randrange(1024);init(Q+32,old)
        cx=P+Q;stop=1024 if i%131==0 else i%17
        for n in range(min(stop+1,1024)):
            at=(old+1+n)%1024;ix=Q+36+4*at
            token=r.choice([ids[8],0x180005,0x33ffff]) if n<stop else r.choice(pool[:6])
            init(ix,token)
            if n<stop:put(out,ix,0)
        ret=MASK if stop==1024 else (old+stop)%1024
        put(out,Q+32,(old+min(stop+1,1024))%1024)
        extra['exhausted']+=stop==1024;extra['wrap']+=old+stop>=1023
    elif k=='stop_200':
        cx=0;args=(P+slot(0),);pop=0;ret=0
        init(slot(0)+0x570,P+Q)
        tokens=[pool[i%len(pool)]for i in range(200)]if i%3 else r.choices(pool,k=200)
        for n,token in enumerate(tokens):
            init(Q+n*4,token);hit=valid.get(token)
            if hit is None:put(out,Q+n*4,0)
            else:put(out,slot(hit)+0x2c,MASK);out[slot(hit)+0x4b4]=0
        extra['lookups']+=200
    elif k in ('collect_first','collect_second'):
        cx=P+GROUP
        target=r.choice([0,1,26,28,29,30,36,37,43,44,45,51,52,-1])
        args=(target,)
        start=GROUP+(8 if k=='collect_second'else 0)
        tail=GROUP+16
        out[tail:tail+16]=word(P+GROUP)+bytes(12)
        selected=0;tokens=r.sample(range(9),i%10)
        init(start,P+Q if tokens else 0)
        for m,u in enumerate(tokens):
            node=Q+16*m
            init(node,P+slot(u));init(node+4,P+node+16 if m+1<len(tokens)else 0)
            layer=r.choice([26,28,29,30,36,37,43,44,45,51,52,target])
            state=r.choice([0,0,0,1,-1])
            init(slot(u)+0x18,layer);init(slot(u)+0x578,state)
            if state:continue
            if k=='collect_second':layer=layer+15 if 29<=layer<=36 else (43 if layer==26 else 45)
            elif 44<=layer<=51:layer-=15
            elif layer==43:layer=26
            if target!=layer:continue
            nd=slot(u)+0x51c
            out[nd:nd+16]=word(P+slot(u))+word(0)+word(P+tail)+word(0)
            put(out,tail+4,P+nd);tail=nd;selected+=1
        ret=selected;extra['none']+=selected==0;extra['multiple']+=selected>1
    else:raise ValueError(k)
    return buf,out,dict(ecx=cx,args=args,pop=pop,fp=fp,limit=700000),ret,mask,extra
def audit(v,what,p,n,value,c):
    if STACK-65536<=p and p+n<=STACK:return
    if not P<=p or p+n>P+SIZE:c.bad.append((p,n))
def test(seed,count):
    plan,cpus=start()
    snapshot={'anchors':{h:plan['anchors'][h] for h in ['0x4cb0a0', '0x4cb8b0', '0x5d19bc']},
              'procedures':{h:plan['procedures'][h] for h in ['0x40e220', '0x40ff90', '0x415d90', '0x431680', '0x4cac40', '0x4cae60', '0x4cae90', '0x4caec0', '0x4caed0', '0x4cafa0', '0x4cc840', '0x4cc8e0', '0x4d0990', '0x4da840']}}
    plan=snapshot
    proof={k:setup(c,plan)for k,c in cpus.items()}
    for c in cpus.values():
        c.bad=[];c.v.hook_add(UC_HOOK_MEM_WRITE,audit,c)
    obs={};errors={};total=0
    for h,row in plan['procedures'].items():
        a=int(h,16);kind=row['details']['kind'];r=keyed(seed,h);fail=0
        digests={m:hashlib.sha256()for m in cpus};expect=hashlib.sha256()
        paths=Counter();size=count if kind!='stop_200'else max(32,count//4)
        for j in range(size):
            src,out,args,ret,mask,stats=fixture(r,j,kind);paths.update(stats);total+=1
            red=r.randbytes(32);want=red[:16]+out+red[16:]+(word(ret)if ret is not None else b'')
            expect.update(want)
            for m,c in cpus.items():
                c.write(P-16,red[:16]+src+red[16:])
                eax=c.call(a,edx=j,clobber=j,**args)
                data=c.read(P-16,SIZE+32)+(word(eax&mask)if ret is not None else b'')
                if data!=want or c.bad:
                    fail+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,first=mismatch(data,want),got=eax&mask,expected=ret,writes=c.bad[:3]))
                    c.bad.clear()
                digests[m].update(data)
        visits={}
        for m,c in cpus.items():
            n=row['length']if m=='R'else c.img.procs[c.addr[a]][0][1]
            allow=[(int(k,16),t['body'])for k,t in plan['anchors'].items()if t['code']]
            visits[m]=c.seen(a,n,allow)
        obs[h]=dict(cases=size,failures=fail,kind=kind,paths=paths,results={m:v.hexdigest()for m,v in digests.items()},expected=expect.hexdigest(),
            executed=visits['R'],same_observed_blocks=visits['R']==visits['A']==visits['B'],models=[])
    return dict(summary=dict(roots=len(obs),cases=total,invocations=total*3,failures=sum(v['failures']for v in obs.values()),services=[]),anchors=proof,differences=errors,observations=obs)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
