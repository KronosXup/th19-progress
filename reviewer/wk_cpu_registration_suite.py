"""Exercise both real lookup loops. Vary null sides, duplicate ids, nested cursors and the 16-key bounds.
The sole normal-path service boundary is virtual notification slot 7. Its observed call order includes the
actual state of the target flag and both counters. No lookup, timer, counter or flag write is injected."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
A=DATA+0x1000
SIZE=0xc200
LOOKUP=0x40fb70
SIDES=(0x5d1a68,0x5d1aa4)
WORLD=0x5d1a54
FAIL=0x4027a0
OWNER=0x40
STAT=0x380
SIDE=0x480
WORLD_STATE=0x600
RECEIVER=0x800
VTABLE=0xa00
NODES=0xe00
MANAGERS=(0x1800,0x7000)
PORT=0x3500000
IDS=[0,1,2,19,0xff00,0xf0000001,MASK,71]
def enemy(i):return A+0x10000+i*0x7000
def signal_state(buf):
    return tuple(get(buf,k)for k in [STAT+0x50,STAT+8,MANAGERS[0]+0x44,MANAGERS[1]+0x44])
def setup(c):
    v=c.v;c.events=[];c.escapes=[];c.rejected=0
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(PORT,b'\xcc'*4096)
    def signal(v,p,n,raw):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        c.events.append(('signal',cx,get(c.read(sp+4,4)),signal_state(c.read(A,SIZE))))
        v.reg_write(AX,0x76543210);v.reg_write(CX,0x02020202);v.reg_write(DX,0x03030303)
        v.reg_write(SP,sp+8);v.reg_write(IP,get(c.read(sp,4)))
    def call(v,p,n,k):
        if k==FAIL:
            c.rejected+=1;v.emu_stop();return
        sp=v.reg_read(SP)
        c.events.append(('lookup',v.reg_read(CX),get(c.read(sp+4,4))))
    def write(v,k,p,n,val,arg):
        if STACK-65536<=p and p+n<=STACK:return
        if A<=p and p+n<=A+SIZE:return
        c.escapes.append((hex(p),n))
    for k in (LOOKUP,FAIL):
        q=c.addr[k];v.hook_add(UC_HOOK_CODE,call,k,begin=q,end=q)
    v.hook_add(UC_HOOK_MEM_WRITE,write)
    v.hook_add(UC_HOOK_CODE,signal,None,begin=PORT,end=PORT)
    v.mem_write(c.addr[WORLD],word(A+WORLD_STATE))
def clamp(x,maximum):return min(max(signed(x),0),maximum)
def roll(r):return r.choice([0,1,2,3,MASK,1<<31,(1<<31)-1,500,2500,60001,998,999,10000,r.getrandbits(32)])
def fixture(r,j,h,src):
    d=bytearray(src)
    side=(j//2)&1;id=r.choice(IDS);amount=roll(r);target=j&15
    controllers=[A+MANAGERS[k] if r.randrange(4) else 0 for k in range(2)]
    if h in (0x40b500,0x50d6f0,0x50e740):controllers[1-side]=A+MANAGERS[1-side]
    put(d,SIDE+0x2c,A+STAT);put(d,RECEIVER,A+VTABLE);put(d,VTABLE+28,PORT)
    put(d,RECEIVER+0xcc,side)
    put(d,WORLD_STATE+0x140,r.getrandbits(32))
    for k in [8,0x24,0x50,0xa4]:put(d,STAT+k,roll(r))
    values=[];lists=[]
    for index,manager in enumerate(MANAGERS):
        n=0 if j%19==0 else r.randrange(1,6)
        order=r.sample(range(index*5,index*5+5),n);lst=manager+0x4b4c
        head=NODES+index*0x80
        nodes=[head+16*t for t in range(n)]
        put(d,lst+4,A+head if n else 0)
        put(d,lst+16,A+nodes[-1]if n else A+lst)
        for i,slot in enumerate(order):
            q=nodes[i];put(d,q,enemy(slot));put(d,q+4,A+nodes[i+1]if i+1<n else 0)
            put(d,q+8,A+nodes[i-1]if i else A+lst);put(d,q+12,A+lst)
        for k in range(4):
            p=r.choice(nodes) if n and r.getrandbits(1)else None
            put(d,lst+0x14+4*k,A+p if p is not None else 0)
        put(d,lst+0x24,r.randrange(4))
        put(d,manager+0x54,id)
        lists.append(order)
    values=[r.choice(IDS)for _ in range(10)]
    if j%3==0 and lists[0]:values[lists[0][-1]]=id
    if j%5==0 and lists[1]:values[lists[1][0]]=id
    params=dict(ecx=A+OWNER,args=(amount,));expected=None;events=[];kind=''
    if h==0x40b3e0:params['ecx']=A+STAT
    if h==0x40b420:
        params['args']=();put(d,OWNER,r.choice([0,1,2,2,7]));put(d,OWNER+0x24,A+SIDE)
    if h==0x40b4b0:put(d,OWNER+0x54+4*target,id);params['args']=(target,)
    if h==0x40b500:
        put(d,OWNER+0x34,A+STAT if j%7 else 0);put(d,OWNER+0x40,side)
    if h==0x50d3e0:put(d,OWNER,id);params['args']=()
    if h==0x50d6f0:params['ecx']=A+RECEIVER
    if h==0x50e740:put(d,OWNER+0x18,A+RECEIVER);put(d,OWNER+0x1f8,A+SIDE)
    out=d.copy()
    def search():
        for k,ptr in enumerate(controllers):
            if not ptr:continue
            events.append(('lookup',ptr,id))
            if not id:continue
            addr=MANAGERS[k]+0x4b60;level=get(out,addr+16)
            if get(out,addr+level*4):level=min(level+1,3)
            put(out,addr+level*4,0);put(out,addr+16,max(level-1,0))
            for i in lists[k]:
                if values[i]==id:return enemy(i)
        return 0
    if h==0x40b3e0:
        expected=clamp(get(out,STAT+0x24)-amount,2500);put(out,STAT+0x24,expected);kind='spent'
    elif h==0x40b420:
        kind='unchanged'
        if get(out,OWNER)==2:
            oldflags=get(out,OWNER+0x14)
            kind='active' if oldflags&1 else 'initialized'
            if not oldflags&1:put(out,OWNER+0x10,0)
            put(out,OWNER+0x14,oldflags|1);put(out,OWNER,1);put(out,OWNER+4,-1);put(out,OWNER+8,0);put(out,OWNER+12,0)
            bonus=clamp(get(out,STAT+0xa4),60000);put(out,STAT+0xa4,bonus);put(out,OWNER+0x18,get(out,OWNER+0x18)+bonus)
    elif h in (0x40b4b0,0x50d3e0):
        expected=search();kind='P1'if 0<expected<enemy(5)else'P2'if expected else'missing'
    elif h==0x40b500:
        if not get(out,OWNER+0x34):kind='no_meter'
        elif search():kind='blocked'
        else:kind='added';put(out,STAT+8,clamp(get(out,STAT+8)+amount,10000))
    elif h in (0x50d6f0,0x50e740):
        expected=0
        if h==0x50e740:put(out,STAT+0x50,clamp(get(out,STAT+0x50)+1,999))
        if not get(out,WORLD_STATE+0x140)&0x80000:
            put(out,MANAGERS[1-side]+0x44,1)
            events.append(('signal',A+RECEIVER,amount,signal_state(out)));kind='notify_'+str(1-side)
        else:kind='muted'
    else:raise ValueError('unknown')
    return bytes(d),values,controllers,params,bytes(out),events,expected,kind
def bind(c,data,ids,sides):
    c.events.clear();c.write(A,data)
    for a,v in zip(SIDES,sides):c.v.mem_write(c.addr[a],word(v))
    for i,k in enumerate(ids):c.write(enemy(i)+0x6858,word(k))
def reject_controls(c):
    seed=bytes([0x7b])*SIZE
    bad=[16,17,255,65535,(1<<31)-1,1<<31,0xffffffff]
    for ix in bad:
        bind(c,seed,[0]*10,[0,0]);n=c.rejected
        try:c.call(0x40b4b0,ecx=A+OWNER,args=(ix,))
        except ValueError as error:check('stack or return error'in str(error),'unrelated error')
        else:raise ValueError('out-of-range access returned')
        check(c.rejected==n+1 and c.v.reg_read(IP)==c.addr[FAIL]and c.read(A,SIZE)==seed and not c.escapes and not c.events,'wrong error branch')
    return len(bad)
def test(seed,n):
    plan,cpus=start();total=0;obs={};errors={};signal=Counter()
    for c in cpus.values():setup(c)
    for h,row in plan['procedures'].items():
        if int(h,16) in operations.ROOTS or int(h,16) in counters.ROOTS or int(h,16) in story.STAGES or int(h,16) in init.BUILDERS or int(h,16) in BOOT:continue
        a=int(h,16);r=keyed(seed,h);data=r.randbytes(SIZE)
        trial={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256();stats=Counter();failed=0
        for j in range(n):
            buf,ids,sides,params,post,expected,ret,kind=fixture(r,j,a,data)
            total+=1;stats[kind]+=1
            want=post+repr((expected,ret)).encode();ref.update(want);signal.update(x[0]for x in expected)
            for m,c in cpus.items():
                bind(c,buf,ids,sides);answer=c.call(a,clobber=j,**params)
                delta=c.read(A,SIZE);got=delta+repr((c.events,answer if ret is not None else None)).encode();trial[m].update(got)
                if got!=want or c.escapes:
                    failed+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,kind=kind,expected=expected,observed=c.events[:],offset=mismatch(post,delta),ret=[ret,answer],outside=c.escapes[:3]))
                    c.escapes.clear()
        seen={};helper={}
        for m,c in cpus.items():
            c.addr[PORT]=PORT
            if a in (0x40b4b0,0x40b500,0x50d3e0):
                hp=c.addr[LOOKUP];helper[m]=sorted((k-hp,l)for k,l in c.blocks if hp<=k<hp+209)
            # Use independently observed executable bounds. The static gate still requires the registered
            # PDB length and every byte to the successor, including the final INT3.
            size=load('retail' if m=='R' else m)['observed'][hex(c.addr[a])]['n']
            seen[m]=c.seen(a,size,[(LOOKUP,209),(PORT,1)])
        same=seen['R']==seen['A']==seen['B'] and (not helper or (bool(helper['R']) and helper['R']==helper['A']==helper['B']))
        obs[h]=dict(cases=n,failures=failed,models=row['details'].get('models',[]),expected=ref.hexdigest(),hashes={m:z.hexdigest()for m,z in trial.items()},stats=stats,
            same_observed_blocks=same,blocks=seen,lookup_blocks=helper)
    invocations=sum(c.calls for c in cpus.values())
    negative={m:reject_controls(c)for m,c in cpus.items()}
    whole={}
    for m,c in cpus.items():
        addr=c.addr[0x40b4b0];span=obs['0x40b4b0']['blocks'][m]['body']
        check(all(t==c.addr[FAIL]or addr<=t and t+w<=addr+span for t,w in c.blocks),'invalid failure transfer')
        checked=sorted((t-addr,w)for t,w in c.blocks if addr<=t<addr+span)
        both=obs['0x40b4b0']['blocks'][m]['blocks']+checked
        covered=set(i for k,x in both for i in range(k,k+x))
        check(covered==set(range(span)),'missing body bytes at rejection')
        whole[m]=dict(negative_blocks=checked,body=span,complete=len(covered))
    check(whole['R']==whole['A']==whole['B'],'different negative paths')
    return dict(negative_paths=whole,summary=dict(roots=len(obs),cases=total,invocations=invocations,failures=sum(q['failures']for q in obs.values()),external_and_finder_calls=signal,invalid_indices_stopped=negative),observations=obs,differences=errors)

import enemy_ops_probe as operations
import wk_role_counters_probe as counters
import wk_story_actions_probe as story
import wk_story_initializers_probe as init
import wk_cpu_registration_probe as startup
import wk_story_setup_suite as checked
BOOT={startup.CREATE,startup.INIT}
def earlier(seed,old_n,new_n):
    old=test(seed,old_n);new=operations.run(seed,new_n)
    check(len(old['observations'])==7 and not old['observations'].keys()&new['observations'].keys(),'wrong earlier set')
    obs=old['observations']|new['observations']
    check(obs.keys()==load('plan')['procedures'].keys()-set(map(hex,BOOT))-set(map(hex,init.BUILDERS))-set(map(hex,counters.ROOTS))-set(map(hex,story.STAGES)),'missing earlier entry')
    total={k:old['summary'][k]+new['summary'][k]for k in ['roots','cases','invocations','failures']}
    return dict(observations=obs,differences=old['differences']|new['differences'],parts=[old['summary'],new['summary']],negative_paths=old['negative_paths'],summary=total)
def measured(seed,old_n,ops_n,counter_n):
    previous=earlier(seed,old_n,ops_n)
    fresh=counters.direct(seed,counter_n)
    check(not previous['observations'].keys()&fresh['observations'].keys(),'duplicated source')
    obs=previous['observations']|fresh['observations']
    check(obs.keys()==load('plan')['procedures'].keys()-set(map(hex,BOOT))-set(map(hex,init.BUILDERS))-set(map(hex,story.STAGES)),'incomplete counters')
    total={k:previous['summary'][k]+fresh['summary'][k] for k in ('roots','cases','invocations','failures')}
    return dict(observations=obs,differences=previous['differences']|fresh['differences'],prior=previous,
                parts=[previous['summary'],fresh['summary']],negative_paths=previous['negative_paths'],summary=total)
def actions_only(seed,old_n,ops_n,counter_n,story_n):
    previous=measured(seed,old_n,ops_n,counter_n)
    current=story.direct(seed,story_n)
    check(not previous['observations'].keys()&current['observations'].keys(),'duplicated controllers')
    obs=previous['observations']|current['observations']
    check(obs.keys()==load('plan')['procedures'].keys()-set(map(hex,BOOT))-set(map(hex,init.BUILDERS)),'incomplete roster')
    total={k:previous['summary'][k]+current['summary'][k] for k in ('roots','cases','invocations','failures')}
    return dict(observations=obs,differences=previous['differences']|current['differences'],prior=previous,
                parts=[previous['summary'],current['summary']],visits=current['visits'],negative_paths=previous['negative_paths'],summary=total)
def initialized(seed,old_n,ops_n,counter_n,story_n,setup_n):
    previous=actions_only(seed,old_n,ops_n,counter_n,story_n)
    current=init.direct(seed,setup_n)
    check(not previous['observations'].keys()&current['observations'].keys(),'duplicated inputs')
    obs=previous['observations']|current['observations']
    check(obs.keys()==load('plan')['procedures'].keys()-set(map(hex,BOOT)),'incomplete suite')
    total={k:previous['summary'][k]+current['summary'][k] for k in ('roots','cases','invocations','failures')}
    return dict(observations=obs,differences=previous['differences']|current['differences'],prior=previous,
                parts=[previous['summary'],current['summary']],visits=previous['visits'],tables=checked.identities(current['tables']),
                negative_paths=previous['negative_paths'],summary=total)
def joined(seed,old_n,ops_n,counter_n,story_n,setup_n,cpu_n):
    previous=initialized(seed,old_n,ops_n,counter_n,story_n,setup_n)
    current=startup.direct(seed,cpu_n)
    check(not previous['observations'].keys()&current['observations'].keys(),'duplicated inputs')
    obs=previous['observations']|current['observations']
    check(obs.keys()==load('plan')['procedures'].keys(),'incomplete suite')
    total={k:previous['summary'][k]+current['summary'][k] for k in ('roots','cases','invocations','failures')}
    return dict(observations=obs,differences=previous['differences']|current['differences'],prior=previous,
                parts=[previous['summary'],current['summary']],visits=previous['visits'],
                negative_paths=previous['negative_paths'],summary=total)
if __name__=='__main__':print(json.dumps(joined(sys.argv[1],*map(int,sys.argv[2:]))))
