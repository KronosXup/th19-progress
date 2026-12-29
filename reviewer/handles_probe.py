"""Reach the live object through each tested operation. Compare the entire caller-state fixture
and all remote cursor words in three independent x86 images. No lookup, list or timer is simulated."""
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
def expectation(r,i,k):
    buf=bytearray(r.randbytes(SIZE));ids,valid,kids,types=graph(i,buf,r)
    out=buf.copy()
    current=[0,ids[0],ids[2],ids[4],ids[6],ids[7],ids[8],0x33ffff,0x180005][i%9]
    put(buf,HANDLE,current);put(out,HANDLE,current)
    obj=valid.get(current)
    def visit(x,flag):
        if flag=='mark':put(out,slot(x)+0x578,1)
        else:out[slot(x)+0x4b5]=int(flag=='show')
        for j in kids[x]:visit(j,flag)
    def child(start,want,skip):
        for j in kids[start]:
            if types[j]==want or want==-1:
                if skip==0:return j
                skip-=1
            if kids[j]:
                nested=child(j,want,skip)
                if nested is not None:return nested
            if types[start]==-2 and j==kids[start][-1]:return j
        return None
    x,y=r.getrandbits(32),r.getrandbits(32)
    fp=(0,0,x,y);ret=None;args=();cx=P;pop=None
    stage=r.choice([0,0x7fff,0xfffe,0xffff,0x10000,MASK,r.getrandbits(32)])
    high={PTRS:r.randbytes(64),DRAW:r.randbytes(4),CURSOR:r.randbytes(12),ATTR:r.randbytes(12)}
    high[ATTR]=high[ATTR][:8]+word(stage)
    after=high.copy()
    if k in ('child','child_id'):
        cx=P+slot(0);want=r.choice([-1,0,2,3,99]);skip=i%5 if k=='child' else 0
        who=child(0,want,skip)
        if k=='child':args=(want,skip);ret=0 if who is None else P+slot(who)
        else:
            args=(P+OUTPUT,want,i);ret=P+OUTPUT
            put(out,OUTPUT,0 if who is None else ids[who])
    elif k=='select_pool':
        args=(P+VALUE,);pop=0;cx=0;ret=1;put(out,0x710,get(buf,VALUE+0x40))
    elif k=='resource':
        cx=P+slot(0);idx=r.randrange(16);entry=r.randrange(12)
        for t in (buf,out):
            put(t,slot(0)+0x20,idx);put(t,slot(0)+0x24,entry)
            put(t,FILE+0x220,P+0x7800)
        high[PTRS]=after[PTRS]=paint(high[PTRS],4*idx,P+FILE)
        ret=P+0x7800+88*entry
    elif k=='reset_cursors':
        after[DRAW]=word(0)
        after[CURSOR]=word(DRAW+4)*2+word(0);after[ATTR]=word(CURSOR+12)*2+word(stage)
    elif k in ('hide','show','mark'):
        if k=='mark':args=(current,)
        else:cx=P+HANDLE
        if obj is not None:visit(obj,k)
    elif k in ('vector_a','vector_b','vector_c','vector_d','position'):
        if k in ('vector_a','vector_b'):cx=P+HANDLE;args=(P+VEC,)
        else:args=(current,P+VEC)
        if obj is not None:
            off=slot(obj)+(0x30 if k=='position' else 0x614)
            out[off:off+12]=buf[VEC:VEC+12]
    elif k in ('offset','scale','angle'):
        args=(current,)
        if obj is not None:
            at=slot(obj)
            if k=='angle':put(out,at+0x44,x);out[at+0x4b8]=1
            else:
                off=at+(0x54 if k=='offset' else 0x5c);put(out,off,x);put(out,off+4,y)
    elif k=='invalidate':
        flag=None if i%9==0 else i%4;args=(0 if flag is None else P+VALUE,)
        for t in (buf,out):
            if flag is not None:put(t,VALUE,flag)
            for j in range(4,8):
                put(t,slot(j)+0x1c,j%4);put(t,slot(j)+0x20,(j+2)%4)
        if flag is not None:
            for j in range(4,8):
                if flag in (j%4,(j+2)%4):put(out,slot(j)+0x578,1)
    elif k in ('front_first','front_second','back_first','back_second','identify'):
        cx=P+GROUP if k!='identify' else P;entry=slot(1);ptr=P+entry
        args=(P+OUTPUT,ptr);ret=P+OUTPUT
        if k!='identify':
            front=k.startswith('front');head=GROUP+(8 if k.endswith('second') else 0)
            node=entry+0x50c;old=slot(2)+0x50c;suffix=slot(3)+0x50c
            linked=i%3!=0;succ=i%3==2
            for t in (buf,out):
                put(t,head,P+old if linked else 0);put(t,head+4,P+old if linked else 0)
                put(t,old+4,P+suffix if succ else 0)
                put(t,old+8,0);put(t,suffix+8,P+old)
            put(out,entry+0x508,P+GROUP);put(out,node,ptr)
            put(out,node+4,0);put(out,node+8,0);put(out,node+12,0)
            if front:
                if linked:put(out,node+4,P+old);put(out,old+8,P+node)
                else:put(out,head+4,P+node)
                put(out,head,P+node)
            else:
                if not linked:put(out,head,P+node)
                else:
                    if succ:put(out,node+4,P+suffix);put(out,suffix+8,P+node)
                    put(out,old+4,P+node);put(out,node+8,P+old)
                put(out,head+4,P+node)
        epoch=((stage+1)&0xffff) or 1
        ident=(epoch<<16)|(get(buf,entry+0x4dc)&65535)
        put(out,entry+0x4d8,ident);put(out,OUTPUT,ident);after[ATTR]=after[ATTR][:8]+word(epoch)
    else:raise ValueError(k)
    return buf,out,high,after,cx,args,pop,fp,ret
