"""Audit every valid character index, with zeroing, allocator, templates, handles,
both clocks, default axes, sound queue, cap updates and panel ownership observed."""
import sys
sys.path[:0]=['/judge','/libpy']
from markers_trace import *
SET,SPEND,INCREMENT,GAIN=0x537820,0x537af0,0x537b90,0x537c30
METHODS=(SET,SPEND,INCREMENT)
def update_panel(i,ctrl,stats,hud):
    active=bound(signed(get(stats,0x120*i+0x68)),10)
    partial=bound(signed(get(stats,0x120*i+0x6c)),10)
    put(stats,0x120*i+0x68,active);put(stats,0x120*i+0x6c,partial)
    out=[('panel',BOARD+16+0x6c*i)]
    def send(n,code):out.append(('immediate',get(hud,16+0x6c*i+0x1c+4*n),code))
    for k in range(active):send(k,20);send(k,2)
    if get(ctrl,256*i+0x18)==1 and active<7:send(active,7);active+=1
    if partial and active<7:send(active,2);send(active,17+partial);active+=1
    while active<7:send(active,3);active+=1
    return out
def rates(q,stats):
    tab,id1,id2,base,factor,x,y,v,w,size=ACTORS[q['start']]
    i=q['side']*0x120
    def clamp(off,high):
        count=bound(signed(get(stats,i+off)),high)
        put(stats,i+off,count)
        return count
    meter=clamp(0x24,2500);scale=clamp(0x90,200)
    power=max(int(f32(f32(meter/2500)*factor)),base)*scale//100
    if q['start']in SPECIAL:power=power*scale//100
    def maximum(gain,bias):
        if q['start']not in SPECIAL:return fbits(f32(f32(meter/2500)*gain)+bias)
        peak=f32(f32(meter*gain/4000)+bias)
        if q['start']==0x53fe30:
            extra=clamp(0x8c,200)
            return fbits(f32(peak*extra)/100)
        return fbits(peak)
    return power,maximum(x,y),maximum(v,w)if v else None
