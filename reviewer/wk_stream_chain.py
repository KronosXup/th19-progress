"""Use the supplied original callers as isolated test contexts, without patching any image.
43FA10 is entered at its prologue. 49CC70 uses three bounded call-site paths only.
At a natural callee boundary, run the tested entry with the CPU state from its own caller.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_stream_probe import *

SITES={U8:0x43facf,U16:0x43fae9,F32:0x43fb3c,F64:0x43fb5e}
STORES=((0x49cdfc,0x49ce0c,PUT),(0x49ce61,0x49ce71,PUT),(0x49cee2,0x49cefa,REV))
SP0=STACK-2048
FRAME=SP0+448
SAVED_VALUES=(0xb0011000,0xb0023000,0xb0045000,0xb0067000)

def load_callers(c,original):
    c.stores=[]
    c.boundary=None
    c.visits=[]
    # Keep the emulation stop address fixed. A previously translated recursive
    # entry may execute past a per-run "until" address on this Unicorn build.
    def instruction(vm,ip,n,_):
        if ip==c.boundary:
            c.stopped=True
            vm.emu_stop()
            return
        c.visits.append((ip,n))
    c.v.hook_add(UC_HOOK_CODE,instruction)
    if c.mode!='R':
        for base in [0x439000,0x43d000,0x43e000,0x43f000,0x49c000]:
            c.v.mem_map(base,4096,UC_PROT_READ|UC_PROT_EXEC)
            c.v.mem_write(base,original.read(base,4096))
    def guard(vm,op,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(BASE<=p and p+n<=BASE+N,'store outside object or data')
        c.stores.append((p-BASE,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,guard)

def prepare(c,buf,values):
    v=c.v;c.blocks.clear();c.stores.clear();c.write(BASE,buf)
    v.mem_write(SP0-512,bytes([0xa5])*1152)
    for reg,x0 in zip(SAVED,values):v.reg_write(reg,x0)
    v.reg_write(SP,SP0)
    v.reg_write(CX,BASE+CTX);v.reg_write(AX,0xf3e00100);v.reg_write(DX,0x67204107)
    v.reg_write(x.UC_X86_REG_EFLAGS,2);v.reg_write(x.UC_X86_REG_MXCSR,0x1f80)
    return v

def reach(c,begin,end):
    c.blocks.clear();c.visits.clear()
    c.stopped=False;c.boundary=end
    c.v.emu_start(begin,STOP,count=800)
    c.boundary=None
    check(c.stopped==(end!=STOP),'missing boundary stop')
    check(c.v.reg_read(IP)==end,'did not reach '+hex(end)+' from '+hex(begin)+' '+c.mode+' ip '+hex(c.v.reg_read(IP))+' blocks '+str(sorted((hex(q),m)for q,m in c.blocks)[:32]))

def arrive(c,begin,site,target,argv,values,depth):
    reach(c,begin,target);sp=c.v.reg_read(SP)
    check(sp==SP0-depth and c.v.reg_read(CX)==BASE+CTX and
          c.read(sp,4*(1+len(argv)))==b''.join(word(x0)for x0 in (site+5,*argv)),'caller ABI at '+hex(site))
    check(c.visits[-1:]==[(site,5)],'missed actual call instruction')
    check(not c.stores,'unexpected pre-call changes')
    if target in SITES:
        for helper in (0x439e70,0x439e10,0x439e50):check(any(q==helper for q,_ in c.visits),'accessor not executed')
    else:check(any(q==0x43dac0 for q,_ in c.visits),'capacity path missed')
    stable=tuple(c.v.reg_read(q)for q in SAVED)
    reach(c,c.addr[target],site+5)
    check(c.visits and c.visits[0][0]==c.addr[target] and all(c.addr[target]<=q and q+n<=c.addr[target]+c.lengths[target] for q,n in c.visits),'left tested function')
    check(c.v.reg_read(SP)==sp+4*(len(argv)+1) and stable==tuple(c.v.reg_read(q)for q in SAVED),'callee cleanup')
    if target in SITES:reach(c,site+5,STOP)
    check(tuple(c.v.reg_read(q) for q in SAVED)==values,'caller register drift')

def size_case(c,a,buf,address,arg,marker):
    v=prepare(c,buf,SAVED_VALUES)
    v.mem_write(SP0,word(STOP)+word(address)+word(marker)+word(0x77885544))
    args=(arg,marker) if a!=F64 else (arg&MASK,arg>>32,marker)
    arrive(c,0x43fa10,SITES[a],a,args,SAVED_VALUES,16+4*(1+len(args)))
    check(v.reg_read(SP)==SP0+12 and c.read(SP0+12,4)==word(0x77885544) and
          c.read(BASE,N)==buf and not c.stores,'size caller modified state')
    return v.reg_read(AX)

def store_case(c,route,buf,value):
    begin,site,target=route
    saved=(BASE+CTX,SAVED_VALUES[1],SAVED_VALUES[2],FRAME)
    v=prepare(c,buf,saved)
    if target==REV:
        v.mem_write(FRAME-16,word(value))
        args=(FRAME+8,2)
    else:
        v.mem_write(FRAME-28 if site==0x49ce0c else FRAME+8,word(value))
        args=(value,0)
    arrive(c,begin,site,target,args,saved,12)
    check(v.reg_read(SP)==SP0 and (target==REV or v.reg_read(AX)&255==1),'writer return')
    if target==REV:check(c.read(FRAME+8,4)==word(value&65535),'caller truncation')
    return c.read(BASE,N),c.stores[:]

def apply(buf,values):
    out=bytearray(buf);writes=[]
    for block in values:
        left=get(out,CTX+12)
        pos=get(out,CTX+16)-BASE+left
        for n,v in enumerate(block):
            out[pos+n]=v;writes.append((pos+n,1,v))
        put(out,CTX+12,left+len(block));writes.append((CTX+12,4,left+len(block)))
    return bytes(out),writes

def inputs(r):
    b=bytearray(r.randbytes(N))
    put(b,CTX+8,256);put(b,CTX+12,r.randrange(20));put(b,CTX+16,BASE+BUF+r.randrange(24))
    return b

def clients(seed,n,cpus,truth,res):
    trace=Counter()
    for a in WIDTH:
        r=keyed(seed,'calling/'+hex(a))
        for j in range(n):
            buf=inputs(r);token=144;external=bool(j%2);pos=768 if external else token+16
            arg=number(r,a,j);mark=(j&255)|(r.getrandbits(24)<<8)
            buf[token+36]=TYPES[a];put(buf,token+24,BASE+pos if external else 0);put(buf,token+40,0)
            buf[pos:pos+WIDTH[a]]=arg.to_bytes(WIDTH[a],'little')
            wanted=size(a,arg,mark&255)
            truth.update(word(wanted));trace[hex(SITES[a])]+=1
            for m,c in cpus.items():
                got=size_case(c,a,bytes(buf),BASE+token,arg,mark)
                check(got==wanted,'size path '+m+' '+hex(a)+' '+str(j))
                res[m].update(word(got))
    for route in STORES:
        r=keyed(seed,'stream/'+hex(route[1]))
        for j in range(n):
            buf=inputs(r);v=r.getrandbits(32)
            data=bytes([v&255]) if route[2]==PUT else (v&65535).to_bytes(2,'big')
            wanted=apply(buf,[data])
            truth.update(encode(wanted));trace[hex(route[1])]+=1
            for m,c in cpus.items():
                got=store_case(c,route,buf,v)
                check(got==wanted,'stream path '+m+' '+hex(route[1])+' '+str(j))
                res[m].update(encode(got))
    return trace

def emit(c,data):
    c.stores.clear()
    for block in data:
        if len(block)==1:
            check(c.call(PUT,ecx=BASE+CTX,args=(block[0],0))&255==1,'byte status')
        else:
            check(len(block)==2,'bad record width')
            # The immutable two-byte source for the reverse write is inside this image's input.
            check(c.read(BASE+896,2)==block[::-1],'source changed')
            c.call(REV,ecx=BASE+CTX,args=(BASE+896,2))
    return c.read(BASE,N),c.stores[:]

def restore(seed,n,cpus,truth,res):
    r=keyed(seed,'restore/wk_stream')
    totals=Counter();cursor=slice(CTX+12,CTX+16)
    for j in range(n):
        buf=inputs(r);start=get(buf,CTX+16)-BASE+get(buf,CTX+12)
        lead=[r.randbytes(1)];tail=[r.randbytes(1),bytes(buf[896:898])[::-1],r.randbytes(1)]
        speculative=[bytes([tail[0][0]^128]),r.randbytes(1),r.randbytes(1),r.randbytes(1),bytes([buf[start+5]^255])]
        good,log=apply(buf,lead+tail);mid=apply(buf,lead);correct=apply(mid[0],tail)
        truth.update(good);truth.update(repr(log).encode())
        for m,c in cpus.items():
            c.write(BASE,buf)
            direct=emit(c,lead+tail)
            check(direct==(good,log),'linear stream')
            c.write(BASE,buf)
            checkpoint=emit(c,lead)
            check(checkpoint==mid,'midpoint discrepancy')
            totals['midpoint']+=1
            predicted=emit(c,speculative)
            check(predicted==apply(checkpoint[0],speculative) and predicted[0]!=good,'prediction control')
            c.write(BASE,checkpoint[0])
            fixed=emit(c,tail)
            check(fixed==correct and fixed[0]==direct[0] and checkpoint[1]+fixed[1]==direct[1],'rollback drift')
            totals['corrected']+=1
            res[m].update(fixed[0]);res[m].update(repr(checkpoint[1]+fixed[1]).encode())
            for field in ('omitted_cursor','omitted_buffer'):
                broken=bytearray(checkpoint[0])
                part=cursor if field=='omitted_cursor'else slice(start,start+6)
                broken[part]=predicted[0][part]
                c.write(BASE,broken)
                check(emit(c,tail)[0]!=direct[0],'false negative '+field)
                totals[field]+=1
    return totals

def run(seed,n):
    plan,cpus=start()
    result={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256()
    for m,c in cpus.items():
        c.lengths={a:load('retail' if m=='R'else m)['observed'][hex(c.addr[a])]['n']for a in ROOTS}
        load_callers(c,cpus['R'].img)
    calls=clients(seed,n,cpus,expected,result)
    hist=restore(seed,n,cpus,expected,result)
    hashes={m:v.hexdigest()for m,v in result.items()}
    check(len(calls)==7 and sum(calls.values())==7*n and all(k==3*n for k in hist.values()),'missing context')
    check(set(hashes.values())=={expected.hexdigest()},'run result hash')
    return dict(summary=dict(roots=6,cases=8*n,invocations=sum(c.calls for c in cpus.values())+21*n,
               windows=n,failures=0),history=hist,sites=calls,hashes=hashes,expected=expected.hexdigest(),
               differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
