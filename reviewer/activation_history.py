"""Actual 19-way selection through live constructors and effect allocation.
Correct a wrong character selection in the local arena and a separate profile-to-panel mismatch.
No image receives another image's output or a synthetic result for the selection or activation."""
import sys
sys.path[:0]=['/judge','/libpy']
from activation_probe import *
def both(seed,slot,j):
    case=sample(seed,j,PICK,slot)
    substitute=(slot+1+j%18)%19
    a=BEG[substitute];table,first,extra,*_,size=ACTORS[a]
    case['templates']=case['templates'].copy()
    item=next(iter(case['templates'].values()))
    for k in (first,extra):
        case['templates'][PATTERNS+k*WIDTH]=paint(item,0x28,k)
        case['rows'][3]=paint(case['rows'][3],SCRIPTS+4*k-ORIGIN,CODE)
    return case,case|dict(slot=substitute,start=a,new_table=table,allocated=size,panel_owner=1-case['panel_owner'])
def record(c,q):
    extra=[(OUTER,344),(c.addr[SIDES],120),(c.addr[SCENE],4),(BOARD+0x310,4),(0,4)]
    extra+=[(k,WIDTH)for k in q['templates']]
    for i in (0,1):
        player=PLAYER_A+0x10000*i
        extra.extend([(player+0x44,4),(player+0x68c,12),(player+0x20f4,4),(ENEMIES+256*i+0x4b78,4)])
    if c.heap:extra.append((c.heap,16))
    if c.ticket:extra.append((c.ticket,12))
    regs=c.regions+extra
    check(len({p for p,n in regs})==len(regs),'duplicate snapshot region')
    return tuple((p,c.read(p,n))for p,n in regs)
def restore(c,q,saved,skip=None):
    at=q['side']*0x120
    for p,b in saved:
        if p==skip:continue
        if p==STAT_A and skip in ('selection','panel'):
            off=at+(0xc if skip=='selection'else 0xc0)
            b=paint(b,off,get(c.read(p+off,4)))
        c.v.mem_write(p,b)
    reset_events(c)
    if skip is None:check(record(c,q)==saved,'incomplete rollback')
def invoke_gate(c,q):
    c.extent=q['allocated']
    reset_events(c)
    rows=[c.read(p,n)for p,n in c.regions]
    image=c.read(OUTER,344)
    good=c.call(READY,q['guard'],clobber=q['j'])&255
    check(good==int(q['active'])and not c.callsites and not c.bad,'eligibility mismatch')
    check([c.read(p,n)for p,n in c.regions]==rows,'unexpected eligibility edit')
    # Empty scene input is intentionally covered via a direct low-level call, separately counted.
    out=raw(c,q,inspect,(rows,image))
    return out
def trial(c,q,alternate,tally):
    place(c,q);start=record(c,q)
    actual=invoke_gate(c,q);end=record(c,q)
    restore(c,q,start)
    profile=STAT_A+q['side']*0x120
    c.write(profile+12,word(alternate['slot']));c.write(profile+0xc0,word(alternate['panel_owner']))
    bad=invoke_gate(c,alternate)
    check(actual[3][0]!=bad[3][0]and actual[0][-1]!=bad[0][-1],'same actor after wrong selection')
    restore(c,q,start,'selection')
    missing=invoke_gate(c,alternate|dict(panel_owner=q['panel_owner']))
    # Recreate the wrong prediction to isolate the second omitted field.
    if q['active']:
        restore(c,q,start)
        c.write(profile+12,word(alternate['slot']));c.write(profile+0xc0,word(alternate['panel_owner']))
        check(invoke_gate(c,alternate)==bad,'prediction not reproducible')
    check(actual[3][0]!=missing[3][0],'missing character not detected')
    tally['omitted_selection']+=1
    panel=b''
    if q['active']:
        restore(c,q,start,'panel')
        late=invoke_gate(c,q|dict(panel_owner=alternate['panel_owner']))
        check([e for e in actual[1]if e[0]=='panel']!=[e for e in late[1]if e[0]=='panel'],'wrong panel undetected')
        panel=trace_hash(late);tally['omitted_panel']+=1
    restore(c,q,start,GEN)
    stale=invoke_gate(c,q)
    check(get(actual[0][-1],16+0x7c)!=get(stale[0][-1],16+0x7c),'stale generation ignored')
    tally['omitted_generation']+=1
    random_miss=b''
    if actual[1].count(('next',4)):
        restore(c,q,start,c.addr[RNG4])
        drift=invoke_gate(c,q)
        check(drift[0][5]!=actual[0][5],'RNG4 rollback not observed')
        random_miss=trace_hash(drift);tally['omitted_rng4']+=1
    restore(c,q,start);clean=invoke_gate(c,q)
    check(clean==actual and record(c,q)==end,'forecast correction did not recover')
    tally['restored']+=1
    return b''.join(map(trace_hash,[actual,bad,missing,stale,clean]))+random_miss+panel
def history(seed,n):
    plan,cpus=start();totals=Counter();hs={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():initialize(c,plan)
    for i in range(19):
        for j in range(n):
            q,b=both(seed+'/'+str(i),i,j)
            totals['index_'+str(i)]+=1
            totals['attached']+=int(q['active']);totals['replaced']+=int(q['existing'])
            totals['different_side']+=q['active']and q['side']!=q['panel_owner']
            for m,c in cpus.items():
                try:x=trial(c,q,b,totals)
                except Exception as e:raise ValueError((m,i,j,str(e),c.visits,c.callsites[-4:]))from e
                if m=='R':ref=x
                check(ref==x,'cross-image discrepancy')
                hs[m].update(x)
    windows=n*19
    check(totals['restored']==totals['omitted_selection']==totals['omitted_generation']==windows*3,'incomplete negative controls')
    check(totals['omitted_panel']==totals['attached']*3 and totals['omitted_rng4']and totals['different_side']and totals['replaced'],'missing paths')
    out={m:v.hexdigest()for m,v in hs.items()}
    return dict(summary=dict(cases=windows,windows=windows,roots=2,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
         history=totals,hashes=out,expected=out['R'],differences={},
         domain='Non-null selection entries 0..18. Check eligibility, then test direct gate invocation even for a detached display. Original OS, allocation and deletion terminals. No attack update frames, rendered output, heap reuse or full battle claim.')
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
