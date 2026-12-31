"""EX slots 4/6/7/17, animation VM and preallocated hit regions.
An observer records the boundary of 50D410. No target allocation or rendered frame is claimed.
Run the same initialized images independently, check status, write order, ABI and recovery."""
import sys
sys.path[:0]=['/judge','/libpy']
import wk_chargefx_probe as effects
from wk_chargefx_probe import *
import wk_rectbomb_probe as rect
AURA,EMIT,CHANGE=0x41b420,0x51cc70,0x54c2f0
POST,PLAIN,PICK=0x50d410,0x50d8a0,0x50d740
CIRCLE,FIND,RETIRE,TWEEN,SIGNAL=0x5200f0,0x520240,0x520320,0x4044b0,0x4cb830
SIDES,RESOURCE=0x5d1a60,0x5d1bd8
ROOTS=(AURA,PLAIN,PICK,EMIT,CHANGE)
VT=0x5a8a68
TRIAL_VT=DATA+0x39200
GATES=DATA+0x3a000
STORE=DATA+0x3b000
CONFIG=DATA+0x3b100
RECIPES=DATA+0x3c000
POOLS=(DATA+0x40000,DATA+0x48000)
REGIONS=DATA+0x51000
VT_INDEX={PLAIN:5,ACT:17}
def rec(side,i):return REGIONS+side*0x500+i*0x100
def target(side):return GATES+side*0x100
def rd(c,p):return get(c.read(p,4))
def position(j,r):
    return struct.pack('<3f',[-192.,192.,0.,-0.,-1.85,32.001,r.uniform(-320,320)][j%7],r.uniform(-31,448),r.uniform(-5,5))
def protect(c,p,n):
    check(p>=c.img.code_end,'not data')
    c.v.mem_protect(p&~4095,((p+n+4095)&~4095)-(p&~4095),UC_PROT_READ|UC_PROT_WRITE)
