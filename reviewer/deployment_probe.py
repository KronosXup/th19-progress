"""Compare the complete active side, all ten owner widths, table slots and observed signal order."""
import sys
sys.path[:0]=['/judge','/libpy']
from deployment_inputs import *
def meters(rows,side):
    return (signed(get(rows[STATS],side*0x120+0x24)),signed(get(rows[STATS],side*0x120+0x90)))
def notice_result(c,initial):
    d=bytearray(initial)
    for k in range(12):
        p=28+520*k;item=signed(get(d,p))
        if item==49:
            n=get(d,p+4)
            if n<60:put(d,p+4,n+1);put(d,p+8+4*n,0)
            break
        if item<0:
            put(d,p,49);put(d,p+4,1);put(d,p+8,0)
            ticks=struct.unpack('<h',c.read(c.addr[DESCRIPTOR]+20*49,2))[0]
            put(d,0x1a84+24*49+4,ticks)
            break
    return bytes(d)
def activation(c,a,q,rows,after):
    tab,first,further,lo,hi,gain,bias,gain2,bias2,z=STARTS[a]
    side=q['side'];p=side*0x120
    data=bytearray(rows[OWNER]);status=bytearray(rows[CONDITIONS])
    stats=bytearray(rows[STATS]);enemies=bytearray(rows[COUNTERS])
    x,percent=meters(rows,side);x=bound(x,2500);percent=bound(percent,200)
    put(stats,p+0x24,x);put(stats,p+0x90,percent)
    units=int(f32(f32(x/2500)*hi))
    amount=max(lo,units)*percent//100
    put(data,16+4,amount);init_clock(data,16+8)
    put(data,16+0xbc,0);put(data,16+0xc0,side);put(data,16+0xc4,c.addr[SIDES]+60*side)
    data[16+0x30:16+0x3c]=q['spots'][side]
    z0=side*512
    flag=get(status,z0+0x7c)
    if flag&1:
        if signed(get(status,z0+0x28))>=60:
            put(status,z0+0x80,0);put(status,z0+0x7c,flag&~0x22)
        elif get(status,z0+0x198)==1:put(status,z0+0x7c,flag|0x20)
    put(enemies,256*side+0x4c,get(enemies,256*side+0x4c)+1)
    check(after[STATS]==stats and after[CONDITIONS]==status and after[COUNTERS]==enemies,'side effects')
    check(after[CONTROLS]==rows[CONTROLS] and after[QUEUED]==notice_result(c,rows[QUEUED]),'notification or shared control')
    check(after[ROWS]==rows[ROWS],'display modified at creation')
    high=get(rows[2]);ob=after[0];ev=c.callsites
    ids=(0x7c,0x78,*extra_keys(a));old_tokens=[get(rows[OWNER],16+k)for k in ids[1:]]
    expected=[('bind',CLOCK_OWNER,side),('notification',49,0)]
    for i,k in enumerate(ids):
        script=further if i else first
        if i:expected.append(('dispose',CLOCK_OWNER+k))
        expected.append(('create',ORIGIN,script,0 if i else CLOCK_OWNER+0x30,0,MASK,0))
        expected.append(('template',ORIGIN,ptr(ORDER[i]),script))
        high=((high+1)&65535)or 1
        handle=(high<<16)|ORDER[i]
        put(data,16+k,handle)
        at=mark(ORDER[i])
        check(get(ob,at+0x4d8)==handle and ob[at+0x644]==1 and get(ob,at+0x4dc)==ORDER[i],'slot identity')
        check(get(ob,at+0x508)==GROUPS+32*q['meta']['pref'],'slot queue')
        check(ob[at+0x614:at+0x620]==(bytes(12)if i else q['spots'][side]),'origin or follow position')
    expected.append(('amount',CLOCK_OWNER,lo,hi))
    selected=[e for e in ev if e[0] in ('bind','notification','dispose','create','template','amount')]
    check(selected==expected,'issue sequence '+repr(selected))
    check([e[2]for e in ev if e[0]=='lookup']==old_tokens,'handle disposal inputs')
    check(get(ob,mark(5)+0x578)==int(LIVE in old_tokens),'old handle retirement')
    check(all(sum(e[0]==k for e in ev)==len(ids)for k in ['take','run','position','attach']),'allocation call counts')
    next_node=0 if len(ids)==4 else ptr(7)+0x634
    check(get(after[1],4)==next_node and get(after[2])==high,'free list or generation')
    check(get(after[3],0x238)==(get(rows[3],0x238)+len(ids))&MASK,'issue counter')
    initial=1 if a in (0x417f10,0x418e60,0x41bf70,0x41d650)else 24
    frames=20 if a in (0x41bf70,0x41d650)else amount
    for off,v,b in [(0xc8,gain,bias),(0xf8,gain2,bias2)]:
        if not v:continue
        end=f32(f32(x/2500)*v)+b
        for shift,m in ((0,fbits(initial)),(4,fbits(end)),(16,fbits(initial)),(40,frames),(44,4)):put(data,16+off+shift,m)
        init_clock(data,16+off+20)
    pi=single(0x40490fdb);threshold=single(0x3dcccccd);vel=single(q['velocity'])
    direction=-1 if vel < -threshold else int(vel>threshold)
    if a==0x41bf70:
        turn=direction*f32(f32(pi/180)*6)-pi/2
        put(data,16+0x4c,fbits(turn));put(data,16+0x48,fbits(1))
    if a in (0x41d650,0x41ed00,0x420c80):
        put(data,16+0x4c,fbits(-pi/2))
        if a==0x41d650:
            put(data,16+0x54,fbits(f32(pi/180)*5))
            put(data,16+0x74,get(data,16+0x74)|16)
        if a==0x420c80:put(data,16+0xfc,fbits(-pi/2))
    if a in (0x4228b0,0x427020,0x428d60,0x42a910,0x42bd50,0x42cf70):
        turn=direction*f32(f32(pi/180)*7)
        put(data,16+0x4c,fbits(turn));put(data,16+(0x12c if gain2 else 0xfc),fbits(turn))
    if a==0x420c80:
        t=c.load_order.index(('w',0xfc));check(c.load_order[t+1]==('r',0xc4),'heading/side order')
    for off in ([0xf0,0x120]if gain2 else[0xf0])if frames!=20 or a not in (0x41bf70,0x41d650)else[]:
        t=c.load_order.index(('w',off));check(c.load_order[t-1]==('r',4),'duration publication order')
    check(after[OWNER]==data,'start field '+str(mismatch(after[OWNER],data)))
