"""Restore the current selected actor, including the two- and four-animation variants."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_twin_probe import *
def window(c,h,q,stats):
    begin(c,h,q);at=CLOCK_OWNER if h==MAMI else OBJECT
    sites=[*c.regions,(c.addr[SCENE],4),(c.addr[SIDES],120),(0,4)]
    if h!=MAMI:sites.extend([(OUTER,344),(BOARD+0x310,4)])
    for i in range(2):
        p=PLAYER_A+0x10000*i
        sites.extend([(p+0x44,4),(p+0x68c,12),(p+0x20f4,4)])
        if h!=MAMI:sites.append((ENEMIES+256*i+0x4b78,4))
    sites.extend((k,WIDTH)for k in q['templates'])
    def snap():return tuple(c.read(p,n)for p,n in sites)
    def back(saved,leave=0):
        if leave:extra=c.read(leave,4)
        for (p,n),d in zip(sites,saved):c.v.mem_write(p,d)
        if leave:c.v.mem_write(leave,extra)
        else:check(snap()==saved,'incomplete restore')
    def activate():
        rows=[c.read(p,n)for p,n in c.regions]
        params=rows if h==MAMI else(rows,c.read(OUTER,344))
        output,w=run(c,h,q,params)
        if c.mode=='R':w,_=service_writes(w,c.os)
        return trace_hash(output)+hashlib.sha256(repr(w).encode()).digest()
    def meter():
        initial=bytearray(c.read(at,q['width']if h==MAMI else q['allocated']))
        duration=get(initial,4);value=rd(c,STAT_A+0x120*c.side+0x24)
        put(initial,0xb0,duration);put(initial,0xb4,0);put(initial,0x88,value);put(initial,0x8c,0)
        init_clock(initial,0x9c)
        reset_events(c);c.writes.clear()
        if h!=MAMI:c.regions.append((OUTER,344))
        try:z=perform(c,dict(addr=first.CHARGE,ecx=at,clobber=q['j']),1)
        finally:
            if h!=MAMI:c.regions.pop()
        check(z[2]==0 and not z[1]and c.read(at,len(initial))==initial,'changed charge')
        return hashlib.sha256(repr((c.writes,duration,value)).encode()).digest()
    entry=snap();ok=activate();mid=snap();timer=rd(c,at+4);publication=meter();final=snap()
    back(mid);check(meter()==publication and final==snap(),'midpoint');stats['midpoint']+=1
    back(entry);c.write(STAT_A+0x120*c.side+0x90,word(0 if timer else 100))
    wrong=activate();other=meter()
    check(wrong!=ok and other!=publication and rd(c,at+0xb0)!=timer,'rate had no effect')
    back(mid,at+4);miss=meter()
    check(miss!=publication and rd(c,at+0xb0)!=timer,'duration omission not detected');stats['omitted_duration']+=1
    back(entry,GEN);stale=activate()
    check(stale!=ok and rd(c,at+0x78)!=get(mid[OWNER if h==MAMI else len(c.regions)+3],16+0x78),'generation omission not detected');stats['omitted_generation']+=1
    back(entry);check(activate()==ok and snap()==mid and meter()==publication and snap()==final,'prediction replay');stats['corrected']+=1
    stats['four'if h in (MAMI,SUI)else'two']+=1
    return ok+publication+wrong+other+miss+stale
def history(seed,n):
    plan,cs=start();counts=Counter();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():connect(c,plan)
    for h in ROLES:
        for j in range(n):
            q=fixture(seed,j,h)
            for m,c in cs.items():
                try:r=window(c,h,q,counts)
                except Exception as ex:raise ValueError(f'{h:x} {m} {j} {ex}')from ex
                if m=='R':ref=r
                check(r==ref,'different path')
                hashes[m].update(r)
    all_hashes={m:v.hexdigest()for m,v in hashes.items()};check(len(set(all_hashes.values()))==1,'window agreement')
    return dict(summary=dict(roots=len(ROLES)+1,cases=n*len(ROLES),windows=n*len(ROLES),invocations=sum(c.calls for c in cs.values()),failures=0),
        hashes=all_hashes,expected=all_hashes['R'],history=counts,differences={})
if __name__=='__main__':
    check(sys.argv[3]=='history','history only')
    print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