def inspect(c,q,rows,initial,after,result):
    a=q['start'];key=q['key'];side=q['side'];j=q['j'];created=key not in BEG
    tab,id1,id2,minimum,factor,_,_,other,_,width=ACTORS[a]
    check(result==(OBJECT if key in FAC else 0),'return')
    check(c.read(c.addr[SIDES],120)==q['actors']and all(c.read(p,WIDTH)==b for p,b in q['templates'].items()),'modified sources')
    check(initial[:16]==after[-1][:16]and after[-1][16+width:]==initial[16+width:],'width guard')
    check(after[6]==rows[6]and after[ROWS]==rows[ROWS],'clock or display')
    visits=[('begin',a,side)]
    if created:visits=[('factory',FAC[q['slot']],side),('resource',width,4),('allocate',width),('clear',width),('construct',)]+visits
    check(visits==c.visits,'allocation and dispatch order')
    if c.heap:
        bytes_used=(width+15)&~15 if created else 0
        check(c.read(c.heap,16)==word(OBJECT)+word(352)+word(bytes_used)+word(int(created)),'arena consumption')
    if c.ticket:
        check(c.read(c.ticket,12)==word(0 if q['existing']else CLOCK_OWNER)+word(200)+word(int(q['existing'])),'old storage ticket')
    check(c.releases==(['unsized']if q['existing']else[]),'old ownership')
    ctrl=bytearray(rows[CONTROLS]);status=bytearray(rows[CONDITIONS])
    metrics=bytearray(rows[STATS]);enemy=bytearray(rows[COUNTERS])
    gate=256*side;index=0x120*side;old=bytearray(rows[OWNER])
    notices=[]
    if q['existing']:
        put(old,16+0x78,0);put(old,16+0x7c,0)
        put(ctrl,gate+0x14,0);put(ctrl,gate+0x18,0)
        if q['active']:notices+=update_panel(side,ctrl,metrics,rows[ROWS])
    check(old==after[OWNER],'old object drift')
    if key==PICK:put(metrics,index+12,q['slot'])
    power,x,y=rates(q,metrics)
    before=bytearray(initial[16:16+width])if not created else bytearray(width)
    put(before,0,c.addr[tab]);put(before,0xc0,side);put(before,0xc4,c.addr[SIDES]+60*side)
    put(before,4,power);init_clock(before,8)
    if a not in SPECIAL:put(before,0xbc,0)
    before[0x30:0x3c]=q['spots'][side]
    if a==0x41b5c0:put(before,0x34,fbits(single(get(before,0x34))-160))
    if a==0x53dc50:put(before,0x34,0)
    f=side*512;flag=get(status,f+0x7c)
    if flag&1:
        if signed(get(status,f+0x28))>=60:
            put(status,f+0x80,0);put(status,f+0x7c,flag&~0x22)
        elif get(status,f+0x198)==1:put(status,f+0x7c,flag|0x20)
    put(enemy,side*256+0x4c,get(enemy,side*256+0x4c)+1)
    check(status==after[CONDITIONS] and enemy==after[COUNTERS],'bind side and status')
    check(after[QUEUED]==notice_result(c,rows[QUEUED]),'sound notification')
    events=c.callsites
    codes=[e for e in events if e[0]in ('notification','create','template','bind','amount')]
    sequence=[]if a in SPECIAL else [('bind',OBJECT,side)]
    sequence.append(('notification',49,0))
    offsets=[0x7c,0x78]+list((0x100,0x104)if a==0x4259e0 else extra_keys(a))
    high=get(rows[2])
    for count,off in enumerate(offsets):
        script=id1 if count==0 else id2;slot=ORDER[count];p=mark(slot)
        high=(high+1)&65535 or 1;token=high<<16|slot
        put(before,off,token)
        sequence +=[('create',ORIGIN,script,OBJECT+0x30 if not count else 0,0,MASK,0),('template',ORIGIN,ptr(slot),script)]
        check(get(after[0],p+0x4d8)==token and after[0][p+0x644] and get(after[0],p+0x4dc)==slot,'ticket generation')
        check(get(after[0],p+0x508)==GROUPS+32*q['meta']['pref'],'queue')
        check(after[0][p+0x614:p+0x620]==(before[0x30:0x3c]if not count else bytes(12)),'spawn origin')
    sequence.append(('amount',OBJECT,minimum,factor))
    check(sequence==codes,'activation protocol '+repr(codes[-5:]))
    check(get(after[1],4)==(0 if len(offsets)==4 else ptr(7)+0x634)and get(after[2])==high,'free list')
    check(get(after[3],0x238)==(get(rows[3],0x238)+len(offsets))&MASK,'factory calls')
    first=1 if a in SPECIAL or a in (0x417f10,0x418e60,0x41bf70,0x41d650)else 24
    ticks=20 if a in (0x41bf70,0x41d650)else power
    for base,level in [(0xc8,x),(0xf8,y)]:
        if level is None:continue
        put(before,base,fbits(first));put(before,base+4,level)
        if a not in SPECIAL:put(before,base+16,fbits(first))
        put(before,base+40,ticks);put(before,base+44,1 if a==0x53fe30 else 4)
        init_clock(before,base+20)
    pi=single(0x40490fdb);threshold=single(0x3dcccccd);vel=single(q['velocity'])
    direction=-1 if vel < -threshold else int(vel>threshold)
    if a==0x53fe30:put(before,0x130,fbits(-pi/2))
    if a==0x4259e0:put(before,0x48,0)
    if a==0x41bf70:put(before,0x4c,fbits(direction*f32(f32(pi/180)*6)-pi/2));put(before,0x48,fbits(1))
    if a in (0x41d650,0x41ed00,0x420c80):
        put(before,0x4c,fbits(-pi/2))
        if a==0x41d650:put(before,0x54,fbits(f32(pi/180)*5));put(before,0x74,get(before,0x74)|16)
        if a==0x420c80:put(before,0xfc,fbits(-pi/2))
    if a in (0x4228b0,0x427020,0x428d60,0x42a910,0x42bd50,0x42cf70):
        heading=fbits(direction*f32(f32(pi/180)*7))
        put(before,0x4c,heading);put(before,0x12c if other else 0xfc,heading)
    if key==PICK:
        put(ctrl,gate+0x14,OBJECT);put(ctrl,gate+0x18,1);init_clock(ctrl,gate+0x1c)
        put(before,0xb0,power);put(before,0xb4,0);put(before,0x88,get(metrics,index+0x24));put(before,0x8c,0);init_clock(before,0x9c)
        cap=bound(signed(get(metrics,index+0x74)),7)
        put(metrics,index+0x74,cap);put(metrics,index+0x68,bound(signed(get(metrics,index+0x68))-1,cap))
        if q['active']:notices+=update_panel(q['panel_owner'],ctrl,metrics,rows[ROWS])
    check(metrics==after[STATS],'profile delta '+str(mismatch(metrics,after[STATS])))
    check(ctrl==after[CONTROLS],'control delta '+str(mismatch(ctrl,after[CONTROLS])))
    check(notices==[e for e in events if e[0]in ('immediate','panel')],'different panel sequence')
    fresh=after[-1][16:16+width]
    check(fresh==before,'new actor '+hex(a)+' offset '+str(mismatch(before,fresh)))
    for ix in (3,4):
        current=bytearray(rows[ix+1]);seed=get(current,4)
        for _ in range(events.count(('next',ix))):
            seed=seed*48271%2147483647;put(current,4,seed);put(current,20,seed)
        check(current==after[ix+1],'stream progression')
    if a==0x53fe30:
        writes=[t for t in c.effects if t[0] in (8,12,16)]
        check(writes[-3:]==[(12,4),(16,4),(8,4)],'incorrect initial clock order')