def panel(c,q,ctrl,stats,display):
    i=q['side'];p=i*0x120
    a=bound(signed(get(stats,p+0x68)),10);b=bound(signed(get(stats,p+0x6c)),10)
    put(stats,p+0x68,a);put(stats,p+0x6c,b)
    def token(k):return get(display,0x10+0x6c*i+0x1c+4*k)
    events=[]
    def emit(k,code):events.append(('immediate',token(k),code))
    for k in range(a):emit(k,20);emit(k,2)
    if get(ctrl,i*256+0x18)==1 and a<7:emit(a,7);a+=1
    if b and a<7:emit(a,2);emit(a,17+b);a+=1
    while a<7:emit(a,3);a+=1
    check([e for e in c.callsites if e[0]=='immediate']==events,'panel events')
    check(sum(e[0]=='run' for e in c.callsites)==sum(e[1]==LIVE for e in events),'panel run count')
def monitor(c,a,q,rows,after,result):
    expected=bytearray(rows[OWNER]);ctrl=bytearray(rows[CONTROLS]);stats=bytearray(rows[STATS])
    table=q['table'];side=q['side'];release=''
    if a==0x417520:
        expected[16:16+200]=word(c.addr[TABLE])+bytes(196)
        check(result==CLOCK_OWNER and c.touch[:2]==[(0,4),(4,4)],'initial publication order')
    elif a==0x4ed580:
        put(expected,16+0xb0,get(expected,16+4));put(expected,16+0xb4,0)
        amount=bound(signed(get(stats,side*0x120+0x24)),2500)
        put(expected,16+0x88,amount);put(stats,side*0x120+0x24,amount)
        put(expected,16+0x8c,0);init_clock(expected,16+0x9c)
        check(result==0,'snapshot result')
    elif a==0x515200:
        panel(c,q,ctrl,stats,rows[ROWS])
    else:
        check(a in ENDING or a in DELETES or a in (0x4ed640,0x418490,0x418420),'unknown retirement')
        put(expected,16,c.addr[TABLE]);table=TABLE
        put(expected,16+0x78,0);put(expected,16+0x7c,0)
        put(ctrl,side*256+0x14,0);put(ctrl,side*256+0x18,0)
        final=a in ENDING or a in (0x418490,0x418420)
        delayed=[]
        if final:
            check(result==0,'retirement return')
            if a!=0x40d030:
                delayed=[('delayed',get(rows[OWNER],16+off),1)for off in (0x7c,0x78,*extra_keys(q['attack']))]
            release='unsized'
        if a in DELETES:
            check(result==CLOCK_OWNER,'deleting return')
            if q['flag']&1:release='sized'
        check([e for e in c.callsites if e[0]=='delayed']==delayed,'missing cancellation')
        check([e for e in c.callsites if e[0]=='destroy']==[('destroy',CLOCK_OWNER)],'destruction count')
        check([e[1]-CLOCK_OWNER for e in c.callsites if e[0]=='dispose']==[0x78,0x7c]*(2 if a==0x40d030 else 1),'dispose count')
        if q['active']:panel(c,q,ctrl,stats,rows[ROWS])
        else:check(not any(e[0]in ('panel','immediate')for e in c.callsites),'unattached panel')
    check(c.releases==([release]if release else[]),'storage release')
    if c.ticket:check(c.read(c.ticket,12)==word(0 if release else CLOCK_OWNER)+word(c.width)+word(int(bool(release))),'candidate release')
    check(after[OWNER]==expected,'owner after '+hex(a)+' '+str(mismatch(after[OWNER],expected)))
    check(after[CONTROLS]==ctrl and after[STATS]==stats,'control or count')
    check(all(after[i]==rows[i]for i in [1,2,3,CONDITIONS,COUNTERS,QUEUED,ROWS]),'unrelated change')
    if a in (0x417520,0x4ed580):check(after[0]==rows[0],'unrelated pool write')
    return table
