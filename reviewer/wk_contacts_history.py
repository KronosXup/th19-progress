"""Rewind the caller inputs; the six compiled geometry queries themselves must remain read-only."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_contacts_probe import *

def replay(seed,n):
    counts=Counter();issues={};total=0
    hashes={m:hashlib.sha256() for m in 'RAB'};truth=hashlib.sha256()
    for h in ACTORS:
        plan,cs=start()
        for c in cs.values():attach(c,h,plan)
        for j in range(n):
            b=bytearray(fixture(seed,h,j))
            x,y=pair(b,0x18)
            setpair(b,0x160,x,224. if h==COLUMN else y)
            setpair(b,0x168,2.,2.)
            setpair(b,0x170,-PI/2. if h==SHORT else single(get(b,0xd8))if h==LONG else 0.,2.)
            put(b,0x9c,fbits(17.));setpair(b,0xcc,13.,25.)
            b=bytes(b)
            p=bytearray(b)
            setpair(p,0x160,x+840.,y-735.);put(p,0x9c,fbits(11.));setpair(p,0xcc,8.,37.)
            p=bytes(p)
            goal,wrong=[expected(q,t,Counter())for q,t in ((h,b),(h,p))]
            check(goal[0] and not wrong[0],'insensitive test')
            truth.update(repr((goal,wrong,goal)).encode())
            for m,c in cs.items():
                direct=actual(c,h,b,j)
                snap=c.read(OWNER,SIZE)
                predicted=actual(c,h,p,j)
                predicted_state=c.read(OWNER,SIZE)
                correct=actual(c,h,snap,j)
                path=(direct,predicted,correct)
                hashes[m].update(repr(path).encode())
                if path!=(goal,wrong,goal):
                    issues.setdefault(hex(h),{}).setdefault(m,j)
                counts['corrected']+=correct==direct and predicted!=correct
                center=(0x9c,4)if h in (FLAT,COLUMN,RAN)else (0xcc,8)
                for k,size,label in ((0x160,8,'miss_point'),(*center,'miss_extent')):
                    partial=snap[:k]+predicted_state[k:k+size]+snap[k+size:]
                    z=actual(c,h,partial,j)
                    check(z==expected(h,partial,Counter())and z!=correct,'undetected partial restore')
                    counts[label]+=1
        total+=sum(c.calls for c in cs.values())
    return dict(summary=dict(roots=6,cases=6*n,windows=6*n,invocations=total,failures=sum(len(x)for x in issues.values())),
        differences=issues,hashes={k:t.hexdigest()for k,t in hashes.items()},expected=truth.hexdigest(),history=counts)
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
