"""Predict and rewind the caller-owned inputs. The collision query itself is read-only."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_polycontact_probe import *
def history(seed,n):
    plan,cs=start()
    for c in cs.values():attach(c,None,plan)
    digests={m:hashlib.sha256()for m in cs}
    expected=hashlib.sha256();stats=Counter();errors={}
    for h in [HEX,RING]:
        r=keyed(seed,'restore/'+hex(h))
        offset=0xa8 if h==RING else 0xa4
        for j in range(n):
            orig=bytearray(fixture(r,h,j))
            x,y=point(orig,0x18)
            put(orig,0x9c,fbits(48.));vector(orig,0x124,2.,4.)
            vector(orig,QUERY,x+(128. if h==RING else 0.),y)
            put(orig,offset,fbits(-PI/8. if h==RING else PI/2.))
            orig=bytes(orig)
            wrong=bytearray(orig)
            put(wrong,offset,fbits(.625))
            put(wrong,0x9c,fbits(11.))
            vector(wrong,QUERY,x+376.,y+304.)
            wrong=bytes(wrong)
            goal=simulate(h,orig,Counter())
            forecast=simulate(h,wrong,Counter())
            check(goal[0]==1 and forecast[0]==0,'unobservable hit')
            expected.update(repr((goal,forecast,goal)).encode())
            for mode,c in cs.items():
                direct=operation(c,h,orig)
                snapshot=c.read(BASE,SIZE)
                predicted=operation(c,h,wrong)
                after=c.read(BASE,SIZE)
                corrected=operation(c,h,snapshot)
                got=direct,predicted,corrected
                if got!=(goal,forecast,goal):
                    errors.setdefault(hex(h),{}).setdefault(mode,j)
                digests[mode].update(repr(got).encode())
                stats['corrected']+=direct==corrected and direct[0]!=predicted[0]
                for pos,sz,name in ((QUERY,8,'miss_point'),(offset,4,'miss_angle'),(0x9c,4,'miss_radius')):
                    partial=snapshot[:pos]+after[pos:pos+sz]+snapshot[pos+sz:]
                    check(partial!=snapshot,'unchanged control')
                    observed=operation(c,h,partial)
                    check(observed==simulate(h,partial,Counter()),'unexpected partial state')
                    check(observed!=corrected,'missed partial restore')
                    stats[name]+=1
    return dict(hashes={m:t.hexdigest()for m,t in digests.items()},expected=expected.hexdigest(),history=stats,
        differences=errors,summary=dict(cases=n*2,windows=n*2,invocations=sum(c.calls for c in cs.values()),roots=2,failures=len(errors)))
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
