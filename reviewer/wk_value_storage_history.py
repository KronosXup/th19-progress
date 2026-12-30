"""Keep the value, dimension vector, heap headers and virtual heap cursor in each local branch."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_value_storage_probe import *
def used(r):return sum(e[0]=='take'for e in r[3])
def windows(seed,n):
    scalar=measure(seed,448,(STORE,))
    check(not scalar['differences'] and not scalar['summary']['failures'],'unaccounted scalar bytes')
    obs=scalar['observations'][hex(STORE)]
    check(obs['same_observed_blocks']and all(v['covered']==209 for v in obs['blocks'].values()),'external scalar coverage')
    check(obs['paths']['numeric']>0 and not obs['models'],'native value method')
    hs={m:hashlib.sha256()for m in 'RAB'};bad={};stats=Counter()
    for m in hs:hs[m].update(obs['hashes'][m].encode())
    plan,cs=start()
    for c in cs.values():establish(c,INIT,plan)
    for j in range(n):
        words=1+j%4
        src=bytearray(sample(seed,READ,j)[0])
        write(src,EXTRA,2,words);write(src,OLD,RIGHT,RIGHT+0x80)
        data=bytes(src);arg=(OLD,ord('i'),j&255,2,EXTRA,0)
        for m,c in cs.items():
            init=run_call(c,INIT,(data,arg),j);saved=init[0];index=used(init)
            check(index==1 and at(saved,X+32)==AREAS[0]+12,'heap vector')
            normal=run_call(c,READ,(saved,()),j,index)
            check(used(normal)==3 and normal[1]==AREAS[1]+12,'recipient allocations')
            for k in (0,1):
                ptr=at(normal[0],normal[1]+4*k)
                check(region(normal[0],ptr,words*4)==region(data,RIGHT+0x80*k,words*4),'array content')
            guess=bytearray(saved)
            write(guess,at(saved,X+32),0);write(guess,RIGHT,at(saved,RIGHT)^0x101)
            predicted=run_call(c,READ,(bytes(guess),()),j,index)
            check(used(predicted)==1,'prediction consumption')
            fixed=run_call(c,READ,(saved,()),j,index)
            check(fixed==normal and predicted!=fixed,'state restoration')
            path=[init,normal,predicted,fixed];stats['corrected']+=1
            for name,addr in [('miss_dimensions',at(saved,X+32)),('miss_source',RIGHT),('miss_allocator',None)]:
                copy=bytearray(saved);cursor=index
                if addr is None:cursor+=used(predicted)
                else:write(copy,addr,at(predicted[0],addr))
                z=run_call(c,READ,(bytes(copy),()),j,cursor)
                check(normal[1:]!=z[1:],'unobserved partial restore '+name)
                path.append(z);stats[name]+=1
            if m=='R':ref=path
            elif path!=ref:
                k=next(i for i,(u,v)in enumerate(zip(path,ref))if u!=v)
                bad.setdefault(m,(j,k,diverge(ref[k],path[k])))
            for q in path:hs[m].update(pack(q))
    calls=scalar['summary']['invocations']+sum(c.calls for c in cs.values())
    return dict(history=stats,observations={hex(STORE):obs},additional_credit=0,differences=bad,hashes={k:t.hexdigest()for k,t in hs.items()},
       expected=hs['R'].hexdigest(),summary=dict(roots=3,cases=n+448,windows=n,invocations=calls,failures=len(bad)))
if __name__=='__main__':print(json.dumps(windows(sys.argv[1],int(sys.argv[2]))))
