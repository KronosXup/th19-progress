"""Numerical ECL context tests. Synthetic sorted names and bounded stack data only.
No game files are parsed. Each CPU sees identical inputs and an independent external variable provider.
The provider can only reply to slots 2..5. Internal loads, writes, pointer results and casts are guest code."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
import math
from collections import Counter
A=DATA+0x2000
ARCH=0x40
CTX=0x300
FRAME=0x1600
STACK_DATA=FRAME+12
ITEMS=0x2800
STRINGS=0x3100
SECTION=0x3600
KEY=0x4000
VALUE=0x4100
VT=0x4200
STATE=0x4600
ENEMY=0x4800
SIZE=0xa100
PORT=0x3500000
SYMBOLS=[0x436a40,0x56bab0,0x56beb0,0x56bf30]
READERS=[0x56b650,0x56b700,0x56b770,0x56b870,0x56b900]
BRIDGES={0x50c1b0:0x56b650,0x50d050:0x56b700,0x50c1d0:0x56b770,0x50d060:0x56b870}
FLOATS=(0x50c1d0,0x56b770)
def publish_fp(v,val):
    value=single(val)
    check(math.isfinite(value)and value!=0,'model expects normal bounded returns')
    fraction,exp=math.frexp(abs(value))
    v.reg_write(x.UC_X86_REG_FPSW,0x3800)
    v.reg_write(x.UC_X86_REG_FPTAG,0x3fff)
    v.reg_write(x.UC_X86_REG_FP7,(int(fraction*(1<<64)),(exp+16382)|(0x8000 if value<0 else 0)))
def setup(c):
    c.v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    c.v.mem_write(PORT,b'\xcc'*4096)
    c.trace=[];c.outside=[];c.response={}
    def boundary(v,p,n,slot):
        sp=v.reg_read(SP);key=get(c.read(sp+4,4))
        c.trace.append((slot,v.reg_read(CX),signed(key)))
        if slot==4:publish_fp(v,c.response[slot])
        else:v.reg_write(AX,c.response[slot])
        v.reg_write(CX,0x33444433);v.reg_write(DX,0x88776655)
        v.reg_write(SP,sp+8);v.reg_write(IP,get(c.read(sp,4)))
    for slot in range(2,6):
        p=PORT+slot*16;c.v.hook_add(UC_HOOK_CODE,boundary,slot,begin=p,end=p)
    def write(v,k,p,n,val,arg):
        if STACK-65536<=p and p+n<=STACK:return
        if not(A<=p and p+n<=A+SIZE):c.outside.append((hex(p),n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
def base(r):
    d=bytearray(r.randbytes(SIZE))
    put(d,CTX,A+VT);put(d,CTX+12,A+FRAME);put(d,CTX+0x1218,A+ARCH)
    put(d,FRAME+0x1018,A+CTX);put(d,ENEMY+0x55c8,A+CTX)
    put(d,ARCH+0x20c,A+ITEMS)
    for i in range(6):put(d,VT+4*i,PORT+16*i if i>=2 else 0)
    return bytes(d)
def resp(r):
    return {2:r.getrandbits(32),3:A+STATE+r.randrange(24)*4,4:fbits(r.choice([-1,1])*(1+r.randrange(100000))/32),5:A+STATE+128+r.randrange(24)*4}
def convert(raw,before,after):
    if before=='i'and after=='f':return fbits(signed(raw))
    if before=='f'and after=='i':return int(single(raw))&MASK
    return raw
def table(r,j,d):
    count=r.choice([0,1,2,3,5,8,13,19,31]) if j%3 else 16
    values=sorted(set([b'item'+bytes([i+32]) for i in range(count-2)]+[b'\x7fQ',b'\xe7Q']))[:count]
    query=r.choice(values)if j%2 and count else r.choice([b'',b'item',b'item\xf0',b'prefix',b'\xff',b'\x80Q'])
    put(d,ARCH+8,count)
    for i,name in enumerate(values):
        addr=STRINGS+12*i;d[addr:addr+len(name)+1]=name+b'\0'
        put(d,ITEMS+i*8,A+addr);put(d,ITEMS+i*8+4,A+SECTION+16*i)
    d[KEY:KEY+len(query)+1]=query+b'\0'
    return values.index(query)if query in values else -1
def operand(d,r,j,address,responses):
    a=BRIDGES.get(address,address)
    floating=a in (0x56b770,0x56b870);dst=a in (0x56b700,0x56b870)
    n=0 if a==0x56b700 else (j//9)%16
    mask=r.getrandbits(16);mode=j%9;events=[]
    loc=SECTION+16+get(d,FRAME+8);top=get(d,STACK_DATA+4096);base=get(d,STACK_DATA+4100)
    v=0;slot=None
    if not mode:
        mask&=~(1<<n);kind='literal';raw=r.getrandbits(32)
        if floating:raw=fbits(r.uniform(-10000,10000))
        ans=0 if dst else raw
    else:
        mask|=1<<n
        if mode<=3:
            kind='local';v=0 if mode==1 else r.randrange(0,91)*4
            if mode==3 and floating:v+=.75
            k=STACK_DATA+base+int(v)
            ans=A+k if dst else r.getrandbits(32)
            if floating and not dst:ans=fbits(r.uniform(-10000,10000))
            if not dst:put(d,k,ans)
        elif mode<=6 and not dst:
            v=(-1,-100,-r.randint(1,100))[mode-4]
            typ=('i','f','?')[(j//9)%3];kind='stack_'+typ
            prior=r.getrandbits(32)if typ=='i'else fbits(r.uniform(-10000,10000))
            if typ=='?'and not floating:prior=r.getrandbits(32)
            k=STACK_DATA+top+v*8
            put(d,k,ord(typ));put(d,k+4,prior);ans=convert(prior,typ,'f'if floating else'i')
        else:
            v=r.choice([-1,-100,-101,-10000,-12020])if dst else r.choice([-101,-115,-10000,-20222])
            if mode==8 and floating:v=-.5
            slot={0x56b650:2,0x56b700:3,0x56b770:4,0x56b870:5,0x56b900:2}[a]
            events.append((slot,A+CTX,int(v)));kind='vtable_'+str(slot);ans=responses[slot]
        raw=fbits(v)if floating else v&MASK
    struct.pack_into('<H',d,loc+8,mask);put(d,loc+16+4*n,raw if a!=0x56b900 else raw^0xff11)
    args=(n,raw)if a==0x56b900 else(n,)
    return args,ans,kind,events
def sample(r,j,entry,src):
    d=bytearray(src);q=FRAME;events=[];outputs=resp(r);ans=0;args=()
    index=r.randrange(1,13);offset=r.randrange(0,49)*4
    put(d,ARCH+8,13);put(d,ITEMS+index*8+4,A+SECTION)
    put(d,FRAME+4,index);put(d,FRAME+8,offset)
    top=r.randrange(250,500)*4;base=r.randrange(0,90)*4
    put(d,STACK_DATA+4096,top);put(d,STACK_DATA+4100,base)
    if entry in SYMBOLS:
        found=table(r,j,d);post=bytearray(d)
        kind='found'if found!=-1 else'absent'
        args=(A+KEY,)
        if entry==0x56bab0:q=ARCH;ans=found&MASK
        else:
            q=CTX;put(post,FRAME+4,found)
            if entry==0x436a40:ans=None
            else:
                put(post,FRAME,0);put(post,FRAME+8,0)
                if entry==0x56beb0:
                    q=ARCH;args=(A+CTX,A+KEY);put(d,CTX+0x1218,0)
    elif entry==0x56bef0:
        if j%4==0:put(d,FRAME+8,-1)
        if j%4==1:put(d,FRAME+4,-1)
        ans=0 if j%4<=1 else A+SECTION+16+offset;kind='null'if not ans else'instruction'
        post=d
    elif entry==0x56bc00:
        q=STACK_DATA
        req=r.choice([0,4,8,12,4092-top,4096-top,4120-top,r.randrange(0,1100)*4]);args=(req,)
        post=bytearray(d)
        if top+req>=4096:ans=MASK;kind='full'
        else:
            kind='reserved';put(post,q+top+req,base);put(post,q+4096,top+req+4);put(post,q+4100,top)
    elif entry==0x56bc50:
        q=STACK_DATA;off=-8*r.randrange(1,101);tag='if?'[(j//3)%3];target='if?'[j%3];kind=tag+'->'+target
        raw=r.getrandbits(32)if tag!='f'else fbits(r.uniform(-1e7,1e7))
        put(d,q+top+off,ord(tag));put(d,q+top+off+4,raw);post=bytearray(d)
        output=VALUE if j&1 else q+top+off+4
        args=(off,A+output,ord(target));put(post,output,convert(raw,tag,target))
    else:
        check(entry in READERS or entry in BRIDGES,'unused case')
        q=ENEMY if entry in BRIDGES else FRAME
        args,ans,kind,events=operand(d,r,j,entry,outputs);post=d
    return bytes(d),dict(ecx=A+q,args=args),outputs,bytes(post),events,ans,kind
def invoke(c,a,params):
    c.trace.clear()
    value=c.call(a,**params,limit=55000)
    return c.v.reg_read(X0)&MASK if a in FLOATS else value
def record(data,events,ans):return data+repr((events,ans)).encode()
def test(seed,n):
    plan,cpus=start();obs={};errors={};total=0;paths=Counter()
    for c in cpus.values():setup(c)
    for h,row in plan['procedures'].items():
        address=int(h,16);r=keyed(seed,h);src=base(r);ref=hashlib.sha256();tracks={m:hashlib.sha256()for m in cpus};counts=Counter();bad=0
        for j in range(n):
            before,params,response,expected,events,ans,kind=sample(r,j,address,src)
            counts[kind]+=1;paths[kind]+=1;total+=1;want=record(expected,events,ans);ref.update(want)
            for m,c in cpus.items():
                c.response=response;c.write(A,before);value=invoke(c,address,params)
                result=c.read(A,SIZE);dat=record(result,c.trace,value if ans!=None else None);tracks[m].update(dat)
                if dat!=want or c.outside:
                    bad+=1
                    errors.setdefault(h,{}).setdefault(m,dict(sample=j,case=kind,offset=mismatch(expected,result),actual=value,expected=ans,observed=c.trace[:],events=events,escape=c.outside[:3]))
                    c.outside.clear()
        blocks={}
        for m,c in cpus.items():
            p=c.addr[address];length=row['length']if m=='R'else c.img.procs[p][0][1]
            related={BRIDGES[address]} if address in BRIDGES else {0x436a40}if address in (0x56beb0,0x56bf30)else set()
            valid=[(c.addr[k],plan['procedures'][hex(k)]['length']if m=='R'else c.img.procs[c.addr[k]][0][1])for k in related]
            valid+=[(PORT+16*i,1)for i in range(2,6)]
            check(all(any(q<=z and z+w<=q+nn for q,nn in [(p,length)]+valid)for z,w in c.blocks),'unexpected code outside '+h+' '+m+' '+str([hex(z)for z,w in c.blocks if not any(q<=z and z+w<=q+nn for q,nn in [(p,length)]+valid)][:3]))
            seen=sorted((z-p,w)for z,w in c.blocks if p<=z<p+length);check(seen,'no paths')
            c.blocks.clear();blocks[m]=seen
        models=row['details'].get('models',[])
        obs[h]=dict(cases=n,failures=bad,models=models,paths=counts,expected=ref.hexdigest(),hashes={m:d.hexdigest()for m,d in tracks.items()},blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=total,roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(z['failures']for z in obs.values()),paths=paths),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
