"""Construct in each image and continue through its own live virtual table.
No execution address is redirected on the way from 4FA360 into the stage.
The actor at slot 9 executes the original list test. Slots 5 and 7 record calls."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_story_initializers_probe import *
import wk_story_actions_probe as actions
AI,METER,ROLE,MATCH,GATE,OTHER=(actions.AI,actions.METER,actions.ROLE,actions.MATCH,actions.GATE,actions.OTHER)
ADVANCE,ELAPSED,DIFFICULTY,GAIN=actions.ADVANCE,actions.ELAPSED,actions.DIFFICULTY,actions.GAIN
EXTRA,SELECT,NOTIFY=actions.EXTRA,actions.SELECT,actions.NOTIFY
POST5,POST7,CHECK=actions.POST5,actions.POST7,actions.CHECK
ENTRY,RESUME=actions.ENTRY,actions.RESUME
rd=actions.rd
def arm(c,plan,ref):
    verify_layout(c,plan)
    v=c.v;c.rank=c.addr[RANK];c.visits=Counter()
    if c.mode!='R':
        for page,code in [(0x4fa000,True),(0x50d000,True),(0x5a9000,False),(0x5d1000,False)]:
            v.mem_map(page,4096,UC_PROT_READ|(UC_PROT_EXEC if code else 0));v.mem_write(page,ref.read(page,4096))
    v.mem_protect(c.rank&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    for addr,val in ((actions.WORLD,MATCH),(actions.LEFT,GATE),(actions.RIGHT,OTHER),(PROFILE,STATS),(actions.SOURCE,METER)):
        v.mem_write(c.addr[addr],word(val))
    for addr,val in ((actions.LEFT,GATE),(actions.RIGHT,OTHER)):v.mem_write(addr,word(val))
    def record(v,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(n==4 and (P<=p<=P+SIZE-4 or p==c.rank),'unexpected write')
        if p==STORY:
            check(val==c.addr[c.expected_table],'actual constructor table')
            val=c.expected_table
        c.log.append(('write',RANK if p==c.rank else p,val&MASK))
    v.hook_add(UC_HOOK_MEM_WRITE,record)
    def event(v,p,n,a):
        sp=v.reg_read(SP);who=v.reg_read(CX)
        if a==RESUME:
            v.emu_stop();return
        c.visits[hex(a)]+=1
        if a in BUILDERS:
            check(who==STORY,'bad construction target')
        elif a in STAGES:
            check(a==STAGES[c.index] and who==STORY and rd(c,STORY)==c.addr[TABLES[c.index]] and
                  p==c.addr[a]==rd(c,rd(c,STORY)+4) and rd(c,sp)==RESUME and sp==c.before_sp-4,'not a live dispatch')
        elif a in (ADVANCE,ELAPSED,DIFFICULTY,GAIN):
            check(who=={GAIN:STATS,DIFFICULTY:c.addr[actions.PROGRESS]}.get(a,STORY),'helper receiver')
            c.log.append(('helper',a,rd(c,sp+4)if a==GAIN else None))
        elif a in (EXTRA,SELECT,NOTIFY):
            check(who==METER,'request receiver')
            c.log.append(('request',a,rd(c,sp+4)if a!=EXTRA else None))
        else:
            slot={POST5:5,POST7:7,CHECK:9}[a]
            check(who==ROLE and rd(c,rd(c,ROLE)+4*slot)==p,'bad actor method')
            if a==CHECK:
                c.log.append(('clearance',who));return
            args=(rd(c,sp+4),)if slot==7 else ()
            values=tuple(rd(c,k)for k in (STATS+0x38,STATS+0x4c,STATS+0x50,GATE+0x44))
            c.log.append(('action',slot,args,values));pc=rd(c,sp)
            check(any(c.addr[k]<=pc<c.addr[k]+plan['procedures'][hex(k)]['length']for k in (EXTRA,SELECT,NOTIFY)),'producer address')
            v.reg_write(AX,c.reply);v.reg_write(CX,0xf104);v.reg_write(DX,0xabc24)
            v.reg_write(SP,sp+4+4*len(args));v.reg_write(IP,pc)
    for a in (*BUILDERS,*STAGES,ADVANCE,ELAPSED,DIFFICULTY,GAIN,EXTRA,SELECT,NOTIFY,POST5,POST7,CHECK,RESUME):
        p=c.addr.get(a,a);v.hook_add(UC_HOOK_CODE,event,a,begin=p,end=p)
def command(c,i,frame,busy):
    c.write(STORY+8,word(frame));c.write(GATE+0x54,word(busy));c.log=[]
    v=c.v;c.calls+=1;sp=STACK-256-4*(c.calls%31);c.before_sp=sp
    v.mem_write(sp-256,bytes([0x42+(c.calls%43)])*256+word(STOP))
    for reg,z in ((x.UC_X86_REG_ESI,AI),(x.UC_X86_REG_EDI,0xc5da047b),(x.UC_X86_REG_EBX,0xe5347516),
                  (x.UC_X86_REG_EBP,sp+64),(AX,0xffe32200),(CX,0),(DX,0),(SP,sp),(x.UC_X86_REG_EFLAGS,2)):
        v.reg_write(reg,z)
    saved=[v.reg_read(q)for q in SAVED]
    v.emu_start(ENTRY,STOP,count=5000)
    check(v.reg_read(IP)==RESUME and v.reg_read(SP)==sp and rd(c,sp)==STOP and
          [v.reg_read(q)for q in SAVED]==saved,'actual caller returned elsewhere')
    b,rank=canonical(c,i)
    return b,rank,c.log
def timeline(seed,i,j):
    b,_,reply=actions.sample(seed,j%4,i)
    initial=bytearray(b);src,rank,_=fixture(seed,i,j)
    for field,length in ((STORY,12),(STATS+0x98,4)):
        initial[field-P:field-P+length]=src[field-P:field-P+length]
    state=(bytes(initial),rank,reply)
    first,_=expected(i,state)
    raw,level,_=first;steps=[]
    for phase,limit in enumerate(actions.LIMITS[i]):
        commands=[(limit-1,0)]
        if phase in actions.CLEAR[i]:commands.append((limit,1))
        commands.append((limit,0))
        for frame,busy in commands:
            b=paint(paint(raw,STORY+8-P,frame),GATE+0x54-P,busy)
            expect=actions.model(i,(b,level,reply),Counter())
            steps.append((frame,busy,expect))
            raw,level,_=expect
        check(get(raw,STORY+4-P)==phase+1,'model did not advance')
    return state,first,steps
def history(seed,n):
    p,cs=start();counts=Counter();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():arm(c,p,cs['R'].img)
    for i in range(6):
        for j in range(n):
            state,first,steps=timeline(seed,i,j)
            for m,c in cs.items():
                c.index=i
                actual,returned=build(c,i,state,j)
                check(actual==first and returned==STORY,'constructor state')
                start_state=actions.snapshot(c);mid=len(steps)//2
                def play(index):
                    frame,busy,goal=steps[index]
                    got=command(c,i,frame,busy)
                    check(got==goal,f'live mismatch {m} {i} {j} {index} '+str(actions.error(goal,got))[:154])
                    return actions.digest(got)
                digests=[]
                for k in range(len(steps)):
                    if k==mid:middle=actions.snapshot(c)
                    digests.append(play(k))
                final=actions.snapshot(c)
                actions.restore(c,middle)
                for k in range(mid,len(steps)):play(k)
                check(actions.snapshot(c)==final,'midpoint trajectory');counts['midpoint']+=1
                actions.restore(c,start_state)
                wrong=command(c,i,actions.LIMITS[i][0],0)
                check(wrong!=steps[0][2],'forecast did not cross threshold')
                forecast=actions.snapshot(c);actions.restore(c,start_state)
                c.write(STORY+4,forecast[0][STORY+4-P:STORY+8-P])
                check(command(c,i,steps[0][0],0)!=steps[0][2],'phase omission');counts['omitted_phase']+=1
                actions.restore(c,start_state)
                check([play(k)for k in range(len(steps))]==digests and actions.snapshot(c)==final,'correction')
                counts['corrected']+=1;hashes[m].update(actions.digest(first)+b''.join(digests))
    digests={m:x.hexdigest()for m,x in hashes.items()};visits={m:dict(c.visits)for m,c in cs.items()}
    check(len(set(digests.values()))==1 and visits['R']==visits['A']==visits['B'],'live divergence')
    return dict(summary=dict(roots=12,cases=6*n,windows=6*n,invocations=sum(c.calls for c in cs.values()),failures=0),
                history=counts,visits=visits,expected=digests['R'],hashes=digests,differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
