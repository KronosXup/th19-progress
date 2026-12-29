"""A live trajectory starts at an already constructed side attack. There is no actor creation here.
Use each object's own table for activation and forwarding to the actual release paths.
Run the standalone strength snapshot observed in the inlined owner transition.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from deployment_probe import *
def buffers(c):return [c.read(p,n)for p,n in c.regions]
def snap(c,q):
    extra=[(c.addr[SIDES],120),(c.addr[SCENE],4),(0,4)]
    extra.extend((p,WIDTH)for p in q['templates'])
    if c.ticket:extra.append((c.ticket,12))
    for k in (0,1):
        base=PLAYER_A+0x10000*k
        extra.extend(((base+0x44,4),(base+0x68c,12),(base+0x20f4,4)))
    all_regions=c.regions+extra
    check(len({p for p,n in all_regions})==len(all_regions),'duplicate region')
    return tuple((p,c.read(p,n))for p,n in all_regions)
def rewind(c,q,original,skip=None):
    if skip=='handle':previous=c.read(CLOCK_OWNER+0x78,4)
    for p,d in original:
        if p==skip:continue
        if p==BASE and skip=='handle':d=d[:16+0x78]+previous+d[16+0x7c:]
        c.v.mem_write(p,d)
    clear(c)
    if skip==None:check(snap(c,q)==original,'restore mismatch')
def call(c,a,q):
    clear(c)
    return invoke(c,a,q,buffers(c))
def timeline(c,a,q):
    state=call(c,a,q)
    save=call(c,0x4ed580,q)
    obj=save[0][OWNER]
    check(get(obj,16+0xb0)==get(obj,16+4)and get(obj,16+0x88)==get(save[0][STATS],q['side']*0x120+0x24),'duration transition')
    return state,save
def end(c,q,omitted=False):
    step=call(c,0x418490,q)
    idx=q['attack'];v=STARTS[idx];d=desc(q['width'])
    closer={0x41ed00:0x41f3e0,0x428d60:0x4298c0}.get(idx,0x418420)
    actual=[e for e in step[1] if e[0]in ('retire','drop','destroy','panel','release')]
    intended=[('retire',CLOCK_OWNER,0x418490),('retire',CLOCK_OWNER,closer),('drop',CLOCK_OWNER,d,0),('destroy',CLOCK_OWNER)]
    if q['active']:intended.append(('panel',BOARD+16+0x6c*q['side']))
    intended.append(('release',0x4633ed,CLOCK_OWNER,0))
    check(actual==intended,'retirement call order '+repr(actual))
    ob=step[0][0]
    check(get(ob,mark(4)+0x578)==1 and get(ob,mark(6)+0x578)==int(not omitted),'retirement state')
    check(get(ob,mark(4)+0x454)==1,'emission did not receive stop')
    if not omitted:check(get(ob,mark(6)+0x454)==1,'main did not receive stop')
    for k in range(len(extra_keys(idx))):check(get(ob,mark(ORDER[2+k])+0x454)==1,'missing follow signal')
    check([e[0:2]for e in step[1]if e[0]in ('enter','leave')and e[1]==2]==[('enter',2),('leave',2)],'release lock order')
    return step
def correct(c,a,q,stats):
    arrange(c,q)
    start=snap(c,q)
    attack,progress=timeline(c,a,q)
    active=snap(c,q);stop=end(c,q);final=snap(c,q)
    original=trace_hash(attack)+trace_hash(progress)+trace_hash(stop)
    seen=attack[0][OWNER];level=get(progress[0][STATS],q['side']*0x120+0x24)
    # Make a different forecast before starting. No code under test sees a reference result.
    rewind(c,q,start)
    wrong=0 if level>=1250 else 2500
    c.write(STAT_A+q['side']*0x120+0x24,word(wrong))
    x=fbits(1 if single(q['velocity'])<=0 else -1)
    c.write(PLAYER_A+q['side']*0x10000+0x20f4,word(x))
    alternative=q|{'velocity':x}
    guessed,middle=timeline(c,a,alternative);predicted=end(c,alternative)
    check(get(guessed[0][OWNER],16+0xcc)!=get(seen,16+0xcc),'forecast failed to change scale')
    predicted_hash=trace_hash(guessed)+trace_hash(middle)+trace_hash(predicted)
    check(predicted_hash!=original,'indistinguishable forecasts')
    rewind(c,q,start,STAT_A)
    lost=call(c,a,q)
    check(get(lost[0][OWNER],16+0xcc)!=get(seen,16+0xcc),'undetected meter drift')
    stats['omitted_strength']+=1
    rewind(c,q,start,GEN)
    changed=call(c,a,q)
    check(get(changed[0][OWNER],16+0x78)!=get(seen,16+0x78),'undetected handle generation')
    stats['omitted_generation']+=1
    rng=b''
    if attack[1].count(('next',4)):
        rewind(c,q,start,c.addr[RNG4])
        stale=call(c,a,q)
        check(stale[0][5]!=attack[0][5],'undetected RNG4 divergence')
        rng=trace_hash(stale);stats['omitted_rng4']+=1
    rewind(c,q,start)
    replay=timeline(c,a,q)
    check(replay==(attack,progress) and snap(c,q)==active,'initial correction')
    stats['entry_restored']+=1
    check(end(c,q)==stop,'different retirement')
    rewind(c,q,active,'handle')
    missing=end(c,q,True)
    check(missing!=stop,'cleared identifier did not affect retirement')
    stats['omitted_handle']+=1
    rewind(c,q,active)
    check(end(c,q)==stop and snap(c,q)==final,'active correction')
    stats['path_restored']+=1
    return original+predicted_hash+trace_hash(lost)+trace_hash(changed)+trace_hash(missing)+rng
def history(seed,count):
    plan,cpus=start()
    for c in cpus.values():prepare(c,plan)
    stats=Counter();sums={m:hashlib.sha256()for m in cpus}
    for a in STARTS:
        for j in range(count):
            q=initialize_case(seed,j,a)
            for m,c in cpus.items():
                try:out=correct(c,a,q,stats)
                except Exception as e:raise ValueError((m,hex(a),j,str(e),c.callsites[:10]))from e
                if m=='R':ref=out
                check(out==ref,'timeline disagreement')
                sums[m].update(out)
            stats[hex(a)]+=1;stats['four'if extra_keys(a)else'two']+=1;stats['with_panel']+=int(q['active'])
    n=count*len(STARTS);hashes={m:s.hexdigest()for m,s in sums.items()}
    check(stats['omitted_rng4']and all(stats[k]==3*n for k in ['entry_restored','path_restored','omitted_generation','omitted_handle','omitted_strength']),'missing controls')
    return dict(summary=dict(roots=len(STARTS)+2,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
         history=stats,hashes=hashes,expected=hashes['R'],differences={},
         domain='Activation -> strength snapshot -> slot 5 -> slot 4 -> release with optional panel refresh. No constructor or frame update in these windows. Reference OS imports and heap terminals modeled.')
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
