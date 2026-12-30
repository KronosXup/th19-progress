"""Rotate the current card, restore the previous real list and validate child pose replay."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_card_views_probe import *
def window(c,before,j):
    data,pool,tables=before
    c.write(WATCH,data);c.v.mem_write(POOL,pool);c.v.mem_write(TABLE,tables)
    own=(c.read(WATCH,MEM),c.read(POOL,END),c.read(TABLE,len(tables)))
    check(own==before,'bad input snapshot')
    def run(s):
        want=projected(s,ROTATE)
        got=play(c,ROTATE,j,s)
        check(got==want[:4] and got[3]==1 and want[4]['posed']>0,'missing refresh')
        return got
    correct=run(own)
    previous=paint(data,0x80,get(correct[0],0x80))
    stale=run((previous,pool,tables))
    check(correct[0]!=stale[0],'missing current-card state')
    first_steps=correct[2]
    _,_,pos,frame=next(x for x in first_steps if x[0]=='pose')
    k=pos-POOL
    wrong=paint(pool,k+0x1c,2)
    lost=run((data,wrong,tables))
    check(lost[2]!=first_steps and lost[1]!=correct[1],'undetected bank omission')
    again=run(own)
    check(again==correct,'replay mismatch')
    return hashlib.sha256(encode(again)).digest()
def direct(seed,n):
    plan,cpu=start();traces={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():setup(c,ROTATE)
    hist=Counter()
    for j in range(n):
        data,pool,tables=generate(seed,10*j+6+j%3)
        d=bytearray(data)
        p=get(d,0x20)
        put(d,0x80,p-0xc)
        while p:
            put(d,p-WATCH-12+0x54,8);p=get(d,p-WATCH+4)
        before=bytes(d),pool,tables
        for m,c in cpu.items():
            traces[m].update(window(c,before,j))
            hist.update(['stale_selection','stale_resource','restored'])
    dig={m:v.hexdigest()for m,v in traces.items()}
    check(len(set(dig.values()))==1,'history diverged')
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),
        history=hist,expected=dig['R'],hashes=dig,differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
