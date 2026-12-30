"""Validate the slot-10 tail transfer up to the actual virtual entry. No generation result is supplied."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
SUBMIT=0x40f090
TABLES=((0x5a906c,0x41d530),(0x5a967c,0x42a7b0),(0x5a9448,0x425870))
METER=DATA+0x100;SPAWNER=DATA+0x4c0;REQUEST=DATA+0x900;TABLE=DATA+0x1000
def setup_transfer(c,retail):
    c.events=[]
    for t,slot in TABLES:
        check(t+40 in retail.reloc and retail.ptr(t+40)==slot,'missing real slot')
        if c.mode!='R':
            p=slot&~4095
            check(p<c.img.base or p>=c.img.base+len(c.img.data),'target overlaps candidate')
            c.v.mem_map(p,4096,UC_PROT_READ|UC_PROT_EXEC)
            c.v.mem_write(p,retail.read(p,4096))
    def guard(v,kind,p,n,k,u):
        if not (STACK-65536<=p and p+n<=STACK):c.events.append((p,n,k))
    c.v.hook_add(UC_HOOK_MEM_WRITE,guard)
def fixture(retail,seed,j):
    r=keyed(seed,'slot10-forward-'+str(j));t,slot=TABLES[j%3]
    data=bytearray(r.randbytes(0x1300));s=SPAWNER+32*(j%4)
    req=REQUEST+4*(j%16)
    put(data,METER+24-DATA,s);put(data,s-DATA,TABLE)
    data[TABLE-DATA:TABLE-DATA+48]=retail.read(t,48)
    return bytes(data),s,req,slot
def transfer(c,inputs,j):
    data,receiver,req,slot=inputs
    c.events.clear();c.write(DATA,data)
    sp=STACK-348-4*(j%19);v=c.v
    stack=word(STOP)+word(req)+word(0x33110055)
    v.mem_write(sp-80,bytes(80)+stack)
    saved=[(0x3400041*i+0xff3771*j)&MASK for i in range(4)]
    for reg,val in [*zip(SAVED,saved),(SP,sp),(CX,METER),(AX,0),(DX,j),(x.UC_X86_REG_EFLAGS,2)]:v.reg_write(reg,val)
    v.emu_start(c.addr[SUBMIT],slot,count=12);c.calls+=1
    check(v.reg_read(IP)==slot and v.reg_read(SP)==sp and v.reg_read(CX)==receiver and not c.events and
          c.read(sp,len(stack))==stack and [v.reg_read(k)for k in SAVED]==saved,'incorrect tail transfer')
    check(c.read(DATA,len(data))==data and v.reg_read(AX)==TABLE,'unexpected mutation')
    return word(slot)+word(receiver)+stack+c.read(req,84)
def direct(seed,n):
    plan,cs=start();dig={m:hashlib.sha256()for m in cs};h=hex(SUBMIT)
    for c in cs.values():setup_transfer(c,cs['R'].img)
    paths=collections.Counter()
    for j in range(n):
        test=fixture(cs['R'].img,seed,j)
        paths[hex(test[-1])]+=1
        for m,c in cs.items():
            v=transfer(c,test,j)
            if m=='R':ref=v
            check(v==ref,'tail transfer divergence')
            dig[m].update(v)
    hashes={m:v.hexdigest()for m,v in dig.items()}
    blocks={m:c.seen(SUBMIT,12)for m,c in cs.items()}
    result=dict(paths=paths,cases=n,failures=0,models=plan['procedures'][h]['details']['models'],blocks=blocks,
          same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],hashes=hashes,expected=hashes['R'])
    return dict(observations={h:result},summary=dict(cases=n,roots=1,invocations=3*n,failures=0),differences={})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
