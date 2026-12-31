import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_drop_area_probe import *
def replay(seed,n):
    plan,cs=start();dig={m:hashlib.sha256()for m in cs}
    for c in cs.values():attach(c)
    for j in range(n):
        addr=DATA+0x30000+(j%41)*248;raw=keyed(seed,'replay'+str(j)).randbytes(SIZE+32)
        prev=None
        for m,c in cs.items():
            trail=[]
            for k in range(3):
                before=raw if k==0 else c.read(addr-16,SIZE+32)
                if k==2:
                    p=bytearray(before);put(p,16+0xc4,0xffffffff);put(p,16+0xcc,fbits(-9.));before=bytes(p)
                trail.append(reset(c,j*3+k,addr,before))
            if m=='R':prev=trail
            else:check(trail==prev,'actual reset repeat')
            dig[m].update(repr(trail).encode())
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),differences={},details=dict(hashes={m:x.hexdigest()for m,x in dig.items()},actual={m:dict(c.stats)for m,c in cs.items()}))
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
