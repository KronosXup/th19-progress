"""Exercise numeric sizes and stream writes on independently initialized images."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ,UC_HOOK_CODE,UC_MEM_WRITE
from collections import Counter

U8,U16,F32,F64,PUT,REV=0x43f240,0x43f280,0x43f340,0x43f380,0x43e9b0,0x43f200
WIDTH={U8:1,U16:2,F32:4,F64:8}
ROOTS=(*WIDTH,PUT,REV)
BASE=DATA+0x1800
N=1024
CTX=48
BUF=288
TYPES={U8:ord('b'),U16:ord('k'),F32:ord('f'),F64:ord('d')}


def number(r,a,index):
    """Vary unused high argument bits independently of the value and flag."""
    bits=8*WIDTH[a];mask=(1<<bits)-1
    if a in (U8,U16):
        small=(0,mask,1,1<<(bits-1),0,mask>>1,r.getrandbits(bits),0)
        value=small[(index//256+index%11)%len(small)] if index%3 else r.getrandbits(bits)
    else:
        sign=1<<(bits-1);quiet=1<<(22 if a==F32 else 51)
        infinity=0x7f800000 if a==F32 else 0x7ff0000000000000
        cases=(0,sign,quiet|infinity|7,infinity|1,infinity,infinity|sign,1,sign|1,
               infinity-1,mask,quiet<<1,sign|(quiet<<1),r.getrandbits(bits),r.getrandbits(bits))
        value=cases[(index//256*3+index%256)%len(cases)]
    return value


def size(a,value,flag):
    n=WIDTH[a]
    if a in (F32,F64):value&=(1<<(n*8-1))-1
    prefix=int(bool(flag)) if a==U8 else flag
    return prefix+(n if value or not flag else 0)


def listen(c):
    c.trace=[]
    c.entries=[]
    constants={c.addr[0x5aa1c0]:(-1,4),c.addr[0x5aa1c8]:(-2,8)}
    def access(vm,kind,address,width,value,_):
        if STACK-65536<=address and address+width<=STACK:return
        if address in constants:
            rel,n=constants[address]
            check(width==n and kind!=UC_MEM_WRITE and c.read(address,n)==bytes(n),'wrong zero data')
        else:
            rel=address-BASE
            check(0<=rel and rel+width<=N,'out of arena')
        c.trace.append((rel,width,value&((1<<(8*width))-1) if kind==UC_MEM_WRITE else None))
    def visit(vm,ip,length,_):
        sp=vm.reg_read(SP)
        c.entries.append((vm.reg_read(CX),get(c.read(sp+4,4))&255,get(c.read(sp+8,4))&255,
                          sp-c.entries_sp if c.entries else 0))
        if len(c.entries)==1:c.entries_sp=sp
    c.v.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,access)
    c.v.hook_add(UC_HOOK_CODE,visit,begin=c.addr[U8],end=c.addr[U8])


def sample(r,a,j):
    b=bytearray(r.randbytes(N))
    p=CTX+4*r.randrange(0,12)
    off=BUF+r.randrange(12);cursor=16+r.randrange(56)
    put(b,p+8,256);put(b,p+12,cursor);put(b,p+16,BASE+off)
    want=bytearray(b)
    trace=[];calls=[];ret=None
    if a in WIDTH:
        flag=j&255
        mark=flag|(r.getrandbits(24)<<8)
        n=WIDTH[a];v=number(r,a,j)
        args=(v|(r.getrandbits(32) & ~((1<<(n*8))-1)),mark) if n<=4 else (v&MASK,v>>32,mark)
        ret=size(a,v,flag)
        if a==U8:
            calls=[(BASE+p,v,flag,0)]
            if flag:calls.append((BASE+p,0,0,-20))
        if a==F32:trace=[(-1,4,None)]
        if a==F64:trace=[(-2,8,None)]
    else:
        end=off+cursor
        if a==PUT:
            val=r.getrandbits(32);ret=1
            args=(val,r.getrandbits(32));want[end]=val&255
            trace=[(p+12,4,None),(p+16,4,None),(end,1,val&255)]
            amount=1
        else:
            amount=(-8,-1,0,1,2,3,7,16,31,64,96,r.randrange(100))[j%12]
            start=(end,end-1,end+1,end-13,end+25,720+r.randrange(32))[j//12%6]
            args=(BASE+start if amount>0 else 0,amount)
            trace=[(p+16,4,None),(p+12,4,None)]
            for i in range(max(0,amount)):
                index=start+amount-1-i
                val=want[index];want[end+i]=val
                trace.extend(((index,1,None),(end+i,1,val)))
        put(want,p+12,cursor+amount)
        trace.extend(((p+12,4,None),(p+12,4,cursor+amount)))
    return bytes(b),p,args,(bytes(want),ret,trace,calls)


def encode(row):
    return row[0]+repr(row[1:]).encode()


def direct(seed,count):
    plan,cpus=start()
    check(count>=256 and count%256==0,'full marker coverage required')
    for c in cpus.values():listen(c)
    observed={m:load('retail' if m=='R' else m)['observed'] for m in cpus}
    obs={};errors={}
    for a in ROOTS:
        h=hex(a);r=keyed(seed,'stream-numeric/'+h)
        truth=hashlib.sha256();results={m:hashlib.sha256()for m in cpus}
        traces={m:hashlib.sha256()for m in cpus}
        failed=0;flags=set();paths=Counter()
        for j in range(count):
            before,p,args,expected=sample(r,a,j)
            truth.update(encode(expected))
            if a in WIDTH:
                marker=args[-1]&255;flags.add(marker)
                paths['no_payload' if expected[1]==(int(bool(marker)) if a==U8 else marker) else 'payload']+=1
                if not marker:paths['no_prefix']+=1
                if a==U8 and marker:paths['recursive']+=1
                if a in (F32,F64):
                    bits=args[0] if a==F32 else args[0]+(args[1]<<32)
                    sign=1<<(WIDTH[a]*8-1);mag=bits&(sign-1)
                    inf=0x7f800000 if a==F32 else 0x7ff0000000000000
                    if not mag:paths['minus_zero' if bits else 'plus_zero']+=1
                    if mag>inf:paths['nan']+=1
                    if mag==inf:paths['infinity']+=1
                    if 0<mag<(1<<(23 if a==F32 else 52)):paths['subnormal']+=1
            if a==REV:
                paths['negative' if args[1]<0 else 'empty' if not args[1] else 'nonempty']+=1
                if args[1]>0 and abs(args[0]-get(before,p+16)-get(before,p+12))<args[1]:paths['overlap']+=1
            if a==PUT:paths['write']+=1
            for m,c in cpus.items():
                c.trace.clear();c.entries.clear();c.write(BASE,before)
                v=c.call(a,ecx=BASE+p,edx=0x4f3400+j,args=args,clobber=j)
                ret=None if a==REV else v&255 if a==PUT else v
                actual=(c.read(BASE,N),ret,c.trace,c.entries)
                results[m].update(encode(actual))
                traces[m].update(repr((c.trace,c.entries,c.v.reg_read(x.UC_X86_REG_MXCSR))).encode())
                if actual!=expected:
                    failed+=1
                    issue=errors.setdefault(h,{}).setdefault(m,dict(count=0,first=dict(
                        case=j,byte=mismatch(expected[0],actual[0]),returns=[expected[1],ret],
                        intended=expected[2][:10],actual=c.trace[:10],recursion=c.entries[:])))
                    issue['count']+=1
        blocks={m:c.seen(a,observed[m][hex(c.addr[a])]['n']) for m,c in cpus.items()}
        hashes={m:d.hexdigest()for m,d in results.items()}
        tx={m:d.hexdigest()for m,d in traces.items()}
        if not failed:check(set(hashes.values())=={truth.hexdigest()} and len(set(tx.values()))==1,'unreported trace divergence')
        obs[h]=dict(cases=count,failures=failed,models=[],expected=truth.hexdigest(),hashes=hashes,markers=len(flags),
                    paths=paths,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],memory_and_mxcsr=tx)
    total=len(ROOTS)*count
    check(sum(c.calls for c in cpus.values())==3*total,'missing calls')
    return dict(summary=dict(cases=total,roots=len(ROOTS),invocations=3*total,failures=sum(t['failures'] for t in obs.values())),
                observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
