"""Run bad and corrected predictions without ever stubbing a shot method.
The second command consumes the previous command's native queues and pools.
Only a fresh restoration or a deliberate stale-generation counterfactual writes
initial state. First- and second-frame captures are never used as game inputs."""
import sys
sys.path[:0]=['/judge','/libpy']
from launch_direct_probe import *
SECOND=SLOT+0x128
SECOND_ACTOR=ACTOR+0xc8
def scenario(seed,j,h,group):
    state,glob,args,meta=make(seed,3*j+1,h,group)
    state=list(state);b=bytearray(state[9])
    w(b,FREE+16,SECOND);w(b,SLOT+4,SECOND);w(b,SECOND,SECOND,0,SLOT,FREE)
    w(b,SECOND+0x118,1<<24);w(b,SECOND+0x28,j&1)
    w(b,SPARE+16,SECOND_ACTOR+4);w(b,ACTOR+8,SECOND_ACTOR+4)
    w(b,SECOND_ACTOR,1<<24,SECOND_ACTOR,0,ACTOR+4,SPARE)
    b[RULE+0x29-STATE]=1
    b[RULE+0x32-STATE]=2;b[RULE+0x33-STATE]=0
    state[9]=bytes(b)
    check(get(state[1],4)==ptr(4)+0x634 and get(state[0],mark(4)+0x638)==ptr(6)+0x634,'second free VM absent')
    return state,glob,args,meta
def restore(c,t,stale=False):
    state,glob,_,meta=t
    state=list(state);b=bytearray(state[9]);side=meta['player']
    for p in [RECEIVER+0x5c,SLOT+0x1293c]:w(b,p,c.addr[SIDES]+60*side)
    if stale:w(b,SLOT+0x1288c,(side<<16)|72)
    state[9]=bytes(b);start_frame(c,state,glob)
def step(c,t,phase,count,offset=0,serial=71):
    _,_,params,meta=t
    args=dict(params);values=list(params['args'])
    pos=2 if args['addr']==SEND else 1
    values[pos-1]+=offset;values[pos]=phase;args['args']=tuple(values)
    c.chain.clear();c.callsites.clear();c.bad.clear();c.draws.clear()
    data,events,result=perform(c,args,None if args['addr']==SEND else 0)
    data=list(data);b=bytearray(data[9]);side=meta['player']
    context=c.addr[SIDES]+60*side
    for p in [RECEIVER+0x5c,SLOT+0x1293c]:
        check(ptr32(b,p)==context,'input side changed');w(b,p,SIDES+60*side)
    check(ptr32(b,SLOT+0x1288c)==(side<<16)|serial+count,'attack serial')
    check(ptr32(b,WORLD+0x6410)==(side<<16)|31+count,'actor serial')
    for i in range(count):
        s=SLOT+i*0x128;actor=ACTOR+i*0xc8;ix=4+2*i
        for p in (s+0x124,actor+0xc4):
            check(ptr32(b,p)==context,'invalid new side');w(b,p,SIDES+60*side)
        for p,h in ((s+0x44,meta['launcher']),(s+0x48,meta['update'])):
            check(ptr32(b,p)==(c.addr[h]if h else 0),'different selected callback')
            w(b,p,h)
        check(ptr32(b,s+0x10)==((side<<16)|serial+i)==ptr32(b,actor+0x94),'wrong projectile')
        check(ptr32(b,s+0xdc)==ptr32(b,actor+0x90) and ptr32(b,actor+0xb8)==1,'wrong region')
        check(ptr32(b,s+0x14)==get(data[0],mark(ix)+0x4d8) and data[0][mark(ix)+0x644],'wrong sprite')
    fresh=[v for v in c.chain if v[0]=='launch']
    check(len(fresh)==bool(count)and(not count or fresh[0][1]==SLOT+(count-1)*0x128),'wrong schedule')
    data[9]=bytes(b)
    return trace_hash((tuple(data),events+tuple(c.chain),result))
def window(c,t):
    restore(c,t);wrong=step(c,t,1,0)
    restore(c,t);first=step(c,t,2,1);second=step(c,t,4,2,1)
    restore(c,t,True);stale=step(c,t,2,1,serial=72)
    check(len({wrong,first,second,stale})==4,'missing branch')
    restore(c,t)
    check(step(c,t,2,1)==first and step(c,t,4,2,1)==second,'replay changed')
    return wrong+first+second+stale
def run(seed,n):
    plan,cpus=start()
    cards={int(h,16):q['details']['route']for h,q in plan['procedures'].items()if q['details'].get('kind')=='shared_event_dispatch'}
    roots={**cards,SEND:24,SCHEDULE:26};traces={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():connect(c,plan,set(roots)|{BEGIN,TAKE})
    errors={};count=Counter()
    for i,(a,g) in enumerate(roots.items()):
        for j in range(n):
            t=scenario(seed,j+i*13,a,g)
            for m,c in cpus.items():
                digest=window(c,t);traces[m].update(digest)
                if m=='R':expected=digest
                elif digest!=expected:errors.setdefault(hex(a),{}).setdefault(m,j)
            count[hex(a)]+=1
    return dict(summary=dict(roots=len(roots),windows=sum(count.values()),cases=sum(count.values()),invocations=sum(c.calls for c in cpus.values()),failures=len(errors)),hashes={k:q.hexdigest()for k,q in traces.items()},paths=count,extent={},differences=errors,credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
