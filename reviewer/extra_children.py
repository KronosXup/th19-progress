"""Additional direct roots for the integrated numeric manager: two child factories, translation, velocity.
Every fixture starts with its own queue in each image. Observe the whole pool, including the parent and
retirement markers. Only the established thread and locking primitives are modeled."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
VELOCITY=0x4bd4b0
POSITION=0x405560
LINKED=0x4d0770
DETACHED=0x4d09b0
def make(seed,j,key):
    start,extra,params,ret,info=seed_state(seed,j,CREATE)
    r=keyed(seed,'child.'+hex(key)+str(j));pool=bytearray(start[0]);source=mark(5);parent=mark(6)
    for n in (4,5,6):
        p=mark(n)
        put(pool,p+0x508,GROUPS+32*info['pref'])
        put(pool,p+0x564,0);put(pool,p+0x568,0)
        put(pool,p+0x4bc,r.choice([0,0x10,0x100,0x100000,0x20010]))
        put(pool,p+0x18,r.randint(0,51))
        pool[p+0x4cf]=r.randrange(2)
        for m in range(5):
            q=p+0x50c+16*m;pool[q:q+16]=word(ptr(n))+bytes(12)
        for field in (0x30,0x34,0x38,0x3c,0x40,0x44,0x48,0x4c,0x50,0x54,0x58,0x64,0x68,0x7c,0x80,0x3cc,0x3d0,0x4a0,0x4a4,0x4a8,0x614,0x618,0x61c):
            put(pool,p+field,fbits(r.choice([0.,-0.,.5,-1.,1.,2.,-2.,r.uniform(-4,4),r.uniform(-64,64)])))
    if j%3:put(pool,source+0x564,ptr(6))
    if j%7==0:put(pool,source+0x508,0)
    if key==POSITION:
        if j%3==2:put(pool,parent+0x564,ptr(4))
        args=dict(ecx=ptr(5),args=(OUTPUT,));ret=OUTPUT
    elif key==VELOCITY:args=dict(ecx=ptr(5));ret=None
    else:
        args=dict(ecx=ORIGIN,args=(OUTPUT,info['chosen'],ptr(5),info['opts'] if key==LINKED else 0))
        ret=OUTPUT
    args.update(addr=key,limit=260000,clobber=j)
    return (bytes(pool),*start[1:]),extra,args,ret
def extra_test(seed,n):
    plan,cpus=start();errors={};reports={}
    for c in cpus.values():setup(c)
    for key in [POSITION,VELOCITY,LINKED,DETACHED]:
        h=hex(key);row=plan['procedures'][h];tracks={m:hashlib.sha256()for m in cpus};bad=0;stats=Counter();hooks={};images={}
        for m,c in cpus.items():
            p=c.addr[key];width=row['length'] if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+width-1)
        for j in range(n):
            state,extra,params,ret=make(seed,j,key)
            for m,c in cpus.items():
                start_frame(c,state,extra)
                try:got=perform(c,params,ret)
                except Exception as e:raise ValueError(str((h,m,j,str(e),c.callsites[-4:])))from e
                if m=='R':
                    x=got;stats.update(k[0]for k in got[1])
                    check(got[2]==ret and got[0][6]==state[6],'original pointer or speed')
                elif got!=x:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,detail=reason(x,got)))
                tracks[m].update(trace_hash(got))
        for m,c in cpus.items():
            c.v.hook_del(hooks[m])
            images[m]=c.seen(key,row['length']if m=='R'else c.img.procs[c.addr[key]][0][1])
        hashes={m:q.hexdigest()for m,q in tracks.items()}
        reports[h]=dict(cases=n,failures=bad,models=row['details'].get('models',[]),paths=stats,expected=hashes['R'],hashes=hashes,blocks=images,
                        same_observed_blocks=images['R']==images['A']==images['B'],restrictions='Ordinary pool, no heap fallback. Parent translation without nonzero rotation flag, finite rates.')
    return dict(summary=dict(cases=n*len(reports),roots=len(reports),invocations=sum(q.calls for q in cpus.values()),failures=sum(x['failures']for x in reports.values())),observations=reports,differences=errors)
if __name__=='__main__':print(json.dumps(extra_test(sys.argv[1],int(sys.argv[2]))))
