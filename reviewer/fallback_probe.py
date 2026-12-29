"""Run both handle methods when live, expired, inactive, null, or found through sentinel scanning.
Call the actual guest fallback and pose or update method and compare the resulting memory."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
STEP_HANDLE=0x4cac70
LOCATE=0x4caca0
def generate(seed,j,a):
    buffers,ext,params,ret,info=seed_state(seed,j,CREATE)
    r=keyed(seed,'fallback-'+str(j))
    pool,table,gen,archive,*etc=buffers;pool=bytearray(pool);bank=bytearray(archive)
    empty=0xd8;regular=mark(5);entry=ptr(5)
    pool[empty:empty+WIDTH]=pool[regular:regular+WIDTH]
    active=0xabcd0005;choice=j%8
    if choice in (5,6,7):active=0x9a23ffff
    requested=active
    if choice in (1,6):requested^=0x10000
    if choice==2:requested=0
    put(bank,ARG-ORIGIN,requested)
    put(pool,regular+0x4d8,active);pool[regular+0x644]=0 if choice==3 else 1
    # Clear all four list anchors, then insert for the 0xffff scan mode only.
    for side in [0,1]:
        for which in [0,1]:
            slot=0x714+side*32+which*8;put(pool,slot,0);put(pool,slot+4,0)
    if choice in (5,6):
        head=0x714+32*((j//8)&1)+8*((j//16)&1);node=entry+0x50c
        put(pool,head,node);put(pool,head+4,node)
        pool[regular+0x50c:regular+0x51c]=word(entry)+bytes(12)
    present=choice in (0,4,5)
    for q in [regular,empty]:
        for off in (0x30,0x34,0x38,0x4a0,0x4a4,0x4a8,0x614,0x618,0x61c):put(pool,q+off,fbits(r.uniform(-5.,5.)))
        put(pool,q+0x564,0);put(pool,q+0x568,0)
        put(pool,q+0x454,0);put(pool,q+0x5f4,0);put(pool,q+0x5f8,0)
        put(pool,q+0x4bc,16 if (q==regular)==(j%3==0)else 0)
        put(pool,q+0x56c,fbits(r.choice([0.,-.5,.25,.75,1.5])))
        if j%4==3:put(pool,q+0x2c,-1)
    receiver=entry if present else POOL+empty
    inputs=(bytes(pool),table,gen,bytes(bank),*etc)
    return inputs,ext,dict(addr=a,ecx=ARG,args=(OUTPUT,)if a==LOCATE else(),limit=240000,clobber=j),present,receiver,requested
def run_handles(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c)
    for a in [STEP_HANDLE,LOCATE]:
        h=hex(a);q=plan['procedures'][h];traces={};blocks={};stats=Counter();bad=0
        hashes={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            p=c.addr[a];size=q['length']if m=='R'else c.img.procs[p][0][1]
            traces[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+size-1)
        for j in range(n):
            state,ext,pars,live,receiver,requested=generate(seed,j,a)
            stats['live'if live else'fallback']+=1
            for m,c in cpus.items():
                start_frame(c,state,ext)
                try:got=perform(c,pars,OUTPUT if a==LOCATE else 0)
                except Exception as exc:raise ValueError(str((h,j,m,str(exc),c.callsites[:6])))from exc
                hashes[m].update(trace_hash(got))
                if m=='R':
                    ref=got
                    check(got[1][0]==('lookup',POOL,requested),'lookup input')
                    check(got[1][1]==('position'if a==LOCATE else'run',receiver),'receiver changed')
                    check(get(got[0][3],ARG-ORIGIN)==(requested if live else 0),'handle not invalidated')
                    check(got[0][6]==state[6]and ((a==LOCATE and got[2]==OUTPUT)or(a==STEP_HANDLE and got[2]in (0,1))),'result/speed')
                elif got!=ref:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,live=live,requested=requested,first=reason(ref,got)))
        for m,c in cpus.items():
            c.v.hook_del(traces[m]);blocks[m]=c.seen(a,q['length']if m=='R'else c.img.procs[c.addr[a]][0][1])
        values={m:t.hexdigest()for m,t in hashes.items()}
        obs[h]=dict(cases=n,failures=bad,paths=stats,hashes=values,expected=values['R'],models=q['details'].get('models',[]),blocks=blocks,
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],restrictions='Pool records or the real manager fallback. Non-rotating positions; valid bounded numeric programs only.')
    return dict(summary=dict(cases=2*n,invocations=sum(c.calls for c in cpus.values()),roots=2,failures=sum(v['failures']for v in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run_handles(sys.argv[1],int(sys.argv[2]))))
