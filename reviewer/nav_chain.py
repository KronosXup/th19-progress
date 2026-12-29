"""Execute selection then the corresponding control callback on the same state.
Only the callback pair is used. No simulation of the unrecovered middle method."""
import sys
sys.path[:0]=['/judge','/libpy']
from nav_probe import *
from unicorn import UC_HOOK_CODE
DECIDE=0x4f8dd0
ROWS_TABLE=((0x5a8430,WEIGHTED,0x4f8c50),(0x5a8444,STANDARD,0x4f8d10),(0x5a8458,STANDARD,0x4f8ea0))
P=POSITION-0x28
START=SECOND-32
def expected_step(stack,records,blocks,receiver,entry):
    state=bytearray(stack);trace=[]
    if not receiver:return bytes(stack),trace
    i=receiver-START
    check((i-32)%60==0 and 32<=i<32+60*get(stack,0x34),'invalid selected entry')
    x=single(get(stack,0x28));y=single(get(stack,0x2c));px=single(get(records,i));py=single(get(records,i+4))
    enemy_addr=get(records,i+52)
    flags=get(blocks[(enemy_addr-ENEMIES)//STRIDE],16)
    focused=bool(flags&0x700000 and not flags&0x80000)
    if f(px-64)<x<f(px+64):put(state,0x58,1)
    if focused:
        put(state,0x5c,1);put(state,0x44,20);put(state,0x48,get(stack,0x48)+1)
    if focused and y>128.:
        if entry==0x4f8c50:t,h,l=8.,256.,80.
        else:t,h,l=12.,40.,16.
    else:t,h,l=12.,256.,160.
    trace.append((HOST,receiver,fbits(t),fbits(h),fbits(l)))
    prev=get(stack,0x54)
    base=3 if x>f(px+t)else 4 if x<f(px-t)else prev
    up={3:5,4:6};down={3:7,4:8}
    direction=up.get(base,1)if y>f(py+h)else down.get(base,2)if y<f(py+l)else base
    put(state,0x54,direction)
    return bytes(state),trace
def bind(c):
    c.steps=[];c.guard=[]
    def call(v,p,n,arg):
        sp=v.reg_read(SP)
        c.steps.append((v.reg_read(CX),get(c.read(sp+4,4)),v.reg_read(X0+2)&MASK,v.reg_read(X0+3)&MASK,get(c.read(sp+8,4))))
    p=c.addr[DECIDE];c.v.hook_add(UC_HOOK_CODE,call,begin=p,end=p)
    def audit(v,t,p,n,val,arg):
        if p-P not in (0x44,0x48,0x54,0x58,0x5c)or n!=4 or not c.following:c.guard.append((hex(p),n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,audit,begin=OBJECT,end=OBJECT+LARGE-1)
def setup(c,rec,stack,blocks):
    c.v.mem_write(START,rec);c.v.mem_write(P,stack)
    for k,data in enumerate(blocks):c.write(address(k)+0x6390,data)
    c.valid_writes={address(k)+0x63ac for k in range(CAP)}
def capture(c,rec):
    return (c.read(START,len(rec)),c.read(P,0x80),[c.read(address(k)+0x6390,64)for k in range(CAP)])
def one(c,j,a,callback,rec):
    c.trace.clear();c.steps.clear();c.following=False
    q=c.call(a,ecx=HOST,clobber=j)
    if q:
        check(q-SECOND in range(0,CAP*60,60),'outside selected record')
        c.following=True;check(c.call(callback,ecx=HOST,args=(q,),clobber=j)==0,'callback result')
    result=capture(c,rec)
    check(not c.guard and not c.outside and result[0]==rec,'unauthorized mutation')
    return (q,result[1],b''.join(result[2]),tuple(c.trace),tuple(c.steps))
def run(seed,n):
    plan,cpus=start();stats=Counter()
    for c in cpus.values():init(c,plan);bind(c)
    # R is used only to certify how the selector and downstream handler are paired, before any input is run.
    r=cpus['R']
    for table,sel,cb in ROWS_TABLE:
        check(get(r.read(table,4))==sel and get(r.read(table+8,4))==cb and table in r.img.reloc and table+8 in r.img.reloc,'different dispatch order')
    rng=keyed(seed,'control-chain')
    d={m:hashlib.sha256()for m in cpus};expect=hashlib.sha256();errors={}
    for j in range(n):
        t,a,entry=ROWS_TABLE[j%3]
        rec,stack,blocks,after,selected,expected,paths=frame(rng,a,j);stats.update(paths)
        stack=paint(stack,0x54,j%9)
        out,steps=expected_step(stack,rec,blocks,selected,entry)
        data=(selected,out,after,tuple(expected),tuple(steps))
        expect.update(repr(data).encode())
        if selected:stats['callback_'+hex(entry)]+=1
        else:stats['skipped']+=1
        for name,c in cpus.items():
            setup(c,rec,stack,blocks);savepoint=capture(c,rec)
            # A changed first-frame position and the mutating delay field give the speculative step side effects.
            c.v.mem_write(POSITION,word(fbits(single(get(stack,0x28))+float(j%53+1))))
            prediction=one(c,j,a,entry,rec)
            if prediction[0]!=selected:stats['prediction_changed']+=1
            setup(c,*savepoint)
            observed=one(c,j,a,entry,rec);d[name].update(repr(observed).encode())
            if observed!=data:errors.setdefault(name,dict(case=j,fields=[k for k in range(len(data))if data[k]!=observed[k]]))
            if expected:
                # Deliberately do not restore one changed field. Its value or the store sequence must expose the error.
                stale=c.read(expected[0][1],4)
                setup(c,*savepoint);c.write(expected[0][1],stale)
                bad=one(c,j,a,entry,rec)
                if bad==data:errors.setdefault(name,dict(case=j,cause='pause loss not observed'))
                else:stats['missed_delay_detected']+=1
    if n>=300:check(all(stats['callback_'+hex(e)]>0 for _,_,e in ROWS_TABLE)and stats['missed_delay_detected']and stats['prediction_changed'],'insufficient linked coverage')
    return dict(summary=dict(roots=5,windows=n,cases=n,invocations=sum(q.calls for q in cpus.values()),failures=len(errors),additional_credit=0),
        paths=stats,hashes={m:v.hexdigest() for m,v in d.items()},expected=expect.hexdigest(),differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