def queued(c,initial,times):
    d=bytearray(initial)
    for _ in range(times):
        for k in range(12):
            p=28+520*k;item=signed(get(d,p))
            if item==46:
                n=get(d,p+4)
                if n<60:put(d,p+4,n+1);put(d,p+8+4*n,0)
                break
            if item<0:
                put(d,p,46);put(d,p+4,1);put(d,p+8,0)
                ticks=struct.unpack('<h',c.read(c.addr[DESCRIPTOR]+20*46,2))[0]
                put(d,0x1a84+24*46+4,ticks)
                break
    return bytes(d)
def profile_case(c,q,key,amount):
    side=q['side'];d=side*0x120
    rows,initial=place(c,q)
    profile=bytearray(rows[STATS]);ctrl=rows[CONTROLS]
    cap=bound(signed(get(profile,d+0x74)),7);put(profile,d+0x74,cap)
    count=signed(get(profile,d+0x68));partial=signed(get(profile,d+0x6c))
    triggers=[]
    def refresh():
        if q['active']:triggers.extend(update_panel(q['panel_owner'],ctrl,profile,rows[ROWS]))
    if key in (SET,SPEND):
        count=bound(amount if key==SET else count-1,cap)
        put(profile,d+0x68,count);refresh()
    elif count>=cap:put(profile,d+0x6c,0)
    else:
        triggers.append(('notification',46,0))
        partial+=1
        if partial>=3:
            partial=0;count+=1
            put(profile,d+0x68,count);put(profile,d+0x6c,0)
            triggers.append(('notification',46,0))
            refresh()
        else:put(profile,d+0x6c,partial)
        refresh()
    c.call(key,STAT_A+d,args=()if key==SPEND else (amount,),limit=350000,clobber=q['j'])
    check(not c.held and not c.bad and c.read(0,4)==word(MASK),'write boundary')
    check([e for e in c.callsites if e[0]in ('notification','immediate','panel')]==triggers,'unexpected panel signals')
    expected=queued(c,rows[QUEUED],sum(e[0]=='notification'for e in triggers))
    got=[c.read(p,n)for p,n in c.regions]
    check(got[STATS]==profile and got[QUEUED]==expected,'counter or notification')
    check(all(got[i]==b for i,b in enumerate(rows)if i not in (0,STATS,QUEUED)),'changed unrelated region')
    check(c.read(OUTER,344)==initial,'wrote actor')
    got.append(initial)
    # There is no new object or table on this path. Compare all its sentinel bytes.
    for i in range(2):
        for root,x in [(CONTROLS,256*i+0x3c),(ROWS,16+0x6c*i+0x68)]:
            check(get(got[root],x)==c.addr[SIDES]+60*i,'lost side')
            got[root]=paint(got[root],x,SIDES+60*i)
    got[OWNER]=paint(paint(got[OWNER],16,TABLE),16+0xc4,SIDES+60*side)
    return tuple(got),tuple(c.callsites),None
def run_cases(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():initialize(c,plan)
    for a in [*FRESH,*METHODS]:
        h=hex(a);row=plan['procedures'][h];hooks={};bad=0;stats=Counter()
        sums={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            p=c.addr[a];z=row['length'] if m=='R'else c.img.procs[p][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+z-1),z)
        for j in range(n):
            q=sample(seed,j,PICK if a in METHODS else a)
            for m,c in cpus.items():
                try:
                    if a in METHODS:x=profile_case(c,q,a,(-100,-1,0,1,3,6,7,10,100)[j%9])
                    else:x=raw(c,q,inspect)
                except Exception as e:raise ValueError((hex(a),j,m,q['slot'],str(e),c.visits,c.callsites[:7]))from e
                if m=='R':ref=x
                sums[m].update(trace_hash(x))
                if x!=ref:bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,delta=compare(ref,x)))
            stats['side_'+str(q['side'])]+=1
            stats['panel_'+str(int(q['active']))]+=1
            stats['rng4_calls']+=ref[1].count(('next',4))
            stats['create']+=sum(e[0]=='create'for e in ref[1])
            if a==PICK:
                stats['old_'+str(int(q['existing']))]+=1;stats['index_'+str(q['slot'])]+=1
                stats['other_visible']+=int(q['active']and q['panel_owner']!=q['side'])
        seen={}
        for m,c in cpus.items():
            token,size=hooks[m];c.v.hook_del(token);seen[m]=c.seen(a,size)
        digests={m:t.hexdigest()for m,t in sums.items()}
        obs[h]=dict(cases=n,failures=bad,models=row['details'].get('models',[]),paths=stats,hashes=digests,expected=digests['R'],
                    blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),
              failures=sum(v['failures']for v in obs.values())),observations=obs,differences=errors,system=cpus['R'].os)
if __name__=='__main__':print(json.dumps(run_cases(sys.argv[1],int(sys.argv[2]))))
