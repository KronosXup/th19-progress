"""Rollback through a real firing frame and a cooldown transition.
All three machines build and restore their own snapshots and take independent forecasts."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_abi_ex_companions_probe import *

def prepare_window(seed,j,a):
    initial,call=make(seed,j,a)
    b=bytearray(initial[0])
    def w(p,x):set4(b,p,x)
    # A shot is due now. The selected group and the eventual reset both depend on this state.
    w(ROLE+0x88,8);w(ROLE+0x8c,9);w(ROLE+0x90,fbits(9.));w(ROLE+0x98,(j//2)&1)
    w(ROLE+0xf0,1);w(ROLE+0xdc,1);w(ROLE+0xfc,j&1)
    w(ROLE+0xd8,3);w(PLAYER+0x2238,BANK)
    w(METER+0x1c,0);w(METER+0x38,32);w(METER+0x3c,0)
    for k in range(16):
        w(BANK+0xf0+k*4,RULES);w(OTHER+0xf0+k*4,SPECS)
    for off,value in ((0,0),(1,0),(0x28,0),(0x32,0),(120,255)):b[RULES-BASE+off]=value
    b[RULES-BASE+0x29]=1;w(RULES+0x38,0)
    return (bytes(b),initial[1],initial[2],1.,0),call

def history_window(c,initial,call,a,j):
    c.booted=False
    load_case(c,initial)
    c.booted=True
    side=load4(initial[0],ROLE+0xcc)
    initial_pool=execute(c,BOOT,dict(ecx=POOL,args=(side,),clobber=j))
    check(rd(c,FREE+4)==POOL and rd(c,ACTIVE+4)==0 and rd(c,SERIAL)==1,'fresh pool')
    origin=initial_pool[0]
    boot=hashlib.sha256(origin[0]+repr(initial_pool[3]).encode()).digest()
    def frame(k,wrong=False):
        charge=rd(c,METER+28)
        c.write(METER+28,word(charge+(0 if wrong else (122,280,105)[k])))
        out=execute(c,a,call)
        order=projection(out) if c.mode=='R'else out[3]
        mark=digest(out)+hashlib.sha256(repr((order,out[5])).encode()).digest()
        return out[0],out[1],mark
    first=frame(0)
    check(any(t[0]=='submit'for t in first[1]) and any(t[0]=='start'for t in first[1]),'missing production')
    check(rd(c,FREE+4)==POOL+SLOT_WIDTH and rd(c,ACTIVE+4)==POOL and rd(c,POOL+16)==1,'shot not live')
    second=frame(1);third=frame(2)
    if a==ORIN:check(rd(c,ROLE+0xf0)==0 and rd(c,ROLE+0x8c)==MASK,'cooldown')
    load_case(c,first[0])
    check(frame(1)==second and frame(2)==third,'intermediate restoration failed')
    load_case(c,origin)
    forecast=frame(0,True)
    check(forecast[1]!=first[1] and forecast[0]!=first[0],'unobserved charge forecast')
    load_case(c,origin)
    check(frame(0)==first and frame(1)==second and frame(2)==third,'counterfactual correction')
    # Leave only future random state behind. The new arguments seen by slot 10 must differ.
    load_case(c,(origin[0],third[0][1],*origin[2:]))
    missing=frame(0)
    requests=lambda r:[e for e in r[1]if e[0]=='submit']
    draws=lambda r:[e[1] for e in r[1] if e[0]=='draw']
    check(draws(missing) and draws(missing)!=draws(first),'stale random state invisible')
    masked=None
    if requests(missing)==requests(first):
        check(a==PL15 and len(requests(first))==1,'unexpected same request')
        x,y=struct.unpack_from('<ff',bytes.fromhex(requests(first)[0][2]),12)
        check(abs(x)==150. and y in (0.,448.),'cannot explain same position by both clamps')
        masked=dict(case=j,x=x,y=y,before=draws(first),stale=draws(missing))
    # Keep all edge inputs. Also force a second, non-saturating control for every PL15 window.
    if a==PL15:
        centered=bytearray(origin[0])
        set4(centered,RIVAL+0x68c,fbits(0.))
        set4(centered,RIVAL+0x690,fbits(224.))
        center=(bytes(centered),*origin[1:])
        load_case(c,center)
        inside=frame(0)
        load_case(c,(center[0],third[0][1],*center[2:]))
        stale=frame(0)
        check(draws(inside)==draws(first) and draws(stale)==draws(missing),'changed RNG stream')
        check(requests(stale)!=requests(inside),'stale RNG undetected at interior position')
        for sample in (inside,stale):
            x,y=struct.unpack_from('<ff',bytes.fromhex(requests(sample)[0][2]),12)
            check(-150.<x<150. and 0.<y<448.,'saturated interior request')
        load_case(c,center)
        check(frame(0)==inside,'centered replay failed')
        boot+=inside[2]+stale[2]
    # Lose just a single branch value. The first different schedule must be observable.
    miss=bytearray(origin[0])
    if a==ORIN:set4(miss,ROLE+0xf0,0)
    else:set4(miss,ROLE+0xd8,4)
    load_case(c,(bytes(miss),*origin[1:]))
    alternate=frame(0)
    schedules=lambda r:[e for e in r[1]if e[0]=='schedule']
    check(schedules(first) and schedules(alternate)!=schedules(first),'stale group undetected')
    load_case(c,origin);check(frame(0)==first,'restore after negative controls')
    return boot+b''.join(t[2]for t in (first,second,third,forecast,missing,alternate)),masked
def history(seed,n):
    plan,cs=start()
    for c in cs.values():arm(c,plan)
    diag={};failures={}
    for a in roots(plan):
        hashes={m:hashlib.sha256()for m in cs};masked=[]
        for j in range(n):
            state,call=prepare_window(seed,j,a)
            for m,c in cs.items():
                try:record=history_window(c,state,call,a,j)
                except Exception as e:raise ValueError(f'{hex(a)}/{m}/{j} {e}')from e
                if m=='R':expected=record
                check(record==expected,'replay divergence')
                hashes[m].update(record[0])
                if m=='R' and record[1]:masked.append(record[1])
        diag[hex(a)]=dict(hashes={m:d.hexdigest()for m,d in hashes.items()},windows=n,
                            negative_random=n,negative_group=n,wrong_charge=n,
                            original_changed_requests=n-len(masked),saturated_same_requests=masked,
                            interior_changed_requests=n if a==PL15 else 0)
    # Keep both raw digests alongside their aggregate for the auxiliary ledger.
    combined={m:hashlib.sha256(b''.join(bytes.fromhex(diag[h]['hashes'][m]) for h in sorted(diag))).hexdigest()for m in 'RAB'}
    check(set(diag)=={hex(ORIN),hex(PL15)}and all(len(set(v['hashes'].values()))==1 for v in diag.values()),'different replay')
    return dict(additional_credit=0,hashes=combined,expected=combined['R'],summary=dict(cases=n*len(diag),windows=n*len(diag),roots=len(diag),
                           invocations=sum(c.calls for c in cs.values()),failures=0),history=diag,differences=failures)
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
