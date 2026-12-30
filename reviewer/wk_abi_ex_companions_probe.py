"""Use existing real charge, task and shot implementations. Observe generation requests at
slot 10, child and shot callbacks at their ABI, and the original OS services at the lock boundary."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_abi_exwave_probe import *
import wk_abi_exwave_probe as prior
ORIN=0x41d1b0
PL15=0x42a3b0
RIVAL=BASE+0x1800
WAVE_TABLE={ORIN:(0x5a906c,0x41d530,0x59e720),PL15:(0x5a967c,0x42a7b0,0x59f9e0)}
def roots(plan):
    found=tuple(a for a in WAVE_TABLE if hex(a) in plan['procedures'])
    check(found and ORIN in found,'Owning wave absent')
    return found

def arm(c,plan):
    configure(c,plan)
    for a in roots(plan):
        table,producer,price=WAVE_TABLE[a]
        check(plan['procedures'][hex(a)]['details']['table']==hex(table),'unbound role table')
        check(c.read(c.addr[price],16)==struct.pack('<4i',100,90,90,80),'price sequence')
        if c.mode=='R':
            check(all(table+i in c.img.reloc for i in (40,44)) and rd(c,table+40)==producer and rd(c,table+44)==a,'role slots')
        if a==PL15:
            check(c.addr[0x5d1aa0]==c.addr[SIDES]+64,'opposing side mapping')

def make(seed,j,a):
    s,params=fixture(seed,j,a)
    b=bytearray(s[0])
    def w(k,x):set4(b,k,x)
    r=keyed(seed,hex(a)+'|orbit|'+str(j))
    boost=(j//4 + j//11)&1
    w(ROLE+0xdc,boost if a==PL15 else r.getrandbits(32))
    w(ROLE+0xe0,r.randrange(25));w(ROLE+0xe4,r.randrange(25))
    w(ROLE+0xec,r.randrange(31));w(ROLE+0xf0,[1,60,-1][(j//6)%3] if boost else 0)
    w(ROLE+0xf4,fbits(r.uniform(-10,35)));w(ROLE+0xf8,j%8+1);w(ROLE+0xfc,(j//3)&7)
    length=60 if a==PL15 and boost else 10
    stop=10 if a==ORIN else (70 if boost else 15)
    age=(-2,-1,0,1,4,length-2,length-1,length,length+1,stop-1,stop,stop+1,stop+2)[j%13]
    w(ROLE+0x88,age-1);w(ROLE+0x8c,age);w(ROLE+0x90,fbits(age+(.25 if j%3==0 else 0.)))
    group=(0,1,3,7,9,10,11,14)[j%8]
    w(ROLE+0xd8,group)
    if a==ORIN and boost:group+=1
    selected=group+5 if load4(b,PLAYER+0x2070) and group<10 else group
    for i in range(16):
        w(BANK+0xf0+4*i,RULES if i==selected else RULES+0x300)
        w(OTHER+0xf0+4*i,SPECS)
    b[RULES+0x300-BASE]=255
    pos=(r.choice([-172.,-150.,0.,150.,171.]),r.choice([-3.,0.,200.,420.,448.,476.]),r.uniform(-4,5))
    for i,n in enumerate(pos):w(RIVAL+0x68c+i*4,fbits(n))
    return (bytes(b),*s[1:]),params

def load_case(c,s):
    restore(c,s)
    side=load4(s[0],ROLE+0xcc)
    c.v.mem_write(c.addr[SIDES]+(1-side)*60+4,word(RIVAL))

def estimate(state,a,flags):
    raw,source,difficulty,speed,used=state
    b=bytearray(raw);rng=bytearray(source);events=[]
    def read(k):return load4(b,k)
    def si(k):return signed(read(k))
    def w(k,v):set4(b,k,v)
    def draw():
        x=get(rng,4);m=get(rng,16)
        events.extend([('draw',x),('lock',LOCKS[1]),('unlock',LOCKS[1])])
        x=(x*48271)%2147483647
        put(rng,4,x);put(rng,20,x)
        return fp(x%m),fp(m)
    difficulty=max(0,min(99999,difficulty))
    cost=[100,90,90,80][difficulty]
    while si(METER+28)>=cost:
        w(METER+28,si(METER+28)-cost)
        if si(METER+60)>=si(METER+56):
            flags['cap_debited']+=1
            break
        w(METER+60,si(METER+60)+1)
        x,m=draw();u=fp(fp(x/fp(m/2.-1.))-1.)
        y,m=draw();v=fp(y/fp(m-1.))
        args=bytearray(84);args[:12]=vector(b,METER+0x1d4)
        put(args,60,read(ROLE+0xcc))
        if a==ORIN:
            px,py,pz=fp(fp(264.*u)/2.),fp(v*160.),0.
            put(args,68,1)
            count=ROLE+0xe4
        else:
            rx,ry,rz=struct.unpack('<fff',vector(b,RIVAL+0x68c))
            fx,fy=fp(fp(u*128.)+rx),fp(fp(-v*128.)+ry)
            px,py,pz=min(150.,max(-150.,fx)),min(448.,max(0.,fy)),fp(0.+rz)
            flags['left'if fx< -150. else 'right'if fx>150. else 'within_x']+=1
            flags['top'if fy<0. else 'bottom'if fy>448. else 'within_y']+=1
            count=ROLE+0xe0
        struct.pack_into('<fff',args,12,px,py,pz)
        events.append(('submit',SENDER,args.hex()))
        w(count,read(count)+1);flags['issued']+=1
    else:flags['insufficient']+=1
    clock=ROLE+0x88;age=si(clock+4)
    alternate=bool(read(ROLE+(0xf0 if a==ORIN else 0xdc)))
    if age>=0:
        flags['alternate'if alternate else 'normal']+=1
        last=10 if a==ORIN else (70 if alternate else 15)
        if age < (60 if a==PL15 and alternate else 10):
            group=si(ROLE+0xd8)+int(a==ORIN and alternate)
            sub=0 if a==ORIN else age
            current=(bytes(b),bytes(rng),difficulty,speed,used)
            after,trace,_=prior.model(current,SCHEDULE,dict(args=(age,sub,group)),flags)
            b=bytearray(after[0]);used=after[-1];events.extend(trace)
            flags['alternate_shot' if alternate else 'normal_shot']+=1
        events.append(('age',clock))
        t=fp(single(read(clock+8))+speed)
        n=age+1 if fp(.99)<speed<fp(1.01) else int(t)
        for i,value in enumerate([age,n,fbits(t),0]):w(clock+4*i,value)
        if n>last:
            flags['age_ready'if read(clock+16)&1 else 'age_cold']+=1
            for i,val in enumerate([-2,-1,fbits(-1.),0,read(clock+16)|1]):w(clock+4*i,val)
            if alternate and a==ORIN:
                mode=read(ROLE+0xfc)
                flags['reset_warm'if mode&1 else 'reset_cold']+=1
                for i,val in enumerate([-1,0,0,read(ROLE+0xf8) if mode&1 else 0,mode|1]):w(ROLE+0xec+4*i,val)
            elif alternate:w(ROLE+0xdc,0)
            flags['stop_alternate' if alternate else 'stop_normal']+=1
    else:flags['paused']+=1
    events.append(('children',ROLE))
    depth=read(ROLE+0x84);node=read(ROLE+0x64)
    if read(ROLE+0x74+4*depth):
        depth=min(3,depth+1);w(ROLE+0x84,depth)
    while True:
        w(ROLE+0x74+depth*4,read(node+4) if node else 0)
        if not node:break
        unit=read(node);status=read(unit+0x58)
        events.append(('update',unit,status))
        if status:
            if not read(unit+0x54):
                for k in range(METER+68,METER+468,4):
                    if not read(k):
                        w(k,read(METER+64));flags['pending']+=1
                        break
            events.append(('retire',unit,0));flags['retire']+=1
        node=read(node+4)
    return (bytes(b),bytes(rng),difficulty,speed,used),tuple(events),0

def direct(seed,n):
    plan,cs=start()
    for c in cs.values():arm(c,plan)
    obs={};bad={}
    for a in roots(plan):
        h=hex(a);stats=Counter()
        hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[a],end=c.addr[a]+extents(c,plan,a)-1)for m,c in cs.items()}
        expected=hashlib.sha256();projections=hashlib.sha256()
        hashes,writes,fills=({m:hashlib.sha256()for m in cs}for _ in range(3))
        failures=0
        for j in range(n):
            state,call=make(seed,j,a)
            wanted=estimate(state,a,stats);expected.update(digest(wanted))
            for m,c in cs.items():
                load_case(c,state)
                got=execute(c,a,call)
                error=reason(wanted,got)
                hashes[m].update(digest(got));writes[m].update(repr(got[3]).encode());fills[m].update(repr(got[5]).encode())
                if m=='R':
                    projected=projection(got);fill=got[5];projections.update(repr(projected).encode())
                    stats['os']+=sum(got[4].values())
                else:
                    if got[3]!=projected:error['writes']=diff(projected,got[3])
                    if got[5]!=fill:error['fill']=diff(fill,got[5])
                    check(not got[4],'unexpected OS call')
                if error:
                    failures+=1
                    row=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,details=error)))
                    row['n']+=1
        blocks={}
        for m,c in cs.items():
            c.v.hook_del(hooks[m]);blocks[m]=c.seen(a,extents(c,plan,a))
        obs[h]=dict(cases=n,models=plan['procedures'][h]['details']['models'],paths=stats,expected=expected.hexdigest(),
                    hashes={m:t.hexdigest()for m,t in hashes.items()},writes={m:t.hexdigest()for m,t in writes.items()},
                    with_private_lock=projections.hexdigest(),fill_writes={m:t.hexdigest()for m,t in fills.items()},
                    failures=failures,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=obs,summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cs.values()),failures=sum(t['failures']for t in obs.values())),differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
