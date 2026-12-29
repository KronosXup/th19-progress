"""Rewind the actual EX clients across admission and the next call.
Each CPU uses its own returned snapshot, including queues, idle and active actors, RNG and UI state."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_excast_probe import *
def prepare(seed,j,h):
    src,g,q=fixture(seed,j,h);side=q['side'];v=list(src)
    def setp(k,at,x):v[k]=paint(v[k],at,x)
    if h==RAN:setp(13,SELF-LOCAL+0xf0,0)
    if h==PL:setp(13,SELF-LOCAL+0xdc,0)
    if h==MAM:
        for offset,val in ((0x68,2),(0x6c,2),(0x74,3)):setp(23,0x120*side+offset,val)
    return tuple(v),g,q
def window(c,b,g,q,counts):
    h=q['h'];side=q['side'];k=SELF-LOCAL;meter=side*0x120
    def step(rows):
        result,w=run(c,rows,g,q)
        if c.mode=='R':w,_=service_writes(w,c.os)
        return result[0],result[2],trace_hash(result)+hashlib.sha256(repr(w).encode()).digest()
    first,ret,trace=step(b)
    check(ret==0,'first admission')
    final,again,later=step(first)
    check(again=={MAR:0,RAN:1,PL:MASK,MAM:1}[h],'second admission')
    check(step(first)==(final,again,later),'midpoint drift')
    counts['midpoint']+=1
    bad=list(b)
    if h==MAR:bad[13]=paint(bad[13],k+20,get(bad[13],k+20)^4)
    if h==RAN:bad[13]=paint(bad[13],k+0xf0,1)
    if h==PL:bad[13]=paint(bad[13],k+0xdc,1)
    if h==MAM:bad[23]=paint(bad[23],meter+0x68,3)
    forecast,wrong,digest=step(tuple(bad))
    check(digest!=trace and forecast!=first and (h==MAR or wrong!=ret),'prediction insensitive')
    fix=step(b)
    check(fix==(first,ret,trace) and step(fix[0])==(final,again,later),'recovery')
    counts['corrected']+=1
    def leave(group,at,size,name,source):
        bad=list(b)
        old=bad[group][at:at+size];borrowed=source[group][at:at+size]
        check(old!=borrowed,'unchanged control '+name)
        bad[group]=bad[group][:at]+borrowed+bad[group][at+size:]
        check(step(tuple(bad))[2]!=trace,'missing field undetected '+name)
        counts[name]+=1
    if h==MAR:leave(13,k+20,4,'miss_flags',forecast)
    if h==RAN:leave(13,k+0xec,20,'miss_duration',first)
    if h in (PL,MAM):leave(2,0,4,'miss_generation',first)
    if h==MAM:
        leave(20+side,0,4,'miss_region',first)
        leave(23,meter+0x68,8,'miss_counters',first)
    if h==PL:leave(13,k+0xdc,4,'miss_admission',first)
    return trace+later+digest
def history(seed,n):
    plan,cs=start();counts=Counter();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():configure(c,cs['R'].img,plan)
    for h in TABLES:
        for j in range(n):
            b,g,q=prepare(seed,j,h)
            for m,c in cs.items():
                try:r=window(c,b,g,q,counts)
                except Exception as ex:raise ValueError((hex(h),m,j,str(ex)))from ex
                hashes[m].update(r)
                if m=='R':ref=r
                check(ref==r,'different replay')
    actual={m:x.hexdigest()for m,x in hashes.items()}
    return dict(summary=dict(cases=4*n,windows=4*n,invocations=sum(c.calls for c in cs.values()),roots=4,failures=0),
      hashes=actual,expected=actual['R'],history=counts,differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
