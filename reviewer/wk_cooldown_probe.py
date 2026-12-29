"""Boundary tests for the real cooldown owner, timer, queue and pool. No sound device."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_chargefx_probe import *
COOL=0x544dd0
O=SELF-LOCAL;RANGE=LEVELS-LOCAL+0xa4
STEP_CALL=('step',0x4026c0,SELF+4)
def bind(c):
    connect(c)
    def call(v,p,n,_):
        c.callsites.append(('resource',get(c.read(v.reg_read(SP)+8,4))))
    p=c.addr[CREATE];c.v.hook_add(UC_HOOK_CODE,call,begin=p,end=p)
    def observe(v,k,p,n,value,_):
        c.callsites.append(('store',p-SELF,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,observe,begin=SELF,end=SELF+0x27)
    addr=c.addr[NOTICE]
    def queue(v,k,p,n,value,_):c.callsites.append(('queue',p-addr,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,queue,begin=addr,end=addr+0x22f3)
def sample(seed,j,cycle=False):
    state,gl=base(seed,j);own=state[13];player=state[15];q=state[14];obj=state[0]
    r=keyed(seed,'cooldown/'+str(j))
    bank=(ORIGIN,BANK2)[(j//9)&1]
    scenario=j%9
    mode=(2,2,2,1,1,1,0,-1,3)[scenario]
    deadline=(1,-5,0,2,99,600)[(j//9)%6];current=deadline+(0,-1,1)[j%3]
    code=0x8d320005
    issued=(0,code,code^0x10000)[scenario-3 if 3<=scenario<6 else j%3]
    flags=(r.getrandbits(31)<<1)|((j//9)&1)
    value=(-2147483648,-1,0,1,42,59999,60000,60001,2147483647)[(j//9)%9]
    slot=(0,1,2,MASK)[(j//9)%4]
    speed_bits=(fbits(.99)-1,fbits(.99),fbits(.99)+1,fbits(1.01)-1,fbits(1.01),fbits(1.01)+1,
        fbits(1.),fbits(0.),fbits(.25),fbits(-.5),fbits(1.5))[(j//9)%11]
    shape=(j//9)%5
    side=(0,-1,1,0,2,0)[(j//9)%6]
    if cycle:
        mode=2;current=deadline;value=(1,234,59999,60001)[j%4];issued=0;shape=(0,1,4)[j%3];side=j&1
    for off,x0 in ((0,mode),(4,current-1),(8,current),(12,fbits(current+(0.,.25,.75)[(j//9)%3])),
        (16,slot),(20,flags),(24,deadline),(28,issued),(32,side),(36,CTX)):
        put(own,O+off,x0)
    for p,val in ((CTX+4,PLAYER),(CTX+40,ALERT),(CTX+44,LEVELS),(ALERT+16,bank)):put(own,p-LOCAL,val)
    put(own,RANGE,value);put(state[6],0,speed_bits)
    for k in range(3):put(player,0x68c+4*k,(0,0x80000000,fbits(r.uniform(-420.,420.)),1)[(j+k)%4])
    put(obj,mark(5)+0x4d8,code);obj[mark(5)+0x644]=1
    put(obj,mark(5)+0x540,0)
    for k in range(12):
        i=28+520*k;put(q,i,MASK);put(q,i+4,0)
    if shape in (1,2):put(q,28,59);put(q,32,58+shape)
    if shape in (3,4):
        for k in range(12 if shape==3 else 3):
            i=28+520*k;put(q,i,k+1);put(q,i+4,2)
    return tuple(map(bytes,state)),gl
def advance(c,state,g,j):
    start_frame(c,state,g)
    return perform(c,dict(addr=COOL,ecx=SELF,args=(),limit=450000,clobber=j),None)
def schedule(q,pan):
    for k in range(12):
        i=28+520*k;tag=signed(get(q,i));n=get(q,i+4)
        if tag<0:
            put(q,i,59);put(q,i+4,1);put(q,i+8,pan)
            put(q,0x1a88+24*59,100);return 'fresh' if k==0 else 'later'
        if tag==59:
            if n>59:return 'at_limit'
            put(q,i+8+4*n,pan);put(q,i+4,n+1);return 'append'
    return 'no_row'
def verify(before,z,stats):
    before=tuple(before)
    out,events,_=z;want=bytearray(before[13]);q=bytearray(before[14]);pool=bytearray(before[0])
    def rd(p):return get(want,O+p)
    def putv(p,x):put(want,O+p,x)
    mode=signed(rd(0));counter=signed(rd(8));deadline=signed(rd(24));handle=rd(28);flags=rd(20)
    calls=[e for e in events if e[0]!='store']
    check(out[15]==before[15] and out[6:9]==before[6:9] and out[10:13]==before[10:13],'non-owner data')
    if mode==2 and counter>=deadline:
        stats['at' if counter==deadline else 'past']+=1
        stats['flag'+str(flags&1)]+=1
        value=signed(get(want,RANGE));bounded=min(60000,max(0,value))
        stats['below'if value<0 else 'above'if value>60000 else 'inside']+=1
        if value in (0,60000):stats['limit'+str(value)]+=1
        put(want,RANGE,bounded);putv(0,1);putv(24,deadline+bounded)
        if not flags&1:putv(16,0);putv(20,flags|1)
        putv(4,-1);putv(8,0);putv(12,0)
        check(not calls and out[:13]==before[:13],'deadline exit must not tick')
    else:
        check(calls[-1]==STEP_CALL and calls.count(STEP_CALL)==1,'clock not last')
        if mode==2:stats['early']+=1
        speed=single(get(before[6]));normal=f(.99)<speed<f(1.01)
        stats['unit'if normal else 'fraction']+=1
        stats['speed_'+hex(get(before[6]))]+=1
        now=f(single(rd(12))+(1. if normal else speed))
        putv(4,counter);putv(8,counter+1 if normal else int(now));putv(12,fbits(now))
        if rd(16):putv(16,0)
        xyz=before[15][0x68c:0x698]
        if mode==1 and handle==0:
            seq=((get(before[2])+1)&65535)or 1
            handle=seq<<16|4;putv(28,handle)
            check(get(out[2])==seq and get(out[1],4)==ptr(6)+0x634 and get(out[0],mark(4)+0x4d8)==handle and out[0][mark(4)+0x644],'real allocation')
            bank=get(want,ALERT-LOCAL+16);pan=-520 if rd(32)==0 else 520
            case=schedule(q,pan);stats[case]+=1;stats['left'if pan<0 else 'right']+=1
            changes=[e for e in calls if e[0]=='queue']
            expected_n={'fresh':4,'later':4,'at_limit':0,'no_row':0,'append':2}[case]
            check(len(changes)==expected_n,'notice store count '+str((case,changes)))
            check([e for e in calls if e[0]in ('create','resource','notice','lookup')]==[
                 ('create',bank,1,PLAYER+0x68c,0,MASK,0),('resource',CTX),('notice',59,pan&MASK),('lookup',POOL,handle)],'call chronology')
            check(out[0][mark(4)+0x614:mark(4)+0x620]==xyz,'position')
            for i,b in [(3,ORIGIN),(9,BANK2)]:
                check(get(out[i],0x238)==(get(before[i],0x238)+int(bank==b))&MASK,'issued')
            for index,stream in [(4,3),(5,4)]:
                raw=bytearray(before[index])
                for _ in range(calls.count(('next',stream))):
                    x=get(raw,4)*48271%2147483647
                    put(raw,4,x);put(raw,20,x)
                check(out[index]==raw,'stream state')
            stats['created']+=1
        else:
            if mode==1:
                check(calls==[('lookup',POOL,handle),STEP_CALL],'existing reference')
                k=handle&65535
                if pool[mark(k)+0x644] and get(pool,mark(k)+0x4d8)==handle:
                    pool[mark(k)+0x614:mark(k)+0x620]=xyz;stats['tracked']+=1
                else:stats['stale']+=1
            else:check(calls==[STEP_CALL],'unrelated action')
            check(out[0]==pool and out[1:13]==before[1:13],'pool drift')
    check(out[13]==want and out[14]==q,'timer or queue difference '+str((mismatch(want,out[13]),mismatch(q,out[14]))))
def direct(seed,n):
    plan,cs=start()
    label=hex(COOL);stats=Counter();bad={}
    sizes={m:load('retail' if m=='R' else m)['observed'][hex(c.addr[COOL])]['n']for m,c in cs.items()}
    hashes={m:hashlib.sha256()for m in cs}
    for m,c in cs.items():
        bind(c);point=c.addr[COOL]
        c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=point,end=point+sizes[m]-1)
    for j in range(n):
        s,g=sample(seed,j)
        for m,c in cs.items():
            got=advance(c,s,g,j)
            if m=='R':ref=got;verify(s,got,stats)
            elif got!=ref:
                x=bad.setdefault(label,{}).setdefault(m,dict(n=0,first=dict(index=j,diff=reason(ref,got))))
                x['n']+=1
            hashes[m].update(trace_hash(got))
    blocks={m:c.seen(COOL,sizes[m])for m,c in cs.items()}
    r=dict(cases=n,failures=len(bad),paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
       models=['thread identity and SRW lock boundary'],expected=hashes['R'].hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()})
    return dict(observations={label:r},differences=bad,summary=dict(cases=n,roots=1,invocations=3*n,failures=len(bad)))
def history(seed,n):
    _,cs=start();sums=Counter();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():bind(c)
    for j in range(n):
        initial,g=sample(seed,j,True)
        for m,c in cs.items():
            def run(st,verify_ref=True):
                outcome=advance(c,st,g,j)
                if m=='R'and verify_ref:verify(st,outcome,Counter())
                return outcome
            start_frame(c,initial,g)
            saved=tuple(c.read(p,l)for p,l in c.regions)
            transition=run(saved);middle=transition[0];creation=run(middle)
            def move(result):
                later=list(result[0]);later[15]=paint(later[15],0x68c,fbits(144.5+j))
                return run(later)
            follow=move(creation)
            check(follow[0][0][mark(4)+0x614:mark(4)+0x618]==word(fbits(144.5+j)),'moving effect')
            x=list(saved);x[13]=paint(x[13],O+8,get(x[13],O+24)-1)
            wrong=run(x)
            check(wrong[0][13]!=middle[13] and get(wrong[0][13],O)==2,'premature deadline')
            restored=run(saved);again=run(restored[0]);moved=move(again)
            check((transition,creation,follow)==(restored,again,moved),'restore at entry')
            sums['corrected']+=1
            check(run(middle)==creation,'middle restore')
            sums['midpoint']+=1
            stale=list(saved);stale[13]=paint(stale[13],O+24,get(middle[13],O+24))
            check(get(run(stale)[0][13],O)==2,'deadline must be restored')
            sums['omitted_deadline']+=1
            for index,k in ((2,'generation'),(14,'queue')):
                stale=list(middle);stale[index]=creation[0][index]
                altered=run(stale)
                check(altered!=creation,'missing '+k)
                if index==14:
                    check([e for e in altered[1]if e[0]=='queue']!=[e for e in creation[1]if e[0]=='queue'],'queue writes not detected')
                    if altered[0][14]==creation[0][14]:
                        check(get(creation[0][14],32)==60,'unexpected stable queue');sums['same_full_queue']+=1
                else:check(altered[0][index]!=creation[0][index],'generation unchanged')
                sums['omitted_'+k]+=1
            for z in (restored,again,moved,wrong):hashes[m].update(trace_hash(z))
    return dict(expected=hashes['R'].hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},history=sums,differences={},
       summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cs.values()),failures=0),additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