def invoke(c,a,q,rows=None):
    if rows is None:rows=arrange(c,q)
    side=q['side'];target=CLOCK_OWNER;args=()
    if a==0x515200:target=BOARD+16+side*0x6c
    if a in STARTS:
        p=get(c.read(CLOCK_OWNER,4));check(get(c.read(p+4,4))==c.addr[a],'wrong activation table')
        args=(side,)
    if a in DELETES:args=(q['flag'],)
    if a in ENDING or a in (0x418490,0x418420):
        p=get(c.read(CLOCK_OWNER,4));check(get(c.read(p+(20 if a in (0x40d030,0x418490)else 16),4))==c.addr[a],'wrong exit table')
    if c.ticket:c.regions.append((c.ticket,12))
    result=c.call(a,target,args=args,limit=600000,clobber=q['j'])
    if c.ticket:c.regions.pop()
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'outside recorded memory '+str(c.bad[:4]))
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'lock not restored')
    check(c.read(c.addr[SIDES],120)==q['actors']and all(c.read(p,WIDTH)==v for p,v in q['templates'].items()),'changed source')
    after=[c.read(p,n)for p,n in c.regions]
    check(rows[6]==after[6],'global rate')
    for i in (3,4):
        start=bytearray(rows[i+1]);seed=get(start,4)
        for _ in range(c.callsites.count(('next',i))):
            seed=seed*48271%2147483647;put(start,4,seed);put(start,20,seed)
        check(after[i+1]==start,'random stream changed')
    if a in STARTS:
        check(not result and not c.releases,'start return')
        activation(c,a,q,rows,after)
        tab=q['table']
    else:
        tab=monitor(c,a,q,rows,after,result)
    if a in (0x4ed640,0x515200):result=None
    check(get(after[OWNER],16)==c.addr[tab],'stored table')
    after[OWNER]=paint(after[OWNER],16,tab)
    if a!=0x417520:
        check(get(after[OWNER],16+0xc4)==c.addr[SIDES]+60*side,'owner index')
        after[OWNER]=paint(after[OWNER],16+0xc4,SIDES+60*side)
    for i in range(2):
        off=16+0x6c*i+0x68
        check(get(after[ROWS],off)==c.addr[SIDES]+60*i,'display side')
        after[ROWS]=paint(after[ROWS],off,SIDES+60*i)
    return tuple(after),tuple(c.callsites),result,tuple(c.touch),tuple(c.load_order)
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():prepare(c,plan)
    for a in ALL_NEW:
        h=hex(a);row=plan['procedures'][h];hooks={};bad=0;stats=Counter()
        sums={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            p=c.addr[a];z=row['length'] if m=='R'else c.img.procs[p][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+z-1),z)
        for j in range(n):
            q=initialize_case(seed,j,a)
            for m,c in cpus.items():
                try:out=invoke(c,a,q)
                except Exception as e:raise ValueError((m,h,j,c.callsites[:10],str(e)))from e
                if m=='R':ref=out
                sums[m].update(trace_hash(out))
                if out!=ref:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,delta=reason(ref[:3],out[:3])if ref[:3]!=out[:3]else ['access order',ref[3:],out[3:]]))
            stats['side_'+str(q['side'])]+=1
            stats['visible_'+str(int(q['active']))]+=1
            stats['delete_'+str(q['flag']&1)]+=1
            stats['rng4_calls']+=ref[1].count(('next',4))
            for t in ('create','dispose','delayed','immediate','release'):stats[t]+=sum(e[0]==t for e in ref[1])
        seen={}
        for m,c in cpus.items():
            handle,z=hooks[m];c.v.hook_del(handle);seen[m]=c.seen(a,z)
        digests={m:t.hexdigest()for m,t in sums.items()}
        obs[h]=dict(cases=n,failures=bad,models=row['details'].get('models',[]),paths=stats,hashes=digests,expected=digests['R'],
                    blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),
              failures=sum(v['failures']for v in obs.values())),observations=obs,differences=errors,system=cpus['R'].os)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
