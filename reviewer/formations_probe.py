"""All registered new roots with per-caller instruction coverage and independent numerical checks."""
import sys
sys.path[:0]=['/judge','/libpy']
from formations_world import *
def run(seed,n,select=()):
    plan,cpus=start();obs={};diff={}
    for c in cpus.values():setup(c,plan)
    for a in ALL:
        if select and a not in select:continue
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h);counts=Counter()
        hs={m:hashlib.sha256()for m in cpus};hooks={}
        size,t,drop,act=profile(a)
        for m,c in cpus.items():
            pc=c.addr[a];extent=row['length'] if m=='R'else c.img.procs[pc][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=pc,end=pc+extent-1),extent)
        for j in range(n):
            side=j%2;depth=(0,1,0,3,2)[j%5];p=DATA+0x200+16*r.randrange(128)
            ctx,vals=scene(r,j);buf=bytearray(r.randbytes(size+32))
            if a in DIRECT:
                for off,mask in [(0x14,1),(0x98,2)]:
                    put(buf,16+off,get(buf,16+off)&~1|int(bool(j//2&mask)))
                counts['prior_'+str((j//2)%4)]+=1
            args=(r.randint(-2000000000,2000000000),r.randint(-500,1500))
            counts['side_'+str(side)]+=1
            if a in FACTORY:counts['depth_'+str(depth)]+=1
            if act in TIER:counts['level_'+str(max(0,vals[0]))]+=1
            if act in TIER or a==ADJUST:
                counts['mode_'+str(min(3,max(0,vals[1])))]+=1
                if vals[1]<=0:counts['bonus_low'if vals[2]<0 else'bonus_high'if vals[2]>999 else'bonus_ok']+=1
            for m,c in cpus.items():
                initialize(c,ctx,vals)
                c.write(p-16,paint(buf,16,c.addr[t])if a in DIRECT else buf)
                try:result=step(c,a,p,side,depth,j,args)
                except Exception as ex:raise ValueError((m,h,j,c.events,c.bad[:3],str(ex)))from ex
                hs[m].update(result)
                if m=='R':want=result
                if result!=want:diff.setdefault(h,{}).setdefault(m,dict(index=j,first=mismatch(result,want)))
        blocks={}
        for m,c in cpus.items():
            hook,length=hooks[m];c.v.hook_del(hook);blocks[m]=c.seen(a,length)
        d={m:q.hexdigest()for m,q in hs.items()}
        obs[h]=dict(cases=n,failures=int(h in diff),paths=counts,hashes=d,expected=d['R'],models=row['details'].get('models',[]),
            blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=len(diff)),
                observations=obs,differences=diff,system=cpus['R'].service)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),[int(x,16)for x in sys.argv[3:]])))
