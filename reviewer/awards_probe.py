"""Counters and score scope. Match both writes to global state and the lookup order.
A second independent receiver must work even when the global coefficient disagrees."""
import sys
sys.path[:0]=['/judge','/libpy']
from dual_measured import *
LEVEL,FILTER,POWER,BIG,SMALL,REMOTE=ROOTS=(0x42fb80,0x42fc50,0x42fc70,0x548bc0,0x548c60,0x548d00)
ADJUST=0x40b500
STATE=0x62b0c0
SIDE_METER=0x5d1ad0
SIZE_SCORE=0x1b0
TEMP=0x1000
GAUGE=0x260
TARGET=0xa80
AT=0xc90
LABELS={BIG:1,SMALL:5,REMOTE:10}
def coefficient(n):
    return [0.5,1.,single(fbits(1.2)),1.5][min(n,3)]
def install(c):
    v=c.v;c.events=[];c.unexpected=[]
    g=c.addr[STATE];lo=g&~4095;hi=(g+SIZE_SCORE+4095)&~4095
    check(not c.img.code(g)and g>=c.img.code_end,'score is not data')
    check(all(c.addr[STATE+k]==g+k for k in (4,0x194,0x1a0,0x1a8)),'score fields not contiguous')
    check(c.addr[SIDE_METER]==c.addr[SIDES[1]]+44,'different side record')
    v.mem_protect(lo,hi-lo,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(c.addr[SIDE_METER],word(A+OWNER))
    def writes(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if A<=p and p+n<=A+SIZE:return
        if g<=p and p+n<=g+SIZE_SCORE:return
        c.unexpected.append((hex(p),n))
    def trace(vm,p,n,k):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX)
        if k==LEVEL:
            c.events.append(('level',1 if cx==g else 2 if cx==A+TEMP else cx))
        elif k==ADJUST:c.events.append(('credit',cx,get(c.read(sp+4,4))))
        elif k==LOOKUP:c.events.append(('lookup',cx,get(c.read(sp+4,4))))
    for key in (LEVEL,ADJUST,LOOKUP):
        p=c.addr[key];v.hook_add(UC_HOOK_CODE,trace,key,begin=p,end=p)
    v.hook_add(UC_HOOK_MEM_WRITE,writes)
def project(n,stat,actor,a):
    rank=clamp(get(stat,0x190),99999);put(stat,0x190,rank)
    scale=coefficient(rank)
    amount=int(single(fbits(single(fbits(n))*scale)))
    if a==REMOTE:
        cap=get(stat,0x1a8)
        bonus=clamp(get(stat,0x1a0),cap);put(stat,0x1a0,bonus)
        value=signed(n*bonus)
        extra=(abs(value)//100)*(-1 if value<0 else 1)
        put(actor,TARGET+0x1c,get(actor,TARGET+0x1c)+amount+2*extra)
        dest=TARGET+0x1d4
    else:
        offset=GAUGE+(0x50 if a==BIG else 0x54)
        put(actor,offset,min(1400 if a==BIG else 700,signed(get(actor,offset)+amount)))
        dest=GAUGE+0x58
    actor[dest:dest+12]=actor[AT:AT+12]
    mode=clamp(get(stat,0x194),3);put(stat,0x194,mode)
    return not mode and not get(actor,GAUGE+0x64)
def sample(r,j,a,src):
    stats=Counter();labels=[];ret=None;args=();cx=A+GAUGE;ref=False
    state=bytearray(r.randbytes(SIZE_SCORE))
    level=[0,1,2,3,4,-1,99999,100000,-2147483648,2147483647,signed(r.getrandbits(32))][j%11]
    mode=[-1,0,1,2,3,4,0,-499][j//3%8]
    put(state,0x190,level);put(state,0x194,mode);put(state,0x1a0,roll(r));put(state,0x1a8,r.choice([0,1,2,100,1234,65432,99999,2147483647]))
    post=state.copy();modes=(0,0);ids=()
    if a in LABELS:
        raw,ids,modes,_,after,events,_,result=fixture(r,j,ADJUST,src);initial=bytearray(raw)
        put(initial,SIDE+0x38,A+TARGET);put(initial,GAUGE+0x68,A+SIDE)
        put(initial,GAUGE+0x64,j//5%2);put(initial,TARGET+0x1c,roll(r))
        put(initial,GAUGE+0x50,r.choice([0,1400,1399,1401,roll(r)]))
        put(initial,GAUGE+0x54,r.choice([0,700,699,701,roll(r)]))
        initial[AT:AT+12]=r.randbytes(12)
        n=r.choice([-214748300,-99999,-100,-1,0,1,5,10,30,700,1400,16777217,214748300,r.randint(-10000000,10000000)])
        args=(n,A+AT);out=initial.copy();labels=[('level',1)]
        notify=project(n,post,out,a);stats['rank_'+str(min(3,get(post,0x190)))]+=1
        if notify:
            amount=LABELS[a];labels+= [('credit',A+OWNER,amount),*events]
            for p in MANAGERS:out[p+0x4b60:p+0x4b74]=after[p+0x4b60:p+0x4b74]
            if result=='added':put(out,STAT+8,clamp(get(initial,STAT+8)+amount,10000))
            stats[result]+=1
        else:stats['suppressed']+=1
    else:
        initial=bytearray(src)
        if a==LEVEL:
            ref=not j%2;cx=0 if ref else A+TEMP
            local=bytearray(r.randbytes(SIZE_SCORE));put(local,0x190,level)
            initial[TEMP:TEMP+SIZE_SCORE]=local
            if not ref:put(state,0x190,2 if clamp(level,99999)==1 else 1)
            post=state.copy();out=initial.copy();rank=clamp(level,99999)
            if ref:put(post,0x190,rank)
            else:put(out,TEMP+0x190,rank)
            ret=fbits(coefficient(rank));labels=[('level',1 if ref else 2)]
            stats['global'if ref else'second_object']+=1
        elif a==FILTER:
            cx=A;policy=(r.getrandbits(32)&~0x21)|[0,1,32,33][j%4]
            cond=(r.getrandbits(32)&~0xc00)|[0,0x400,0x800,0xc00][j//4%4]
            put(initial,0x639c,policy);put(initial,0x63a0,cond)
            out=initial.copy();ret=int(bool(policy&0x21 or cond&0xc00));stats['filter_'+str(ret)]+=1
        elif a==POWER:
            raw=[0,1,99,100,101,399,400,401,-1,-2147483648,2147483647,roll(r)]
            x=raw[j%12];y=raw[j//12%12]
            put(initial,GAUGE+0x18,x);put(initial,GAUGE+0x20,y)
            xx=clamp(x,400);yy=max(100,clamp(y,400))
            out=initial.copy();put(out,GAUGE+0x18,xx);put(out,GAUGE+0x20,yy)
            ret=xx//yy;stats['quotient_'+str(ret)]+=1
    return initial,state,ids,modes,cx,args,ref,out,post,ret,labels,stats
def encode(area,glob,value,events):
    return area+glob+(word(value)if value is not None else b'')+json.dumps(events,separators=(',',':')).encode()
def run(seed,count):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():install(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};stats=Counter();bad=0
        for j in range(count):
            initial,stat,ids,sides,cx,args,global_input,out,post,answer,events,kind=sample(r,j,a,src)
            want=encode(out,post,answer,events);ref.update(want);stats.update(kind)
            for m,c in cpus.items():
                bind(c,initial,ids,sides);g=c.addr[STATE];c.v.mem_write(g,bytes(stat))
                value=c.call(a,g if global_input else cx,args=args,clobber=j)
                if a==LEVEL:value=c.v.reg_read(X0)&MASK
                data=encode(c.read(A,SIZE),c.read(g,SIZE_SCORE),value if answer is not None else None,c.events);hashes[m].update(data)
                if data!=want or c.unexpected:
                    i=mismatch(data,want);bad+=1
                    errors.setdefault(h,{}).setdefault(m,dict(sample=j,offset=i,observed=data[i:i+12].hex()if i!=None else None,expected=want[i:i+12].hex()if i!=None else None,
                        value=value,answer=answer,trace=c.events[:],events=events,writes=c.unexpected[:3]))
                    c.unexpected.clear()
        seen={}
        for m,c in cpus.items():
            def length(key):return (plan['procedures'][hex(key)]['length']if key!=LOOKUP else 209)if m=='R'else c.img.procs[c.addr[key]][0][1]
            seen[m]=c.seen(a,length(a),[(p,length(p))for p in (LOOKUP,LEVEL,ADJUST)]if a in LABELS else [])
        obs[h]=dict(cases=count,failures=bad,paths=stats,models=[],hashes={m:t.hexdigest()for m,t in hashes.items()},expected=ref.hexdigest(),blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(roots=len(obs),cases=len(obs)*count,invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
