"""Mamizou EX slot 11. Compare full state and event chronology against a separate model.
The original and both candidates run their own RNG, clock, shot schedule, allocation, and
child list. The three OS primitives, slot-10 handoff, pending children and shot start use
the same boundaries as wk_exwave_probe. No host activity or exception unwinding."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_abi_exwave_probe import *
TARGET,TABLE,GENERATE,PRICE=0x4204f0,0x5a9208,0x420ae0,0x59ebd0
OPPONENT=PLAYER+0x1100
COSTS=(80,70,70,60)
def attach(c,plan):
    configure(c,plan)
    address=c.addr[TARGET];row=plan['procedures'][hex(TARGET)]
    check(row['details']['table']==hex(TABLE)and row['fields'][-1]==[row['length']-4,'rel32',hex(THROW)],'end call')
    check(c.read(c.addr[PRICE],16)==b''.join(map(word,COSTS)),'four prices')
    check(all(c.addr[RNG+i]==c.addr[RNG]+i for i in (4,16,20)),'stream placement')
    check(c.addr[SIDES+64]==c.addr[SIDES]+64,'opposing player')
    if c.mode=='R':
        check(all(TABLE+k in c.img.reloc and rd(c,TABLE+k)==v for k,v in [(40,GENERATE),(44,TARGET)]),'original role slots')
    else:
        check(extents(c,plan,TARGET)==row['length']+1==row['pdb'],'unconditional throw with one terminal breakpoint')
    check(c.read(address+row['length'],row['span']-row['length'])==b'\xcc'*(row['span']-row['length']),'whole trailing interval')
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=address,end=address+row['span']-1)

def prepare(state,call,seed,j):
    mem,stream,level,speed,used=state
    r=keyed(seed,'mamizou/live/'+str(j));b=bytearray(mem)
    cost=COSTS[max(level,0)]
    charge=(-1,0,cost-1,cost,cost*2+7,cost*4+13,cost*3,cost*6)[(j//2+j//9)%8]
    age=(-2,-1,0,1,4,48,49,50,51,59,60,61)[j%12]
    set4(b,METER+0x1c,charge)
    set4(b,ROLE,TABLE)
    set4(b,ROLE+0x88,age-1);set4(b,ROLE+0x8c,age);set4(b,ROLE+0x90,fbits(age+(.25 if j%3==0 else 0.)))
    set4(b,ROLE+0x10c,load4(b,ROLE+0xd8));set4(b,ROLE+0xd8,r.getrandbits(32))
    set4(b,ROLE+0x118,r.choice([0,1,9,0xfffffffe,0xffffffff]))
    set4(b,OPPONENT+0x690,fbits(r.uniform(-210,530)))
    set4(b,PLAYER+0x690,fbits(r.uniform(-210,530)))
    return (bytes(b),stream,level,speed,used),call

def case(seed,j):
    return prepare(*fixture(seed,j,TARGET),seed,j)
def restore_case(c,state):
    restore(c,state)
    side=load4(state[0],ROLE+0xcc)
    c.v.mem_write(c.addr[SIDES]+60*(1-side)+4,word(OPPONENT))

def expected(state,paths):
    mem,rng,index,speed,used=state
    b=bytearray(mem);stream=bytearray(rng);events=[]
    def u(p):return load4(b,p)
    def i(p):return signed(u(p))
    def w(p,x):set4(b,p,x)
    def draw(fraction=False):
        previous=get(stream,4);span=get(stream,16)
        if fraction:events.append(('draw',previous))
        events.extend([('lock',LOCKS[1]),('unlock',LOCKS[1])])
        next_seed=previous*48271%2147483647
        put(stream,4,next_seed);put(stream,20,next_seed)
        v=next_seed%span
        return fp(fp(v)/fp(fp(span)-1.))if fraction else v
    if index<0:paths['clamped']+=1
    index=max(index,0);price=COSTS[index];side=u(ROLE+0xcc)
    paths['side_'+str(side)]+=1
    while i(METER+28)>=price:
        w(METER+28,u(METER+28)-price)
        if i(METER+60)>=i(METER+56):
            paths['capped']+=1;break
        w(METER+60,u(METER+60)+1)
        params=bytearray(84)
        params[:12]=vector(b,METER+0x1d4)
        mark=draw()%3
        if mark==2:
            x=fp(148.*draw(True));y=0.
        else:
            x=148. if draw()%2 else -148.
            paths['right'if x>0 else'left']+=1
            delta=fp(draw(True)*128.)
            y=fp(128.+delta)if mark else fp(single(u(OPPONENT+0x690))-delta)
        put(params,12,fbits(x));put(params,16,fbits(y));put(params,60,side);put(params,72,mark)
        events.append(('submit',SENDER,params.hex()))
        w(ROLE+0x118,u(ROLE+0x118)+1)
        paths['issued']+=1;paths['route_'+str(mark)]+=1
        if not u(ROLE+0x118):paths['wrapped']+=1
    else:paths['low']+=1
    clock=ROLE+0x88;age=i(clock+4)
    if age<0:paths['dormant']+=1
    else:
        if age<50:
            group=i(ROLE+0x10c)
            now=(bytes(b),bytes(stream),index,speed,used)
            tail,schedule,ret=model(now,SCHEDULE,dict(args=(age,0,group)),paths)
            check(ret==0 and tail[1:4]==now[1:4],'shot model touched EX state')
            b=bytearray(tail[0]);used=tail[4];events.extend(schedule)
        else:paths['cooldown']+=1
        events.append(('age',clock))
        current=fp(single(u(clock+8))+speed)
        tick=age+1 if fp(.99)<speed<fp(1.01)else int(current)
        w(clock,age);w(clock+4,tick);w(clock+8,fbits(current));w(clock+12,0)
        if tick>60:
            paths['enabled_end'if u(clock+16)&1 else'disabled_end']+=1
            for k,v in enumerate((-2,-1,fbits(-1.),0,u(clock+16)|1)):w(clock+4*k,v)
    events.append(('children',ROLE))
    depth=u(ROLE+0x84);node=u(ROLE+0x64)
    if u(ROLE+0x74+depth*4):
        depth=min(3,depth+1);w(ROLE+0x84,depth)
    while True:
        w(ROLE+0x74+depth*4,u(node+4)if node else 0)
        if not node:break
        unit=u(node);result=u(unit+0x58)
        events.append(('update',unit,result))
        if result:
            if not u(unit+0x54):
                for k in range(METER+68,METER+468,4):
                    if not u(k):w(k,u(METER+64));paths['pending']+=1;break
            events.append(('retire',unit,0));paths['retired']+=1
        node=u(node+4)
    return (bytes(b),bytes(stream),index,speed,used),tuple(events),0

def direct(seed,n):
    plan,cs=start();h=hex(TARGET);row=plan['procedures'][h]
    for c in cs.values():attach(c,plan)
    paths=Counter();bad={};truth=hashlib.sha256();proj=hashlib.sha256()
    hashes,writes,fills=({m:hashlib.sha256()for m in cs}for _ in range(3))
    for j in range(n):
        state,call=case(seed,j);want=expected(state,paths);truth.update(digest(want))
        for m,c in cs.items():
            restore_case(c,state);got=execute(c,TARGET,call)
            error=reason(want,got)
            hashes[m].update(digest(got));writes[m].update(repr(got[3]).encode());fills[m].update(repr(got[5]).encode())
            if m=='R':
                expected_fill=got[5];desired=projection(got);proj.update(repr(desired).encode())
                paths['os']+=sum(got[4].values())
            else:
                if desired!=got[3]:error['writes']=diff(desired,got[3])
                if expected_fill!=got[5]:error['fill']=diff(expected_fill,got[5])
                check(not got[4],'candidate used reference OS')
            if error:
                x=bad.setdefault(m,dict(n=0,first=dict(case=j,details=error)))
                x['n']+=1
    blocks={m:c.seen(TARGET,row['length'])for m,c in cs.items()}
    equal=blocks['R']==blocks['A']==blocks['B']
    check(equal,'executed block drift')
    if n>=192:check(all(paths[p]for p in ['route_0','route_1','route_2','left','right','pending','retired','low','capped','reuse','fresh','cooldown','disabled_end','enabled_end','wrapped']),'missing route')
    obs=dict(cases=n,models=row['details']['models'],paths=paths,expected=truth.hexdigest(),
        hashes={m:t.hexdigest()for m,t in hashes.items()},writes={m:t.hexdigest()for m,t in writes.items()},
        with_private_lock=proj.hexdigest(),fill_writes={m:t.hexdigest()for m,t in fills.items()},
        failures=sum(x['n']for x in bad.values()),blocks=blocks,same_observed_blocks=equal,
        code_extents={m:extents(c,plan,TARGET)for m,c in cs.items()})
    return dict(observations={h:obs},summary=dict(roots=1,cases=n,
       invocations=sum(c.calls for c in cs.values()),failures=obs['failures']),differences={h:bad}if bad else{})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
