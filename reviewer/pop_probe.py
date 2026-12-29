"""Operand consumption, interpolation destination, linked context selection.
Oracle based on typed stack frames, not on any of the three CPU results. A stack
operand consumes the final value then its type word, independent of the negative
encoded slot number. The read-only operand family is tested in ecl_probe.
All local offsets are aligned and frame data fit in the allocated stack.
The external variable provider, only for nonlocal operands, is modeled.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from ecl_probe import *
FIND=0x5682a0
OUTPUT=0x5683f0
EXPLICIT_F,EXPLICIT_I,FIRST_F,FIRST_I=0x568440,0x568540,0x568600,0x568710
EXTEND=(FIND,OUTPUT,EXPLICIT_F,EXPLICIT_I,FIRST_F,FIRST_I)
TOP=STACK_DATA+4096
HOOKS=[(PORT+16*slot,1)for slot in (2,4,5)]
def install(c):
    setup(c)
    c.mutations=[]
    for p,_ in HOOKS:c.addr[p]=p
    def observe(v,k,p,n,val,arg):
        c.mutations.append((p-A,n,val&((1<<(n*8))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,observe,begin=A,end=A+SIZE-1)
def linked(d,r,j):
    count=j%4+1
    nodes=[CTX+0x121c,0x4500,0x4540,0x4580][:count]
    frames=[FRAME,0x5000,0x6400,0x7800][:count]
    keys=r.sample(range(-300,300),count)
    k=(j//4)%4
    if k==2:keys[-1]=keys[0]
    target=keys[0] if k==0 else keys[-1] if k<=2 else r.randint(301,1024)
    for i,(node,frame,ident) in enumerate(zip(nodes,frames,keys)):
        put(d,node,A+frame)
        put(d,node+4,A+nodes[i+1]if i+1<count else 0)
        put(d,node+8,A+nodes[i-1]if i else 0)
        put(d,frame+0x1014,ident)
    found=A+nodes[keys.index(target)] if target in keys else 0
    return dict(ecx=A+CTX,args=(target,)),found,('front','last','first_equal','absent')[k]
def make_sample(r,j,entry,src):
    d=bytearray(src);reply=resp(r);events=[];writes=[]
    if entry==FIND:
        arg,ans,kind=linked(d,r,j)
        return bytes(d),arg,reply,bytes(d),events,writes,ans,kind
    idx=r.randrange(1,13);off=r.randrange(0,49)*4
    put(d,ARCH+8,13);put(d,ITEMS+idx*8+4,A+SECTION)
    put(d,FRAME+4,idx);put(d,FRAME+8,off)
    top=r.randrange(256,510)*4;local=r.randrange(0,91)*4
    put(d,TOP,top);put(d,TOP+4,local)
    instr=SECTION+16+off
    alternate=0x3900+r.randrange(0,9)*4
    dest=entry==OUTPUT
    floating=entry in (OUTPUT,FIRST_F,EXPLICIT_F)
    explicit=entry in (EXPLICIT_F,EXPLICIT_I)
    mode=j%12
    n=1 if dest else ((j//12)%16 if explicit else 0)
    flag=r.getrandbits(16)
    if not mode:flag&=~(1<<n)
    else:flag|=1<<n
    root=r.randrange(103,146)*4 if dest else local
    if not mode:
        kind='literal'
        raw=fbits(r.uniform(-1e5,1e5)) if floating else r.getrandbits(32)
        ans=0 if dest else raw
    else:
        if mode in (1,2,3):
            kind='local';value=0 if mode==1 else r.randrange(1,90)*4
            if mode==3 and floating:value+=.75
            p=STACK_DATA+root+int(value)
            ans=A+p if dest else fbits(r.uniform(-1e6,1e6)) if floating else r.getrandbits(32)
            if not dest:put(d,p,ans)
        elif not dest and mode<=9:
            t='if?'[(mode-4)%3]
            value=(-1,-100,-2,-39,-99,-r.randrange(2,99))[mode-4]
            if mode==7 and floating:value-=.75
            kind='consume_'+t
            prior=fbits(r.uniform(-1e6,1e6))if t=='f'or (t=='?'and floating)else r.getrandbits(32)
            put(d,STACK_DATA+top-8,(r.getrandbits(24)<<8)|ord(t));put(d,STACK_DATA+top-4,prior)
            ans=convert(prior,t,'f'if floating else 'i')
            writes=[(TOP,4,top-4),(TOP,4,top-8)]
        else:
            value=r.choice([-1,-2,-99,-100,-101,-10000,-13500])if dest else r.choice([-101,-115,-10000,-12567])
            if mode==11 and floating:value=r.choice([-.75,-100.5,-100.125])
            slot=5 if dest else 4 if floating else 2
            events.append((slot,A+CTX,int(value)));kind='provider_'+str(slot);ans=reply[slot]
        raw=fbits(value)if floating else value&MASK
    arg=dict(ecx=A+FRAME)
    struct.pack_into('<H',d,instr+8,(flag^2)if dest else flag)
    put(d,instr+16+4*n,raw^0xb831 if dest or explicit else raw)
    if dest:
        struct.pack_into('<H',d,alternate+8,flag);put(d,alternate+20,raw)
        arg.update(args=(A+alternate,root,n))
    elif entry==EXPLICIT_I:arg.update(args=(n,raw))
    else:
        arg.update(args=(n,))
        if entry==EXPLICIT_F:arg.update(fp=(r.getrandbits(32),r.getrandbits(32),raw))
    expected=bytearray(d)
    for p,_,val in writes:put(expected,p,val)
    return bytes(d),arg,reply,bytes(expected),events,writes,ans,kind
def test_pop(seed,n):
    plan,cpus=start();obs={};errors={};stats=Counter()
    for c in cpus.values():install(c)
    for address in EXTEND:
        h=hex(address);row=plan['procedures'][h]
        r=keyed(seed,h);src=base(r)
        ref=hashlib.sha256();tracks={m:hashlib.sha256()for m in cpus};counts=Counter();bad=0
        for j in range(n):
            before,params,response,expected,events,writes,ans,kind=make_sample(r,j,address,src)
            counts[kind]+=1;stats[kind]+=1
            want=record(expected,(events,writes),ans);ref.update(want)
            for m,c in cpus.items():
                c.mutations.clear();c.response=response;c.write(A,before)
                value=invoke(c,address,params)
                if address in (FIRST_F,EXPLICIT_F):value=c.v.reg_read(X0)&MASK
                result=c.read(A,SIZE)
                dat=record(result,(c.trace,c.mutations),value);tracks[m].update(dat)
                if dat!=want or c.outside:
                    bad+=1
                    errors.setdefault(h,{}).setdefault(m,dict(sample=j,case=kind,offset=mismatch(expected,result),
                        actual=value,expected=ans,observed=c.trace[:],events=events,writes=writes,stores=c.mutations[:4],escape=c.outside[:3]))
                    c.outside.clear()
        blocks={m:c.seen(address,row['length']if m=='R'else c.img.procs[c.addr[address]][0][1],HOOKS) for m,c in cpus.items()}
        obs[h]=dict(cases=n,failures=bad,models=row['details'].get('models',[]),paths=counts,expected=ref.hexdigest(),
            hashes={m:d.hexdigest()for m,d in tracks.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),
            failures=sum(z['failures']for z in obs.values()),paths=stats),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(test_pop(sys.argv[1],int(sys.argv[2]))))
