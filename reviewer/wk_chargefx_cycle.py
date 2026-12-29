"""Use real creation and interpolation on successive states, and replay a wrong strength prediction."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_chargefx_probe import *

def run(seed,n):
    plan,cpus=start();stats=Counter();witness={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():connect(c)
    for j in range(n):
        initial,gl,info=preset(seed,j,CLUSTER)
        initial=list(initial);initial[6]=word(fbits(1.));initial=tuple(initial)
        results={}
        for m,c in cpus.items():
            def snapshot():return tuple(c.read(p,size) for p,size in c.regions)
            def enter(a,st):
                start_frame(c,st,gl)
                return perform(c,dict(addr=a,ecx=SELF,args=(),limit=400000,clobber=j),1)
            def advance(st):
                frames=[]
                for k in range(4):
                    got=enter(UPDATE,st);st=got[0];frames.append(trace_hash(got))
                    check(got[2]==0 and len([e for e in got[1]if e[0]=='lookup'])==6,'update path')
                    check(get(st[13],SELF-LOCAL+8)==k+1 and get(st[13],SELF-LOCAL+0x84)==k+1,'clock')
                return frames
            start_frame(c,initial,gl);snap=snapshot()
            first=enter(CLUSTER,snap);middle=snapshot()
            check(first[0]==middle and len([e for e in first[1]if e[0]=='create'])==3,'incomplete cluster')
            direct=[trace_hash(first),*advance(middle)]
            alternate=list(snap)
            alternate[13]=paint(snap[13],LEVELS-LOCAL+0x8c,200 if info['power']<=0 else 0)
            wrong=enter(CLUSTER,alternate)
            check(trace_hash(wrong)!=direct[0] and advance(wrong[0])!=direct[1:],'prediction indistinguishable')
            again=enter(CLUSTER,snap)
            check([trace_hash(again),*advance(again[0])]==direct,'initial restore')
            stats['corrected']+=1
            check(advance(middle)==direct[1:],'intermediate restore')
            stats['midpoint']+=1
            stale=list(snap);stale[2]=wrong[0][2]
            check(trace_hash(enter(CLUSTER,stale))!=direct[0],'missed stale generation')
            stats['omitted_generation']+=1
            missing=list(middle);missing[13]=wrong[0][13]
            check(advance(missing)!=direct[1:],'missed stale owner')
            stats['omitted_strength']+=1
            results[m]=direct
            witness[m].update(b''.join(direct))
        check(results['R']==results['A']==results['B'],'cross-image divergence')
    digest={m:d.hexdigest()for m,d in witness.items()}
    check(len(set(digest.values()))==1,'history digests')
    return dict(summary=dict(cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),roots=2,failures=0),history=stats,
                hashes=digest,expected=digest['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