def include(c):
    c.sidebase=c.addr[SIDES+48]-48
    check(c.sidebase+68==c.addr[SIDES+68],'incoherent side array')
    c.regions[-1]=(PLAYER,0x2400)
    c.regions.extend([(c.sidebase,120),(GATES,0x200),(STORE,0x200),(RECIPES,0x780),
                      (POOLS[0]+0x6410,0x70),(POOLS[1]+0x6410,0x70),(REGIONS,0xa00)])
    protect(c,c.sidebase,120);protect(c,c.addr[RESOURCE],4);c.v.mem_write(c.addr[RESOURCE],word(STORE))
    c.table=c.addr[VT]
    for h,index in VT_INDEX.items():
        p=c.table+4*index
        if c.mode=='R':check(p in c.img.reloc,'missing table relocation')
        else:check(p in c.img.reloc,'native table relocation')
        check(rd(c,p)==c.addr[h],'wrong EX slot')
    c.mail=None
    if c.mode!='R':
        c.mail=c.img.symbols['_attack_request'];protect(c,c.mail,96)
    c.writes=[];c.sent=[]
    def watch(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4:return
        if c.mail and c.mail<=p and p+n<=c.mail+96:return
        value&=(1<<(8*n))-1
        if REGIONS<=p<REGIONS+0xa00 and (p-REGIONS)%256==0xc4:
            side=(p-REGIONS)//0x500
            check(n==4 and value==c.sidebase+side*60,'incorrect region owner')
            value=SIDES+60*side
        # Classify only the actual physical address. Original-coordinate
        # normalization must never be applied a second time as a candidate VA.
        # Distinct actual image regions are checked before any conversion.
        regions=[(NOTICE,0x22f4), (RNG3,24),(RNG4,24),(SPEED,4),(LOCK,48),(CREATION,48)]
        matches=[a for a,width in regions if c.addr[a]<=p<c.addr[a]+width]
        check(len(matches)<=1,'actual write overlaps two physical mapped domains')
        if matches:p+=matches[0]-c.addr[matches[0]]
        c.writes.append((p,n,value))
    def visit(v,p,n,h):
        sp=v.reg_read(SP);owner=v.reg_read(CX)
        def arg(i):return rd(c,sp+4+i*4)
        if h==POST:
            label=arg(0);body=arg(1);name={c.addr[va]:va for va in (0x599b0c,0x599b24)}
            check(label in name and c.read(label,len(b'ExtraAttack\0' if name[label]==0x599b0c else b'BossAttack\0'))==(b'ExtraAttack\0' if name[label]==0x599b0c else b'BossAttack\0') and STACK-65536<=body<STACK-84,'request identity')
            q=c.read(body,84)
            c.callsites.append(('post',owner,rd(c,owner+64),rd(c,POOL+0x710),name[label],q.hex()))
            c.sent.append(word(owner)+word(label)+q+word(1))
            if c.mode=='R':
                check(c.img.code(rd(c,sp)),'post return')
                v.reg_write(AX,0x77110220);v.reg_write(DX,0x77110221);v.reg_write(CX,0x77110222)
                for i in range(4):v.reg_write(X0+i,0x7fc0cc00+i)
                v.reg_write(SP,sp+12);v.reg_write(IP,rd(c,sp))
        elif h==ACT:
            c.callsites.append(('dispatch',owner,arg(0),rd(c,POOL+0x710)))
        elif h==CIRCLE:
            c.callsites.append(('circle',owner,arg(1),c.read(arg(1),12).hex(),v.reg_read(X0+3)&MASK,arg(2),arg(3),arg(4)))
        elif h==FIND:c.callsites.append(('find',owner,arg(0)))
        elif h==RETIRE:c.callsites.append(('retire',owner))
        elif h==TWEEN:c.callsites.append(('scale',owner,arg(0),arg(1),c.read(arg(2),8).hex(),c.read(arg(3),8).hex()))
        elif h==SIGNAL:c.callsites.append(('signal',arg(0),arg(1)))
    for h in (CIRCLE,FIND,RETIRE,TWEEN,SIGNAL,POST,ACT):
        p=c.addr[h];c.v.hook_add(UC_HOOK_CODE,visit,h,begin=p,end=p)
    c.v.hook_add(UC_HOOK_MEM_WRITE,watch)
def add_nodes(r,s,existing,j):
    p=POOLS[s]+0x6410;live=p+4;spare=p+44
    a=bytearray(r.randbytes(0x70));storage=bytearray(r.randbytes(0x500))
    def row(at,*vals):
        for i,v in enumerate(vals):put(a,at-p+i*4,v)
    serial=0xffff if j%7==0 else r.randint(1,0x5fff)
    row(p,s<<16|serial);row(p+0x6c,s)
    old=rec(s,4)+4 if existing else 0
    row(live,0,old,0,live,old or live,0,0,0,0,0)
    row(spare,0,rec(s,0)+4,0,spare,rec(s,3)+4)
    for i in range(5):
        node=rec(s,i);start=i*0x100
        vals=(0,node,rec(s,i+1)+4 if i<3 else 0,rec(s,i-1)+4 if i and i<4 else live if i==4 else spare,live if i==4 else spare)
        for k,value in enumerate(vals):put(storage,start+k*4,value)
        put(storage,start+0x90,(s<<16)|0x8291 if i==4 and existing else 0)
        put(storage,start+0xc4,SIDES+s*60)
    return a,storage
def fixture(seed,j,h):
    base,gl,meta=effects.preset(seed,j,ACT)
    b=list(map(bytearray,base));r=keyed(seed,'marker/'+hex(h)+'/'+str(j));self_=SELF-LOCAL
    side=j%2;other=(j//2)%2;hit=j//4%3==1;kind=r.choice((-32768,-3,0,2,32767));pt=position(j,r)
    b[15]+=r.randbytes(0x200);block=b[13];player=b[15];off={EMIT:0x74,CHANGE:0x124}.get(h,0xd0)
    put(block,self_+off,SIDES+60*side)
    if h in VT_INDEX:put(block,self_,VT)
    put(player,0x44,ORIGIN);put(player,0x48,BANK2);put(player,0x2238,CONFIG)
    player[0x68c:0x698]=pt;block[POS-LOCAL:POS-LOCAL+12]=pt
    sides=bytearray(r.randbytes(120));gates=bytearray(r.randbytes(0x200))
    tables=bytearray(r.randbytes(0x200));recipes=bytearray(r.randbytes(0x780))
    slots=[];recs=bytearray()
    for s in (0,1):
        for k,v in [(4,PLAYER),(8,target(s)),(24,ALERT),(44,LEVELS),(48,POOLS[s])]:put(sides,s*60+k,v)
        pool,records=add_nodes(r,s,h==CHANGE,j)
        slots.append(pool);recs+=records
    put(tables,0xc8,ORIGIN)
    for s in range(2):put(tables,0x1f0+4*s,RECIPES+0x3c0*s)
    b.extend([sides,gates,tables,recipes,*slots,recs])
    desc=dict(h=h,side=side,j=j,off=off,args=(),fp=(),point=pt,other=other)
    def own(k,v):put(block,self_+k,v)
    def notice(key):
        b[14]=rect.queue(r,j,key);desc['key']=key
    if h in (PICK,PLAIN):
        blocked=j%4<2
        block[self_+24:self_+36]=pt
        put(block,PAUSED-LOCAL+0x140,(get(block,PAUSED-LOCAL+0x140)&~0x80000)|int(blocked)*0x80000)
        meta['args']=(3,);meta['symbols'][0]=(ORIGIN,17+side,MASK,4)
        selected=r.choice((-1,0,2,0x80000000,0x7fffffff,r.getrandbits(32)))&MASK
        desc.update(blocked=blocked,selected=selected,act=meta,args=(selected,)if h==PICK else())
    elif h==AURA:
        notice(29);desc.update(radius=100.,ticks=999,kind=1,step=0.,script=9)
    elif h==EMIT:
        ticks=(-1,0,1,5,40,211,9999)[j%7];scale=fbits(r.choice((1.,0.,-1.5,2.,3.125)))
        mode=(0,1,2)[(j//2)%3];options=(j//6)%3
        own(0x6c,mode);own(0x70,options)
        desc.update(args=(POS,ticks,kind),fp=(0x7fc00984,0x7fc00874,scale,0x7fc00654),
                 radius=1.,ticks=ticks,kind=kind,step=0.,scale=scale,mode=mode,opts=16 if options==1 else 0,script=16 if mode!=2 else 0)
    else:
        notice(65);index=(j//8)%8;group=(j//16)%2;step=r.choice((0.,-1.,.125,2.25,3.5))
        v=group*0x3c0+index*0x78;struct.pack_into('<h',recipes,v+2,kind);put(recipes,v+0x68,fbits(step))
        own(0xd8,group<<8|index);block[self_+0x54:self_+0x60]=pt
        old=other<<16|0x8291 if hit else 0 if j//4%3==2 else other<<16|0x8290
        own(0xdc,old)
        handle=[get(b[0],mark(5)+0x4d8),0,get(b[0],mark(5)+0x4d8)^65536][j%3]
        own(0x14,handle)
        for o in (0x604,0x454,0x540):put(b[0],mark(5)+o,0)
        desc.update(radius=24.,ticks=20,kind=kind,step=step,old=old,handle=handle,hit=hit,script=0,
                    args=(r.getrandbits(32),r.getrandbits(32),-44,0))
    return tuple(map(bytes,b)),gl,desc
def pointers(c,state,d,entering):
    b=list(state)
    def at(i,k,expected,local):
        orig,after=(expected,local)if entering else(local,expected)
        check(get(b[i],k)==orig,'invalid object pointer '+str([i,k,hex(get(b[i],k)),hex(orig)]))
        b[i]=paint(b[i],k,after)
    if d['h']in VT_INDEX:at(13,SELF-LOCAL,VT,c.table)
    at(13,SELF-LOCAL+d['off'],SIDES+60*d['side'],c.sidebase+60*d['side'])
    for i in range(10):at(22,i*256+0xc4,SIDES+60*(i//5),c.sidebase+60*(i//5))
    return tuple(b)
def call(c,b,g,d):
    h=d['h']
    start_frame(c,pointers(c,b,d,True),g)
    if h in VT_INDEX:
        check(rd(c,rd(c,SELF)+4*VT_INDEX[h])==c.addr[h],'wrong role slot')
    c.writes.clear();c.sent.clear()
    if c.mail:
        c.regions.append((c.mail,96));c.v.mem_write(c.mail,bytes(96))
    try:
        out,events,ret=perform(c,dict(addr=h,ecx=SELF,clobber=d['j'],args=d['args'],fp=d['fp'],limit=400000),1)
    finally:
        if c.mail:c.regions.pop()
    check(len(c.sent)<=1,'multiple submissions')
    if c.mail:
        check(out[-1]==(c.sent[0]if c.sent else bytes(96)),'boundary log does not match caller')
        out=out[:-1]
    return (pointers(c,out,d,False),events,ret),tuple(c.writes)
def clock(b,offset,t):
    flags=get(b,offset+16)
    if not flags&1:put(b,offset+12,0);put(b,offset+16,flags|1)
    for k,v in enumerate((t-1,t,fbits(t))):put(b,offset+4*k,v)
def check_request(b,d,z,paths):
    out,ev,ret=z
    check(ret==0,'EX return')
    if d['blocked']:
        check(out==b and not ev,'pause gate changed state')
        paths['blocked']+=1
        return
    paths['open']+=1
    to=1-d['side'];is_pick=d['h']==PICK;incoming=get(b[17],to*256+64)
    selected=d['selected'] if is_pick else incoming
    value=d['point']+bytes(8)+word(200)+bytes(60)
    check(ev[:2]==(('post',target(to),selected,to,0x599b24 if is_pick else 0x599b0c,value.hex()),
        ('dispatch',SELF,3,to))and sum(e[0]=='post'for e in ev)==sum(e[0]=='dispatch'for e in ev)==1,'EX mailbox or dispatch '+str(ev[:2]))
    check(out[16:]==(b[16],paint(b[17],to*256+64,selected),*b[18:]),'unexpected side writes')
    effects.oracle(b[:16],d['act'],(out[:16],ev[2:],ret),paths)
    paths['post']+=1;paths['dispatch']+=1
def check_area(b,d,z,paths,times):
    out,ev,ret=z;side=d['side'];h=d['h'];ticks=d['ticks'];token=get(b[20+side])
    ob=bytearray(b[13]);player=bytearray(b[15]);k=SELF-LOCAL
    def own(o,value):put(ob,k+o,value)
    p={AURA:SELF+0x18,EMIT:POS,CHANGE:SELF+0x54}[h]
    plan=[('circle',POOLS[side],p,d['point'].hex(),fbits(d['radius']),fbits(d['step']),ticks&MASK,d['kind']&MASK),('find',POOLS[side],token)]
    stream=[e for e in ev if e[0]in ('circle','find','signal','notice','retire','create','scale')]
    stats=Counter(e[0]for e in ev);paths.update(stats)
    check(out[16:20]==b[16:20]and out[10:13]==b[10:13] and b[6:9]==out[6:9],'unrelated data write')
    oldq=b[14];pos=single(get(d['point']));pan=int(f(f(pos*1000.)/192.))&MASK
    expected=0;flags=(get(b[22],side*0x500+20)&~0x3e)|3
    if d['script']:
        gen=(get(b[2])+1)&65535 or 1;handle=gen<<16|4
        check(get(out[0],mark(4)+0x4d8)==handle and out[0][mark(4)+0x644]and get(out[2])==gen,'bad issued handle')
        check(get(out[1],4)==ptr(6)+0x634 and get(out[3],0x238)==(get(b[3],0x238)+1)&MASK,'allocation count')
        check(all(stats[op]==1 for op in ('create','take','template','run','position','attach')),'animation incomplete')
        plan.insert(0,('create',ORIGIN,d['script'],p,0,MASK,d.get('opts',0)))
    else:check(out[1:10]==b[1:10] and not stats['create'],'unexpected animation')
    if h==AURA:
        plan.insert(0,('notice',29,pan))
        ob[k+24:k+36]=d['point'];own(0xd4,handle);own(0xdc,1);own(0xe0,token)
        flags=(flags&~0x100)|0x2c0
        clock(player,0x2074,40);paths['initialized' if get(b[15],0x2084)&1 else 'reset']+=1
        oldq=rect.expected_queue(b[14],29,pan,times,paths)
    elif h==EMIT:
        ob[k+20:k+32]=d['point'];clock(ob,k,0);clock(ob,k+0x34,0)
        for o,val in ((0x20,fbits(1.)),(0x24,d['scale']),(0x48,ticks),(0x4c,5),(0x64,token),(0x68,ticks)):own(o,val)
        flags|=32
        if d['mode']!=2:
            own(0x60,handle)
            idx=mark(4)
            plan.insert(1,('scale',ptr(4)+0x1f8,ticks&MASK,5,out[0][idx+0x54:idx+0x5c].hex(),(word(d['scale'])*2).hex()))
            paths['transition']+=1
        else:paths['skip']+=1
    else:
        own(0x6c,fbits(2.));own(0x9c,2)
        plan.extend([('signal',d['handle'],1),('find',POOLS[1 if d['old']&0xf0000 else 0],d['old'])])
        if d['hit']:
            other=d['other']
            plan.extend([('retire',rec(other,4)),('notice',65,pan)])
            own(0xdc,0);expected=get(b[13],k+0xac)
            oldq=rect.expected_queue(b[14],65,pan,times,paths)
            paths['same'if side==other else 'cross']+=1
            check(not get(out[22],other*0x500+0x490)and get(out[20+other],48)==rec(other,4)+4,'unreleased token')
        else:paths['miss' if d['old']else 'zero']+=1
    check(plan==stream,'wrong region calls '+repr((plan,stream))[:730])
    check(ret==expected and out[13]==ob and out[14]==oldq and out[15]==player,
          'owner, queue, player or result '+str((ret,expected,mismatch(out[13],ob),mismatch(out[14],oldq),mismatch(out[15],player))))
    i=side*0x500;record=bytearray(b[22][i:i+200]);live=POOLS[side]+0x6414
    prev=rec(side,4)+4 if h==CHANGE and (not d['hit'] or d['other']!=side)else live
    for off,value in [(8,0),(12,prev),(16,live),(20,flags),(24,fbits(d['radius'])),(32,fbits(d['step'])),(0x90,token),
                      (0x98,d['kind']),(0x9c,0),(0xa0,9999999),(0xa4,4 if h==CHANGE else 1),(0xa8,0),(0xac,0),(0xb0,0),(0xb8,0),(0xc0,side)]:
        put(record,off,value)
    record[0x34:0x7c]=ob[k+0x54:k+0x9c]if h==CHANGE else d['point']+bytes(60)
    clock(record,0x7c,ticks)
    check(record==out[22][i:i+200],'incorrect circle field '+str(mismatch(record,out[22][i:i+200])))
    nxt=(token+1)&65535 or 1
    check(get(out[20+side])==side<<16|nxt and get(out[20+side],20)==rec(side,0)+4,'live serial/list')
    if nxt==1:paths['wrap']+=1
def service_writes(trace,requests):
    # On R the imported SRW operations run at the OS boundary. The candidate
    # uses a private Interlocked word. Predict *all* of its extra stores,
    # including their positions, then compare to the complete observed writes.
    out=[];depth={};taken=0
    for row in trace:
        p,n,v=row
        if p in (CREATION+40,LOCK+40):
            check(n==4 and v in (41,MASK),'owner write')
            if v==41:
                check(not depth.get(p),'double enter')
                out.append((p-32,4,41));depth[p]=1;taken+=1
            else:check(depth.pop(p,0),'leave without enter')
        out.append(row)
        if p in (CREATION+40,LOCK+40)and v==MASK:out.append((p-32,4,0))
    check(not depth and taken==requests[OS_NAMES[1]]==requests[OS_NAMES[2]],'OS boundary count')
    return tuple(out),taken
def first_delta(a,b):
    k=next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
    return dict(index=k,original=a[max(0,k-1):k+3],candidate=b[max(0,k-1):k+3],counts=[len(a),len(b)])
def direct(seed,n):
    plan,cs=start();obs={};bad={}
    for c in cs.values():effects.connect(c)
    def begin(h):
        hooks={};length={}
        for m,c in cs.items():
            p=c.addr[h];l=plan['procedures'][hex(h)]['length']if m=='R'else c.img.procs[p][0][1]
            length[m]=l;hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+l-1)
        return hooks,length
    def finish(h,hooks,length):
        blocks={}
        for m,c in cs.items():
            c.v.hook_del(hooks[m]);blocks[m]=c.seen(h,length[m])
        return dict(blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    # Replay the original 50DB70 client by itself without changing its behavior digest.
    h=ACT;tries=192 if n>=192 else n
    args=begin(h);paths=Counter();hashes={m:hashlib.sha256()for m in cs};fail=0
    for j in range(tries):
        b,g,d=effects.preset(seed,j,h)
        for m,c in cs.items():
            actual=effects.invoke(c,h,seed,b,g,d,j);hashes[m].update(trace_hash(actual))
            if m=='R':ref=actual;effects.oracle(b,d,ref,paths)
            elif actual!=ref:
                fail+=1
                bad.setdefault(hex(h),{}).setdefault(m,dict(n=0,first=dict(j=j,delta=reason(ref,actual))))['n']+=1
    obs[hex(h)]=dict(cases=tries,paths=paths,expected=hashes['R'].hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
            failures=fail,**finish(h,*args),models=['native OS thread id and unlocked SRW primitives'])
    for c in cs.values():include(c)
    times={k:struct.unpack('<h',cs['R'].read(rect.TIMES+20*k,2))[0]for k in (29,65)}
    for h in ROOTS:
        args=begin(h);paths=Counter();hashes,writes=({m:hashlib.sha256()for m in cs}for _ in range(2))
        fail=0;predicted=hashlib.sha256()
        for j in range(n):
            b,g,d=fixture(seed,j,h);paths['side'+str(d['side'])]+=1
            for m,c in cs.items():
                try:
                    c.os.clear()
                    actual,w=call(c,b,g,d);hashes[m].update(trace_hash(actual));writes[m].update(repr(w).encode())
                    if m=='R':
                        ref=actual;rw,taken=service_writes(w,c.os)
                        predicted.update(repr(rw).encode());paths["os_lock_pairs"]+=taken
                        if h in (PLAIN,PICK):check_request(b,d,actual,paths)
                        else:check_area(b,d,actual,paths,times)
                    elif actual!=ref or w!=rw:
                        fail+=1
                        bad.setdefault(hex(h),{}).setdefault(m,dict(n=0,first=dict(j=j,delta=reason(ref,actual),writes=first_delta(rw,w)if w!=rw else None)))['n']+=1
                except Exception as ex:raise ValueError(f'{h:x} {m} case {j} {ex}')from ex
        models=['native OS thread id and unlocked SRW primitives']if h!=CHANGE else []
        if h in (PLAIN,PICK):models+=['50D410 observes a request. Target consumption is not simulated. Slot 17 runs inside the image.']
        obs[hex(h)]=dict(cases=n,paths=paths,expected=hashes['R'].hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
              writes={m:v.hexdigest()for m,v in writes.items()},with_private_lock=predicted.hexdigest(),failures=fail,**finish(h,*args),models=models)
    return dict(summary=dict(cases=sum(x['cases']for x in obs.values()),roots=len(obs),invocations=sum(c.calls for c in cs.values()),
                         failures=sum(x['failures']for x in obs.values())),observations=obs,differences=bad)
def history(seed,n):
    plan,cs=start();counts=Counter();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():effects.connect(c);include(c)
    times={k:struct.unpack('<h',cs['R'].read(rect.TIMES+20*k,2))[0]for k in (29,77)}
    for j in range(n):
        b,g,startinfo=fixture(seed,j,AURA);side=startinfo['side'];gate=(1-side)*256+64
        old_choice=get(b[17],gate);new_choice=old_choice^0x5a326418
        pause=PAUSED-LOCAL+0x140;prior_flags=get(b[13],pause)&~0x80000
        b=b[:13]+(paint(b[13],pause,prior_flags),)+b[14:]
        plain=dict(startinfo,h=PLAIN);selected=dict(startinfo,h=PICK,args=(new_choice,))
        live,forecast=(selected,plain)if j%4<2 else(plain,selected)
        streams=[]
        for m,c in cs.items():
            step=0
            def visit(desc,state):
                nonlocal step
                c.os.clear()
                result,w=call(c,state,g,desc)
                if m=='R':
                    full,extra=service_writes(w,c.os)
                    streams.append((trace_hash(result),full))
                check((trace_hash(result),w if m!='R'else full)==streams[step],'rollback A/B difference '+str((j,m,step)))
                hashes[m].update(trace_hash(result)+repr(streams[step][1]).encode())
                step+=1
                return result,w
            first=visit(startinfo,b);mid=first[0][0]
            direct=visit(live,mid);end,ev,ret=direct[0]
            # Step 1 supplied both the position and a real handle to the shared owner.
            check(len(ev)>2 and ev[:2]==(('post',target(1-side),new_choice if live['h']==PICK else old_choice,1-side,
                    0x599b24 if live['h']==PICK else 0x599b0c,(startinfo['point']+bytes(8)+word(200)+bytes(60)).hex()),
                    ('dispatch',SELF,4,1-side))and ret==0,'slot chain')
            check(end[22]==mid[22]and end[20:22]==mid[20:22]and end[15]==mid[15]and end[15]!=b[15],'region or player corruption')
            check(get(end[1],4)==0 and get(end[0],0x710)==side and get(end[13],pause)==prior_flags|0x40000,'second pool, pause')
            check(get(end[13],SELF-LOCAL+0xe0)==get(b[20+side])and get(end[13],SELF-LOCAL+0xdc)==1,'lost aura')
            gen=get(b[2])
            for i,o in ((4,0xd4),(6,0xac),(7,0xa8)):
                gen=((gen+1)&65535)or 1
                check(get(end[13],SELF-LOCAL+o)==get(end[0],mark(i)+0x4d8)==gen<<16|i,'slot ownership')
            check(get(end[2])==gen and end[14]==rect.expected_queue(mid[14],77,0,times,Counter()),'notice and generation')
            guess=visit(forecast,mid)
            check(guess!=direct and get(guess[0][0][17],gate)!=get(end[17],gate),'wrong choice did not change state')
            missed=visit(live,mid[:2]+(guess[0][0][2],)+mid[3:])
            check(missed[0][0][13]!=end[13],'omitted animation serial')
            counts['omitted_generation']+=1
            idx=20+side
            omitted=visit(startinfo,b[:idx]+(paint(b[idx],0,get(mid[idx])),)+b[idx+1:])
            check(get(omitted[0][0][13],SELF-LOCAL+0xe0)!=get(mid[13],SELF-LOCAL+0xe0),'omitted region serial')
            counts['omitted_region']+=1
            check(visit(live,mid)==direct,'middle replay');counts['midpoint']+=1
            restored=visit(startinfo,b)
            check(restored==first and visit(live,restored[0][0])==direct,'corrected replay')
            counts['corrected']+=1;counts['selected'if live['h']==PICK else 'plain']+=1
    digests={m:q.hexdigest()for m,q in hashes.items()}
    check(len(set(digests.values()))==1,'different outcomes')
    return dict(summary=dict(cases=n,windows=n,roots=3,invocations=sum(c.calls for c in cs.values()),failures=0),
                history=counts,hashes=digests,expected=digests['R'],differences={})
if __name__=='__main__':
    mode=sys.argv[3];check(mode in ('direct','history'),'unknown run mode')
    print(json.dumps((direct if mode=='direct'else history)(sys.argv[1],int(sys.argv[2]))))
