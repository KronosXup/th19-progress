"""Release-family checks. The reference delete terminal records its pointer, size
and object before acknowledging it. Candidates must consume their own ticket.
Do not run any host heap, VM callback or unwinding code."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
FREE=0x46338c
TABLE=0x5a8b20
FALSE=0x401f20
BIND=0x4177d0
KEYS=[0x4174f0,0x417090,0x41aa90,0x41d620,0x41ecd0,0x424490,0x426ff0,0x428d00,0x42a8b0]
SIZE=dict(zip(KEYS,[108,160,212,292,168,220,196,172,200]))
SLOTS=[KEYS[0],BIND]+[0x409900]*5+[0x409910,0x415a30,FALSE,0x416fc0]
def bindings(c,plan):
    check(plan['anchors'][hex(TABLE)]['pointers']==list(map(hex,SLOTS)),'unknown table')
    for j,k in enumerate(SLOTS):
        p=c.addr[TABLE]+4*j
        check(p in c.img.reloc and get(c.read(p,4))==c.addr[k]and c.img.code(c.addr[k]),'invalid method '+str(j))
    # Non-inventoried short targets remain outside entry counting even if
    # their body through the first return is identical.
    ref=Image(Path('/reference/original.exe'))
    for k in (0x409900,0x409910,0x415a30,0x416fc0):
        seq=[]
        for ins in dis.disasm(ref.read(k,16),k):
            seq.append(ins)
            if ins.mnemonic=='ret':break
        check(seq[-1].mnemonic=='ret','not terminated')
        n=sum(i.size for i in seq);addr=c.addr[k]
        if c.mode!='R':check(c.img.procs[addr][0][1]==n,'different helper extent')
        data=c.read(addr,n);expected=ref.read(k,n)
        if k==0x416fc0:
            call=next(i for i in seq if i.mnemonic=='call')
            check(call.operands[0].imm==0x4cb3d0,'unexpected cleanup route')
            off=call.address-k+call.imm_offset
            check(addr+off+4+signed(get(data,off))==c.addr[0x4cb3d0],'bad member disposal')
            expected=paint(expected,off,c.addr[0x4cb3d0]-addr-off-4)
        check(data==expected,'helper body changed')
def setup(c,plan):
    bindings(c,plan);c.events=[];c.outside=[];c.state=None
    if c.mode!='R':
        c.ticket=c.img.symbols['_release_ticket'];p=c.ticket
        check(p>=c.img.code_end,'ticket location')
        c.v.mem_protect(p&~4095,((p+12+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
    def guard(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if c.state is not None and c.state<=p and p+n<=c.state+4 and not c.events:return
        if c.mode!='R'and c.ticket<=p and p+n<=c.ticket+12 and c.events:return
        c.outside.append((hex(p),n))
    def disposal(vm,p,n,_):
        sp=vm.reg_read(SP);ret,ptr,length=struct.unpack('<3I',c.read(sp,12))
        check(ptr==c.state and length==c.extent and not c.events,'bad allocation identity')
        check(get(c.read(ptr,4))==c.addr[TABLE],'dispatch not restored before release')
        c.events.append((ptr,length,sha(c.read(ptr+4,length-4))))
        if c.mode=='R':
            vm.reg_write(AX,0x77665544);vm.reg_write(CX,0x55665566);vm.reg_write(DX,0xabcdef01)
            vm.reg_write(SP,sp+4);vm.reg_write(IP,ret)
    c.v.hook_add(UC_HOOK_MEM_WRITE,guard)
    q=c.addr[FREE];c.v.hook_add(UC_HOOK_CODE,disposal,begin=q,end=q)
def encode(b,v,events):return bytes(b)+word(v)+repr(events).encode()
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c,plan)
    for a in [*KEYS,FALSE]:
        h=hex(a);d=plan['procedures'][h];r=keyed(seed,h);expected=hashlib.sha256();hs={k:hashlib.sha256()for k in cpus}
        stats=Counter();bad=0;size=SIZE.get(a,108)
        if a!=FALSE:check(size==d['details']['extent'],'unrelated size')
        for j in range(n):
            p=DATA+0x1000+4*(j%27);b=r.randbytes(size+32)
            flags=j if j<256 else r.getrandbits(32)
            is_release=a!=FALSE;will_free=is_release and bool(flags&1)
            ev=[(p,size,sha(b[20:16+size]))]if will_free else []
            post=paint(b,16,TABLE)if is_release else b
            want=encode(post,p if is_release else 0,ev);expected.update(want)
            stats['free' if will_free else 'keep'if is_release else'false']+=1
            for m,c in cpus.items():
                c.state=p if is_release else None;c.extent=size;c.events.clear();c.outside.clear()
                c.write(p-16,b)
                if m!='R':c.v.mem_write(c.ticket,word(p)+word(size)+word(0))
                val=c.call(a,p,edx=flags^0x5533,args=(flags,)if is_release else (),clobber=j)
                out=bytearray(c.read(p-16,size+32))
                if is_release:
                    check(get(out,16)==c.addr[TABLE],'incorrect base table')
                    put(out,16,TABLE)
                if m!='R':
                    after=word(0 if will_free else p)+word(size)+word(int(will_free))
                    check(c.read(c.ticket,12)==after,'candidate ticket not consumed as expected')
                actual=encode(out,val if is_release else val&255,c.events);hs[m].update(actual)
                if actual!=want or c.outside:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,first=mismatch(want,actual),return_value=val,events=c.events[:],escape=c.outside[:2]))
        blocks={}
        for m,c in cpus.items():
            at=c.addr[FREE]
            if a!=FALSE:
                check(any(p==at for p,w in c.blocks),'release path missing')
                if m=='R':c.blocks={(p,w)for p,w in c.blocks if p!=at}
            allowed=[]if m=='R'or a==FALSE else [(FREE,c.img.procs[at][0][1])]
            body=d['length']if m=='R'else c.img.procs[c.addr[a]][0][1]
            blocks[m]=c.seen(a,body,allowed)
        obs[h]=dict(cases=n,failures=bad,expected=expected.hexdigest(),hashes={m:q.hexdigest()for m,q in hs.items()},
            paths=stats,models=d['details'].get('models',[]),blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=obs,differences=errors,summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(v['failures']for v in obs.values())))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
