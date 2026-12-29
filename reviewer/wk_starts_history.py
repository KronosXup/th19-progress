"""Two-step startup and duration snapshot, using only each image's own saved buffers.
The real factory's inlined charge publication is also exercised by the separate parent run."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_starts_probe import *
def case(c,q,h,tally):
    arrange(c,q)
    addresses=[*c.regions,(c.addr[SCENE],4),(c.addr[SIDES],120),(0,4)]
    addresses.extend((p,WIDTH)for p in q['templates'])
    for i in (0,1):
        who=PLAYER_A+i*0x10000
        addresses.extend([(who+0x44,4),(who+0x68c,12),(who+0x20f4,4)])
    def snap():return tuple(c.read(p,n)for p,n in addresses)
    def restore(saved,skip=None):
        if skip is not None:surviving=c.read(skip,4)
        for (p,n),data in zip(addresses,saved):c.v.mem_write(p,data)
        if skip is not None:c.v.mem_write(skip,surviving)
        else:check(snap()==saved,'lost owner state')
    def run(a):
        clear(c)
        out,w=fire(c,a,q,[c.read(p,n)for p,n in c.regions])
        if c.mode=='R':w,_=service_writes(w,c.os)
        return trace_hash(out)+hashlib.sha256(repr(w).encode()).digest()
    first=snap();start=run(h);mid=snap();amount=rd(c,CLOCK_OWNER+4)
    action=run(CHARGE);end=snap()
    check(rd(c,CLOCK_OWNER+0xb0)==amount and not rd(c,CLOCK_OWNER+0xb4),'published duration')
    restore(mid);check(run(CHARGE)==action and snap()==end,'midpoint')
    tally['midpoint']+=1
    restore(first)
    rate=STAT_A+0x120*q['side']+0x90
    c.write(rate,word(0 if amount else 100))
    wrong=run(h);completed=run(CHARGE)
    check(start!=wrong and action!=completed and rd(c,CLOCK_OWNER+0xb0)!=amount,'rate prediction')
    restore(mid,CLOCK_OWNER+4)
    missed=run(CHARGE)
    check(missed!=action and rd(c,CLOCK_OWNER+0xb0)!=amount,'omitted duration was not detected')
    tally['omitted_duration']+=1
    restore(first,GEN)
    late=run(h)
    check(late!=start and get(mid[OWNER],16+0x78)!=rd(c,CLOCK_OWNER+0x78),'stale animation generation')
    tally['omitted_generation']+=1
    restore(first);check(run(h)==start and snap()==mid and run(CHARGE)==action and snap()==end,'recovery failed')
    tally['corrected']+=1
    return hashlib.sha256(b''.join((start,action,wrong,completed,missed,late))).digest()
def history(seed,n):
    plan,cs=start();stats=Counter();digests={m:hashlib.sha256()for m in cs}
    for c in cs.values():prepare_case(c,plan)
    for h in ROLES:
        for j in range(n):
            q=initialize_case(seed,j,h)
            for m,c in cs.items():
                try:s=case(c,q,h,stats)
                except Exception as ex:raise ValueError(f'{h:x} {m} {j} {ex}')from ex
                digests[m].update(s)
                if m=='R':ref=s
                else:check(s==ref,'cross-role history')
    sums={k:v.hexdigest()for k,v in digests.items()};check(len(set(sums.values()))==1,'rollback checksum')
    return dict(summary=dict(cases=n*len(ROLES),windows=n*len(ROLES),invocations=sum(c.calls for c in cs.values()),roots=len(ROLES)+1,failures=0),
        history=stats,expected=sums['R'],hashes=sums,differences={})
if __name__=='__main__':
    check(sys.argv[3]=='history','wrong run')
    print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
