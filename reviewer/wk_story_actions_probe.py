"""CPU story action tests with the original six controller tables and live role queries.
The callback for slot 9 scans the actual opposing list. Slots 5 and 7 expose
the request ABI only. Stack arguments, counters and global writes are checked.
The optional caller run begins at the verified 4FA2A0 + C0 dispatch block."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from collections import Counter
STAGES=(0x4f8720,0x4f83e0,0x4f8160,0x4f7e80,0x4f7b90,0x4f77a0)
TABLES=(0x5a84a8,0x5a849c,0x5a8490,0x5a8484,0x5a8478,0x5a846c)
ROLES=(0x5a938c,0x5a9504,0x5a9800)
ADVANCE,ELAPSED,DIFFICULTY,GAIN=0x40e9e0,0x40ea20,0x40e4d0,0x40b2c0
EXTRA,SELECT,NOTIFY=0x50e820,0x50e6e0,0x50e740
POST5,POST7,CHECK=0x50d8a0,0x50d740,0x50d940
RANK,PROGRESS=0x62b250,0x62b0c0
WORLD,LEFT,RIGHT,PROFILE,SOURCE=0x5d1a54,0x5d1a68,0x5d1aa4,0x5d1ac8,0x5d1ad4
ENTRY,RESUME=0x4fa360,0x4fa36c
P=DATA+0x800
SIZE=0x1200
STORY,AI,METER,ROLE=P+0x40,P+0x70,P+0x100,P+0x340
STATS,SIDE,MATCH,GATE,OTHER=P+0x480,P+0x610,P+0x720,P+0x900,P+0x1100
LIMITS=((300,300,400,200),(300,300,500,400),(300,300,500,300,600),
        (300,350,500,300,500,300),(300,300,150,300,300,300,100),(300,200,200,200,200,400,200,300,100))
CLEAR=({2,3},{2,3},{2,4},{2,4,5},{2,3,5,6},{3,4,7,8})
GAINS=({}, {1:1}, {1:1,3:1}, {1:1,3:1}, {2:2,3:1,5:1}, {3:2,4:1,5:1})
FIXED=({2:1},{2:2},{2:2},{2:1,4:3},{1:1,4:4},{1:0,2:2,6:3})
FINAL=((2,3,4,6),(3,4,5,7),(4,5,6,8),(4,5,6,8),(5,6,7,8),(14,15,16,17))
def rd(c,p):return get(c.read(p,4))
def setup(c,plan,original):
    v=c.v;c.hits=Counter();c.stopping=None
    if c.mode!='R':
        for p,exec_ in ((0x4f7000,1),(0x4f8000,1),(0x4fa000,1),(0x50d000,1),(0x5a8000,0),(0x5a9000,0),(0x5d1000,0)):
            v.mem_map(p,4096,UC_PROT_READ|(UC_PROT_EXEC if exec_ else 0));v.mem_write(p,original.read(p,4096))
        def stage_entry(v,p,size,context):
            check(p in STAGES and c.stopping==p,'retail story method reached from compiled code')
            v.emu_stop()
        v.hook_add(UC_HOOK_CODE,stage_entry,begin=0x4f7000,end=0x4f8fff)
        check(all(c.addr[a]!=a and c.img.code(c.addr[a]) for a in STAGES),'unbound controller')
    for a,vt in zip(STAGES,TABLES):
        check(vt+4 in original.reloc and rd(c,vt+4)==a and plan['procedures'][hex(a)]['details']['table']==hex(vt),'story vtable')
    for vt in ROLES:
        for slot,entry in ((5,POST5),(7,POST7),(9,CHECK)):
            check(vt+slot*4 in original.reloc and rd(c,vt+slot*4)==entry,'role vtable')
    c.rank=c.addr[PROGRESS]+0x190
    v.mem_protect(c.rank&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    for h,val in ((WORLD,MATCH),(LEFT,GATE),(RIGHT,OTHER),(PROFILE,STATS),(SOURCE,METER)):
        v.mem_write(c.addr[h],word(val))
    # The unmodified slot 9 body reads the original global side pair.
    for h,val in ((LEFT,GATE),(RIGHT,OTHER)):v.mem_write(h,word(val))
    def record(v,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(n==4 and (P<=p<=P+SIZE-4 or p==c.rank),'unexpected global write '+hex(p))
        c.log.append(('write',RANK if p==c.rank else p,val&MASK))
    v.hook_add(UC_HOOK_MEM_WRITE,record)
    def watch(v,p,n,a):
        if p==c.stopping:
            v.emu_stop();return
        c.hits[hex(a)]+=1
        sp=v.reg_read(SP);receiver=v.reg_read(CX)
        if a in (POST5,POST7,CHECK):
            slot={POST5:5,POST7:7,CHECK:9}[a]
            check(receiver==ROLE and rd(c,rd(c,receiver)+slot*4)==p,'role receiver')
            if a==CHECK:
                c.log.append(('clearance',receiver));return
            args=(rd(c,sp+4),)if slot==7 else ()
            values=tuple(rd(c,k)for k in (STATS+0x38,STATS+0x4c,STATS+0x50,GATE+0x44))
            c.log.append(('action',slot,args,values))
            caller=rd(c,sp)
            check(any(c.addr[x]<=caller<c.addr[x]+plan['procedures'][hex(x)]['length']for x in (EXTRA,SELECT,NOTIFY)),'unexpected slot transfer')
            v.reg_write(AX,c.reply);v.reg_write(CX,0xffe10022);v.reg_write(DX,0xfac96732)
            v.reg_write(SP,sp+4+4*len(args));v.reg_write(IP,caller)
        elif a in (ADVANCE,ELAPSED,DIFFICULTY,GAIN):
            check(receiver=={GAIN:STATS,DIFFICULTY:c.addr[PROGRESS]}.get(a,STORY),'counter receiver')
            c.log.append(('helper',a,rd(c,sp+4)if a==GAIN else None))
        elif a in (EXTRA,SELECT,NOTIFY):
            check(receiver==METER,'incorrect side')
            c.log.append(('request',a,rd(c,sp+4)if a!=EXTRA else None))
        elif a in STAGES:
            check(receiver==STORY and rd(c,rd(c,STORY)+4)==a,'story receiver')
    for a in (POST5,POST7,CHECK,ENTRY,RESUME):c.addr[a]=a
    for a in (POST5,POST7,CHECK,ADVANCE,ELAPSED,DIFFICULTY,GAIN,EXTRA,SELECT,NOTIFY,*STAGES,RESUME):
        p=c.addr[a];v.hook_add(UC_HOOK_CODE,watch,a,begin=p,end=p)
        if a in STAGES and p!=a:
            v.hook_add(UC_HOOK_CODE,watch,a,begin=a,end=a)
def sample(seed,j,i):
    r=keyed(seed,'story|'+str(i)+'|'+str(j));b=bytearray(r.randbytes(SIZE))
    idx=(j//96)%12;phase={9:-1,10:1001,11:1000}.get(idx,idx)
    value=max(0,min(phase,1000));limit=LIMITS[i][value]if value<len(LIMITS[i])else 300
    raw=((-1 if j%2==0 else limit-1),limit,limit+1,10001)[(j//6)%4]
    rank=(0,1,2,3,-1,100000)[j%6];busy=(j//24)%2;paused=(j//48)%2
    def w(p,x):put(b,p-P,x)
    w(STORY,TABLES[i]);w(STORY+4,phase);w(STORY+8,raw);w(AI+0x34,STORY)
    w(METER+0x18,ROLE);w(METER+0x1f8,SIDE);w(SIDE+0x2c,STATS)
    w(ROLE,ROLES[(j//7)%3]);w(ROLE+0xcc,1)
    w(MATCH+0x140,((r.getrandbits(32)&~0x80000)|(paused<<19)))
    b[GATE+0x54-P:GATE+0x94-P]=bytes(64)
    if busy:w(GATE+0x54+4*(j%16),j+1)
    for p in [STATS+0x38,STATS+0x4c,STATS+0x50]:
        w(p,r.choice((0,1,-1,-2,6,7,8,998,999,1000,0x7fffffff,0x80000000,r.getrandbits(32))))
    return bytes(b),rank,r.getrandbits(32)
def model(i,initial,stats):
    raw,rank,reply=initial;b=bytearray(raw);events=[]
    def r(p):return get(b,p-P)
    def w(p,val):
        val&=MASK;put(b,p-P,val);events.append(('write',p,val))
    def norm(p,cap):
        x=min(max(0,signed(r(p))),cap);w(p,x);return x
    def bump(p,n,cap):
        w(p,r(p)+n);norm(p,cap)
    def done():return bytes(b),rank,events
    def post(target,number):
        events.append(('request',target,number))
        bump(STATS+(0x4c if target==EXTRA else 0x50),1,999)
        if target==NOTIFY:
            if r(MATCH+0x140)&0x80000:stats['paused']+=1;return
            w(GATE+0x44,1);stats['signaled']+=1
        values=tuple(r(p)for p in (STATS+0x38,STATS+0x4c,STATS+0x50,GATE+0x44))
        events.append(('action',5 if target==EXTRA else 7,()if target==EXTRA else (number,),values))
    state=norm(STORY+4,1000)
    if state>=len(LIMITS[i]):stats['other']+=1;return done()
    if i>=2:events.append(('helper',ELAPSED,None))
    if norm(STORY+8,10000)<LIMITS[i][state]:stats['early']+=1;return done()
    if state in CLEAR[i]:
        events.append(('clearance',ROLE))
        if any(r(GATE+0x54+4*z)for z in range(16)):stats['busy']+=1;return done()
    stats['armed_'+str(state)]+=1
    if (i,state)==(5,0):w(STORY+8,0)
    events.append(('helper',ADVANCE,None));bump(STORY+4,1,1000)
    if (i,state)!=(5,0):w(STORY+8,0)
    if state in GAINS[i]:
        n=GAINS[i][state]
        if i>=2:events.append(('helper',GAIN,n))
        bump(STATS+0x38,n,7)
    if state==len(LIMITS[i])-1 or (i,state)==(5,7):
        events.append(('helper',DIFFICULTY,None));rank=min(max(rank,0),99999);events.append(('write',RANK,rank))
        if rank>3:stats['outside_table']+=1;return done()
        stats['rank_'+str(rank)]+=1
        if (i,state)==(5,7):post(SELECT,10+rank)
        else:post(NOTIFY,FINAL[i][rank])
    elif state in FIXED[i]:post(SELECT,FIXED[i][state])
    else:post(EXTRA,None)
    return done()
def restore(c,state):
    raw,rank,reply=state;c.write(P,raw);c.v.mem_write(c.rank,word(rank));c.reply=reply
def snapshot(c):return c.read(P,SIZE),signed(rd(c,c.rank)),c.reply
def invoke(c,a,j,caller=False):
    c.log=[];v=c.v
    if caller:
        c.calls+=1
        sp=STACK-256-4*(c.calls%27)
        v.mem_write(sp-512,bytes([0x66^(c.calls&31)])*512+word(STOP))
        for reg,z in ((x.UC_X86_REG_ESI,AI),(x.UC_X86_REG_EDI,0x69425837),(x.UC_X86_REG_EBX,0x61324527),
                      (x.UC_X86_REG_EBP,sp+64),(AX,0xcb800000|j),(CX,0),(DX,0),(SP,sp),(x.UC_X86_REG_EFLAGS,2)):
            v.reg_write(reg,z)
        saved=[v.reg_read(q)for q in SAVED];c.stopping=a
        v.emu_start(ENTRY,STOP,count=12)
        check(v.reg_read(IP)==a and v.reg_read(SP)==sp-4 and v.reg_read(CX)==STORY and
              v.reg_read(AX)==rd(c,STORY) and rd(c,sp-4)==RESUME,'dispatch ABI')
        c.stopping=RESUME
        v.emu_start(c.addr[a],STOP,count=4000)
        check(v.reg_read(IP)==RESUME and v.reg_read(SP)==sp and rd(c,sp)==STOP and
              saved==[v.reg_read(q)for q in SAVED],'caller return')
        c.stopping=None;ax=v.reg_read(AX)
    else:ax=c.call(a,ecx=STORY,clobber=j)
    return (c.read(P,SIZE),signed(rd(c,c.rank)),c.log),ax
def digest(out):
    return hashlib.sha256(out[0]+word(out[1])+repr(out[2]).encode()).digest()
def error(want,got):
    log1,log2=want[2],got[2]
    ix=next((i for i,(x,y)in enumerate(zip(log1,log2))if x!=y),min(len(log1),len(log2)))
    return dict(offset=mismatch(want[0],got[0]),rank=[want[1],got[1]],step=ix,expected=log1[ix:ix+2],got=log2[ix:ix+2])
def direct(seed,n,caller=False):
    p,cs=start();obs={};bad={}
    for c in cs.values():setup(c,p,cs['R'].img)
    for i,a in enumerate(STAGES):
        h=hex(a);row=p['procedures'][h];stats=Counter()
        truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs};fail=0
        for j in range(n):
            state=sample(seed,j,i);want=model(i,state,stats);truth.update(digest(want))
            for m,c in cs.items():
                restore(c,state);got,ax=invoke(c,a,j,caller)
                if m=='R':reference_ax=ax
                hashes[m].update(digest(got))
                if got!=want or ax!=reference_ax:
                    fail+=1;err=bad.setdefault(h,{}).setdefault(m,dict(first=j,delta=error(want,got),count=0,ax=[reference_ax,ax]))
                    err['count']+=1
        blocks={}
        for m,c in cs.items():
            if caller:
                c.blocks.clear()
                continue
            allowed=[(k,p['anchors'][hex(k)]['body']) for k in (ADVANCE,ELAPSED,DIFFICULTY,GAIN)]
            allowed.extend((k,p['procedures'][hex(k)]['length'])for k in (EXTRA,SELECT,NOTIFY))
            allowed.extend([(CHECK,56),(POST5,155),(POST7,191)])
            blocks[m]=c.seen(a,row['length'],allowed)
        obs[h]=dict(cases=n,failures=fail,expected=truth.hexdigest(),hashes={m:z.hexdigest()for m,z in hashes.items()},
                    paths=dict(stats),models=row['details']['models'],blocks=blocks,
                    same_observed_blocks=(not caller and blocks['R']==blocks['A']==blocks['B']))
    visits={m:dict(c.hits)for m,c in cs.items()}
    return dict(observations=obs,differences=bad,visits=visits,summary=dict(roots=6,cases=n*6,
        invocations=sum(c.calls for c in cs.values()),failures=sum(x['failures']for x in obs.values())))
if __name__=='__main__':
    print(json.dumps(direct(sys.argv[1],int(sys.argv[2]),len(sys.argv)>3 and sys.argv[3]=='caller')))