def run(seed,count):
    plan,cpus=start();proof={k:setup(c,plan)for k,c in cpus.items()}
    records={};errors={};total=0
    for h,row in plan['procedures'].items():
        a=int(h,16);kind=row['details']['kind'];r=keyed(seed,h)
        digests={m:hashlib.sha256()for m in cpus};expect=hashlib.sha256()
        for j in range(count):
            buf,out,high,after,cx,args,pop,fp,ret=expectation(r,j,kind)
            red=r.randbytes(32);want=red[:16]+out+red[16:]+b''.join(after.values())+(word(ret)if ret is not None else b'')
            expect.update(want)
            for m,c in cpus.items():
                c.write(P-16,red[:16]+buf+red[16:])
                for p,b in high.items():c.v.mem_write(p,b)
                eax=c.call(a,cx,edx=j,args=args,fp=fp,pop=pop,clobber=j)
                data=c.read(P-16,SIZE+32)+b''.join(c.read(p,len(val))for p,val in high.items())+(word(eax)if ret is not None else b'')
                if data!=want:errors.setdefault(h,dict(mode=m,case=j,first=mismatch(data,want),got=eax,expected=ret))
                digests[m].update(data)
            total+=1
        visits={}
        for m,c in cpus.items():
            n=load(m)['observed'][hex(c.addr[a])]['n'] if m!='R' else row['length']
            allow=[(int(k,16),t['body'])for k,t in plan['anchors'].items() if t['code']]
            if kind=='child_id':allow.append((0x4cb0a0,142))
            visits[m]=c.seen(a,n,allow)
        ds={m:v.hexdigest()for m,v in digests.items()}
        if not all(k==expect.hexdigest() for k in ds.values()):errors.setdefault(h,dict(cause='digest'))
        records[h]=dict(cases=count,kind=kind,results=ds,expected=expect.hexdigest(),executed=visits['R'],same_observed_blocks=visits['R']==visits['A']==visits['B'])
    return dict(summary=dict(roots=len(records),cases=total,invocations=total*3,failures=len(errors),services=[]),anchors=proof,differences=errors,observations=records)
print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
