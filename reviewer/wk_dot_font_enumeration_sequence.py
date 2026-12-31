"""Actual repeated callbacks stopped at their real continuation return, no GDI host claim."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_font_enumeration_probe import *
def run(seed,n):
    plan,cs=start();r=keyed(seed,'font callback sequence');stats={m:Counter()for m in cs};d={m:hashlib.sha256()for m in cs};bad={}
    for c in cs.values():setup(c,plan)
    for j in range(n):
        names=[list(WANT[:-1])+[0],[],list(WANT)+[65],list(WANT)+[0,66],list(WANT)]
        # Each sequence covers first hit at 0..3, or no matching descriptor.
        pos=j%5
        names=[[i+65,0,r.getrandbits(16)]for i in range(4)]
        if pos<4:names[pos]=list(WANT)+[0,r.getrandbits(16)]
        input0=[fixture(r,a)for a in names];prior=[0,1,0xffffffff][j%3]
        wanted=[];current=prior
        for name,(blob,opt)in zip(names,input0):
            yes=hit(name);current=1 if yes else current;wanted.append((int(not yes),current,((0,4,1),)if yes else ()))
            if yes:break
        for m,c in cs.items():
            state=prior;row=[]
            for ix,((blob,opt),name)in enumerate(zip(input0,names)):
                got,_,_=run_case(c,blob,opt,state,hit(name),j+ix);state=got[1];row.append(got[:3]);stats[m]['calls']+=1
                if got[0]==0:stats[m]['stops']+=1;break
            else:stats[m]['exhausted']+=1
            if row!=wanted:bad.setdefault(hex(H),{}).setdefault(m,dict(first=j,failures=0))['failures']+=1
            d[m].update(repr(row).encode())
    actual={m:c.calls for m,c in cs.items()};check(all(stats[m]['calls']==v for m,v in actual.items()),'actual continuation counts')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(actual.values()),failures=len(bad)),differences=bad,details=dict(actual=actual,paths={m:dict(v)for m,v in stats.items()},hashes={m:v.hexdigest()for m,v in d.items()},scope='Actual callback continuation, stateful flag and first-hit termination using bounded independent caller fixture; Windows API execution not claimed.'))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
