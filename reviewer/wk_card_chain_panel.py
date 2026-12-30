"""One real five-animation update. No thread, lock, allocator or method replacement.
Scripts terminate, stop or are already inactive. Inputs cover all 16 corner masks."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE

PANEL_STEP=0x4db750
STEP_VM=0x4bd660
SPEED=0x5c6418
SLOTS=0x596da0
ANIMATION=0x5d19bc
STORE=DATA+0x7000
TABLE=STORE+0x64c0780
OWNER=STORE
PANEL=STORE+0x800
BANK=STORE+0x2800
SCRIPTS=STORE+0x2b00
CODE=STORE+0x2c00
SIZE=0x2d00
WIDTH=0x634
FRAME=PANEL-STORE+0x1f08
ACTIVE=FRAME+4
def setup_panel(c):
    v=c.v
    v.hook_del(c.hook)
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(0,word(MASK))
    v.mem_map(TABLE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(c.addr[ANIMATION],word(STORE))
    v.mem_protect(c.addr[SPEED]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    check(get(c.read(c.addr[SLOTS],4))==c.addr[SPEED],'clock slot')
    if c.mode=='R':check(get(c.read(0x596454,4))==PANEL_STEP,'original callback registry')
    c.trace=[];c.stray=[];c.seh=[]
    def watch(vm,ty,p,n,value,u):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:
            c.seh.append(value&MASK);return
        if p==c.addr[SPEED]and n==4:c.trace.append(('speed',value&MASK));return
        if PANEL<=p and p+n<=PANEL+0x1f10:return
        c.stray.append((hex(p),n))
    def call(vm,p,n,u):c.trace.append(('advance',vm.reg_read(CX)))
    v.hook_add(UC_HOOK_MEM_WRITE,watch)
    p=c.addr[STEP_VM];v.hook_add(UC_HOOK_CODE,call,begin=p,end=p)
    p=c.addr[PANEL_STEP]
    c.n=128 if c.mode=='R'else c.img.procs[p][0][1]
    v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
def initial(seed,j):
    r=keyed(seed,'panel/'+str(j))
    snapshot=bytearray(r.randbytes(SIZE))
    put(snapshot,OWNER-STORE+0x570,PANEL)
    put(snapshot,OWNER-STORE+0x574,0x1f10)
    put(snapshot,BANK-STORE+0x224,SCRIPTS)
    speed=(0.,0.5,1.,1.5,2.)[j%5]
    mask=j%16
    status=(0,1,1,0,1,2)[(j//16)%6]
    frame=(0,58,59,60,70,-1)[(j//8)%6]
    put(snapshot,FRAME,frame);put(snapshot,ACTIVE,status)
    for i in range(5):
        off=PANEL-STORE+i*WIDTH;script=(3+i if i<4 else 11)
        snapshot[off:off+WIDTH]=bytes(WIDTH)
        put(snapshot,off+0x28,script);snapshot[off+0x4b4]=1
        put(snapshot,off+0x4bc,16 if r.randrange(4)==0 else 0)
        now=r.randrange(1,500)
        put(snapshot,off+0x4f8,now);put(snapshot,off+0x4fc,fbits(now))
        done=bool(mask&(1<<i)) if i<4 else j%2==1
        op=(1 if j%3 else -1)if done else 2
        if not done and (j+i)%4==0:put(snapshot,off+0x2c,-1)
        put(snapshot,SCRIPTS-STORE+4*script,CODE+16*i)
        struct.pack_into('<hHhHhHhH',snapshot,CODE-STORE+16*i,op,8,0,0,-1,8,0,0)
    return bytes(snapshot),fbits(speed)
def expected(before,rate):
    out=bytearray(before);trace=[];done=0
    for i in range(5):
        if i==4 and done==4:break
        p=PANEL+i*WIDTH;off=p-STORE
        trace.append(('advance',p))
        timing=single(rate)
        if get(out,off+0x4bc)&16:
            timing=1.;trace.append(('speed',fbits(timing)))
        if signed(get(out,off+0x2c))>=0:
            t=off+0x4f4;now=get(out,t+4)
            put(out,t,now);put(out,t+4,int(now+timing));put(out,t+8,fbits(now+timing))
            op=struct.unpack_from('<h',out,CODE-STORE+i*16)[0]
            put(out,off+0x2c,-1)
            if op in (1,-1):
                out[off+0x4b4]=0
                if i<4:done+=1
        trace.append(('speed',rate))
    if done<4:put(out,FRAME,get(out,FRAME)+1)
    result=int(done==4 or (bool(get(out,ACTIVE)) and signed(get(out,FRAME))>=60))
    return bytes(out),trace,result
def invoke(c,before,rate,j):
    c.write(STORE,before);c.v.mem_write(TABLE,word(BANK));c.v.mem_write(c.addr[SPEED],word(rate))
    c.trace.clear();c.stray.clear();c.seh.clear()
    result=c.call(PANEL_STEP,args=(OWNER,),pop=0,clobber=j,limit=150000)
    check(len(c.seh)%2==0 and all(STACK-65536<=a<STACK and b==MASK for a,b in zip(c.seh[::2],c.seh[1::2])),'unpaired FS registration '+str(c.seh))
    check(not c.stray and get(c.read(0,4))==MASK and c.read(TABLE,4)==word(BANK),'stray write '+str((c.mode,c.stray[:5],get(c.read(0,4)),get(c.read(TABLE,4))))) 
    check(c.read(c.addr[SPEED],4)==word(rate),'unrestored speed')
    return c.read(STORE,SIZE),c.trace[:],result
def digest(data):
    return hashlib.sha256(data[0]+repr(data[1:]).encode()).digest()
def direct(seed,n):
    plan,cpu=start()
    for c in cpu.values():setup_panel(c)
    h=hex(PANEL_STEP);stats=Counter();wanted=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpu};diffs={};bad=0
    for j in range(n):
        before,rate=initial(seed,j)
        goal=expected(before,rate)
        wanted.update(digest(goal))
        stats['mask_'+str(j%16)]+=1
        stats['early' if j%16==15 else 'center']+=1
        stats['finish'if goal[2]else'continue']+=1
        if j%16!=15:
            stats['active'if get(before,ACTIVE)else'inactive']+=1
            if get(before,ACTIVE) and get(before,FRAME)==59:stats['threshold']+=1
        for m,c in cpu.items():
            got=invoke(c,before,rate,j)
            hashes[m].update(digest(got))
            if got!=goal:
                bad+=1
                d=diffs.setdefault(h,{}).setdefault(m,dict(case=j,n=0,first=mismatch(goal[0],got[0]),returns=[goal[2],got[2]],trace_expected=goal[1],trace_actual=got[1]))
                d['n']+=1
    blocks={m:c.seen(PANEL_STEP,c.n)for m,c in cpu.items()}
    obs=dict(cases=n,failures=bad,paths=stats,blocks=blocks,models=[],expected=wanted.hexdigest(),
             hashes={m:v.hexdigest()for m,v in hashes.items()},same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cpu.values()),failures=bad),differences=diffs,observations={h:obs})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
