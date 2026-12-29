"""EX entry points and displayed counters, with numeric animation, notices, contact and hit regions.
External Power refresh and SkillAttack are checked at dispatch. The unmodified field code runs on all CPUs.
Each image receives an identical initial logical state, with its own symbol addresses."""
import sys
sys.path[:0]=['/judge','/libpy']
import wk_chargefx_probe as effects
import wk_reigeki_probe as contact
import wk_marker_probe as mk
import wk_rectbomb_probe as rect
from wk_chargefx_probe import *
from wk_marker_probe import SIDES,rd,protect,service_writes,first_delta,clock,POOLS,REGIONS,CIRCLE,FIND,POST
from wk_reigeki_probe import FIELD,SHOT,STRIDE,SCAN,NODES,CONTACT_FN,LIST,NODE,UNIT,VIRTUAL,ERASE,HIT,SHOT_END,CONTACT,SIGNAL
SET,USE,INC,GAIN,DISPLAY=0x537820,0x537af0,0x537b90,0x537c30,0x515200
BIND,MAR,RAN,MAM,PL=0x417650,0x417ad0,0x419ae0,0x420380,0x42b6b0
POWER,NAME,TRIGGER,SCENE,TIMES=0x5483d0,0x5a96c8,0x4cb7a0,0x5d1a50,0x5c4e0a
STATS=DATA+0x55000;BOARD=DATA+0x56000;CONTROL=DATA+0x57000
STOCK=(SET,USE,INC);ROOTS=(BIND,MAR,RAN,PL,MAM,DISPLAY,*STOCK)
TABLES={MAR:(0x5a8ba8,1),RAN:(0x5a8d7c,4),MAM:(0x5a9208,4),PL:(0x5a9744,4)}
def configure(c,retail,plan):
    effects.connect(c);v=c.v
    c.sidebase=c.addr[SIDES]
    check(c.addr[SIDES+28]==c.sidebase+28 and c.addr[SIDES+48]==c.sidebase+48,'global side offsets')
    protect(c,c.sidebase,120);protect(c,c.addr[SCENE],4);protect(c,c.addr[mk.RESOURCE],4)
    v.mem_write(c.addr[mk.RESOURCE],word(mk.STORE))
    c.regions[-1]=(PLAYER,0x2400)
    c.regions.extend([(c.sidebase,120),(mk.GATES,0x200),(mk.STORE,0x200),(mk.RECIPES,0x780),
        *((p+0x6410,0x70)for p in POOLS),(REGIONS,0xa00),
        (STATS,0x240),(BOARD,0x100),(CONTROL,0x200),(LIST,0x400),
        (SCAN,0x54),(SHOT,STRIDE*5),(NODES,80)])
    v.mem_map(CONTACT_FN,4096,UC_PROT_READ|UC_PROT_EXEC)
    v.mem_map(FIELD,0x6000,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(SCAN&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.mail=c.power=None
    if c.mode!='R':
        c.mail=c.img.symbols['_attack_request'];c.power=c.img.symbols['_power_request']
        protect(c,c.mail,96);protect(c,c.power,4)
        base=retail.base;end=(SIDES+120+4095)&~4095
        check(base<retail.code_start<retail.code_end<end<=c.img.base,'overlapping original code')
        v.mem_map(base,end-base,UC_PROT_READ);v.mem_write(base,retail.read(base,end-base))
        v.mem_protect(retail.code_start,(retail.code_end-retail.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
        v.mem_write(ANM,word(POOL));v.mem_protect(SPEED&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        def monitor(vm,p,n,_):
            sp=vm.reg_read(SP)
            if p==VM:c.callsites.append(('run',vm.reg_read(CX)))
            if p==LOOKUP:c.callsites.append(('lookup',vm.reg_read(CX),rd(c,sp+4)))
            if p==SIGNAL:c.callsites.append(('signal',rd(c,sp+4),rd(c,sp+8)))
        for h in (VM,LOOKUP,SIGNAL):v.hook_add(UC_HOOK_CODE,monitor,None,begin=h,end=h)
        def through(vm,p,n,_):
            pc=rd(c,vm.reg_read(SP));a=c.addr[MAM]
            check(a<=pc<a+c.img.procs[a][0][1]and vm.reg_read(CX)==FIELD,'cancel outside EX')
            c.redirects+=1;vm.reg_write(IP,ERASE)
        p=c.addr[ERASE];v.hook_add(UC_HOOK_CODE,through,None,begin=p,end=p)
    # Bind slot identity without claiming that the candidate has a full retail vtable.
    for a,(vt,k)in TABLES.items():
        row=plan['procedures'][hex(a)]['details']
        check(int(row['table'],16)==vt and row['index']==k and vt+4*k in retail.reloc and retail.ptr(vt+4*k)==a,'role table')
    def record(v,k,p,n,value,_):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        value&=(1<<(n*8))-1
        if c.mail and (c.mail<=p and p+n<=c.mail+96 or p==c.power):
            c.service_stores.append((p,n,value));return
        if p==SELF+0xd0 or REGIONS<=p<REGIONS+0xa00 and (p-REGIONS)%256==0xc4:
            check(n==4 and value==c.sidebase+60*c.side,'stored side pointer')
            value=SIDES+60*c.side
        if c.addr[NOTICE]<=p<c.addr[NOTICE]+0x22f4:p+=NOTICE-c.addr[NOTICE]
        for a,width in ((RNG3,24),(RNG4,24),(SPEED,4),(LOCK,48),(CREATION,48)):
            if c.addr[a]<=p<c.addr[a]+width:p+=a-c.addr[a];break
        c.writes.append((p,n,value))
    def visit(vm,p,n,h):
        sp=vm.reg_read(SP);this=vm.reg_read(CX)
        def arg(i):return rd(c,sp+4+i*4)
        def pt(i):return c.read(arg(i),12).hex()
        def xmm(i):return vm.reg_read(X0+i)&MASK
        def external(pop):
            check(c.img.code(rd(c,sp)),'external return')
            vm.reg_write(AX,0xbadd0010);vm.reg_write(DX,0xbadd0020);vm.reg_write(CX,0xbadd0030)
            vm.reg_write(SP,sp+4+4*pop);vm.reg_write(IP,rd(c,sp))
        if h==POWER:
            check(this==PLAYER,'player refresh receiver')
            c.callsites.append(('power',this,rd(c,this+0xc18),rd(c,this+0xc1c),rd(c,STATS+0x120*c.side+24)))
            if c.mode=='R':external(1)
        if h==POST:
            label,body=arg(0),arg(1)
            check(label==c.addr[NAME] and c.read(label,12)==b'SkillAttack\x00' and STACK-65536<=body<=STACK-84,'opponent command')
            payload=c.read(body,84)
            c.callsites.append(('post',this,rd(c,POOL+0x710),NAME,payload.hex()))
            c.sent.append(word(this)+word(label)+payload+word(1))
            if c.mode=='R':external(2)
        if h==TRIGGER:c.callsites.append(('immediate',arg(0),arg(1)))
        if h==DISPLAY:c.callsites.append(('panel',this))
        if h==GAIN:c.callsites.append(('gain',this,arg(0),arg(1)))
        if h==INC:c.callsites.append(('increment',this))
        if h==BIND:c.callsites.append(('bind',this,arg(0)))
        if h==SIGNAL:c.callsites.append(('signal',arg(0),arg(1)))
        if h==ERASE:
            check(this==FIELD and arg(2)==0 and arg(3)==99999 and arg(4)==0,'contact ABI')
            c.callsites.append(('erase',arg(0),pt(0),arg(1),arg(2),arg(3),arg(4)))
        if h==HIT:c.callsites.append(('overlap',(arg(0)-SHOT-0x650)//STRIDE,pt(1),arg(2)))
        if h==SHOT_END:c.callsites.append(('cancel',(this-SHOT)//STRIDE,arg(0)))
        if h==CONTACT:
            check(this==LIST,'unexpected laser owner')
            c.callsites.append(('contact',arg(0),pt(0),xmm(2),arg(2)))
        if h==CONTACT_FN:
            check(rd(c,this)==VIRTUAL,'bad laser target')
            c.callsites.append(('target',this,pt(0),arg(1),arg(2),arg(3)))
            vm.reg_write(AX,1);vm.reg_write(SP,sp+20);vm.reg_write(IP,rd(c,sp))
        if h==CIRCLE:c.callsites.append(('circle',this,arg(1),pt(1),xmm(3),arg(2),arg(3),arg(4)))
        if h==FIND:c.callsites.append(('find',this,arg(0)))
    v.hook_add(UC_HOOK_MEM_WRITE,record)
    for h in (POWER,POST,TRIGGER,DISPLAY,GAIN,INC,BIND,SIGNAL,ERASE,HIT,SHOT_END,CONTACT,CONTACT_FN,CIRCLE,FIND):
        p=h if h in (ERASE,HIT,SHOT_END,CONTACT_FN)else c.addr[h]
        v.hook_add(UC_HOOK_CODE,visit,h,begin=p,end=p)
def fixture(seed,j,a):
    state,g,q=mk.fixture(seed+'/'+hex(a),j,mk.AURA)
    b=list(map(bytearray,state));r=keyed(seed,'cast/'+hex(a)+'/'+str(j))
    side=j%2;k=SELF-LOCAL
    def own(off,value):put(b[13],k+off,value)
    own(0xcc,side);own(0xd0,SIDES+60*side)
    if a in TABLES:own(0,TABLES[a][0])
    point=q['point'];b[13][k+24:k+36]=point
    if a in [MAR,BIND]:
        for off in [4,0x88]:put(b[13],k+off+16,(r.getrandbits(32)&~1)|((j//(2 if off==4 else 4))%2))
    if a==RAN:
        own(0xf0,(-12,0,1,600)[(j//2)%4]);own(0xfc,(j//8)%4)
    if a==PL:own(0xdc,(0,0,1,MASK)[(j//2)%4]);own(0x98,(j//8)%4)
    b[14]=bytearray(rect.queue(r,j,13 if a==RAN else 46))
    stats=bytearray(r.randbytes(0x240));hud=bytearray(r.randbytes(0x100));ctrl=bytearray(r.randbytes(0x200))
    visible=j//2%2;other=(j//4)%2;owner=side^other
    live=0x87650005
    put(b[0],mark(5)+0x4d8,live);b[0][mark(5)+0x644]=1
    for off,value in ((0x540,0),(0x564,0),(0x578,0),(0x604,0),(0x2c,-1),(0x454,0)):put(b[0],mark(5)+off,value)
    for i in (0,1):
        off=i*60;t=i*0x120
        for m,x0 in [(0,FIELD),(4,PLAYER),(20,LIST),(28,CONTROL+i*256),(44,STATS+t),(48,POOLS[i])]:
            put(b[16],off+m,x0)
        put(ctrl,256*i+0x18,[0,1,2][(j//2+i)%3])
        put(stats,t+0xc0,(i^other))
        put(stats,t+0x68,(-1,0,1,2,6,7,9,15)[(j//2+i)%8])
        put(stats,t+0x6c,(-1,0,1,2,3,11)[(j//4+i)%6])
        put(stats,t+0x74,(-2,0,1,3,7,9)[(j//7+i)%6])
        row=16+0x6c*i;put(hud,row+0x64,i);put(hud,row+0x68,SIDES+60*i)
        for l in range(10):put(hud,row+0x1c+l*4,(0,live,live^65536)[(i+j+l)%3])
    if a==MAM and j%7<=3:
        put(stats,side*0x120+0x68,(j//5)%3);put(stats,side*0x120+0x74,7)
    lasers=bytearray(0x400);count=j%4
    put(lasers,20,NODE if count else 0);put(lasers,32,NODE+(count-1)*16 if count else LIST+16)
    put(lasers,VIRTUAL-LIST+48,CONTACT_FN)
    for i in range(count):
        add=NODE-LIST+i*16;item=UNIT+i*0x40
        put(lasers,add,item);put(lasers,add+4,NODE+(i+1)*16 if i+1<count else 0)
        put(lasers,item-LIST,VIRTUAL);put(lasers,item-LIST+28,1 if (j+i)%3==0 else 0)
    b.extend([stats,hud,ctrl,lasers,*contact.field(side,point)])
    amount=(-100,-1,0,1,3,6,7,10,100)[j%9]
    target=BOARD+16+side*0x6c if a==DISPLAY else STATS+side*0x120 if a in STOCK else SELF
    args=(side,)if a in (MAR,BIND)else(amount,)if a in (SET,INC)else()
    g[SCENE]=word(BOARD if visible else 0)
    return tuple(map(bytes,b)),g,dict(h=a,j=j,side=side,point=point,owner=owner,visible=visible,tgt=target,args=args,
                                       amount=amount,laser_count=count)
def move(c,rows,d,enter):
    b=list(rows)
    def address(i,p,side):
        old,new=SIDES+60*side,c.sidebase+60*side
        if not enter:old,new=new,old
        check(get(b[i],p)==old,'wrong side pointer '+str((i,p,get(b[i],p),old)))
        b[i]=paint(b[i],p,new)
    address(13,SELF-LOCAL+0xd0,d['side'])
    for i in range(10):address(22,i*256+0xc4,i//5)
    for i in range(2):address(24,16+0x6c*i+0x68,i)
    address(27,0x50,d['side'])
    for i in range(5):address(28,i*STRIDE+0x1084,d['side'])
    return tuple(b)
def run(c,b,g,d):
    a=d['h'];c.side=d['side'];c.writes=[];c.sent=[];c.os.clear();c.redirects=0;c.service_stores=[]
    start_frame(c,move(c,b,d,True),g)
    if c.mode!='R':
        c.v.mem_write(SIDES,b[16]);c.v.mem_write(SPEED,b[6])
        c.regions.extend([(SPEED,4),(c.mail,96),(c.power,4)])
        c.v.mem_write(c.mail,bytes(96));c.v.mem_write(c.power,word(0))
    try:rows,events,res=perform(c,dict(addr=a,ecx=d['tgt'],args=d['args'],limit=900000,clobber=d['j']),1)
    finally:
        if c.mode!='R':del c.regions[-3:]
    if c.mode!='R':
        check(c.redirects==sum(e[0]=='erase'for e in events) and rows[-3]==b[6],'consumer')
        check(len(c.sent)<=1 and rows[-2]==(c.sent[0]if c.sent else bytes(96)),'submission receipt')
        check(rows[-1]==word(PLAYER if any(e[0]=='power'for e in events)else 0),'refresh receipt')
        rows=rows[:-3]
    out=move(c,rows,d,False)
    return (out,events,None if a in (*STOCK,DISPLAY)else res),tuple(c.writes)
"""Independent interpretation of the interaction among callbacks, player, UI signals and allocation."""
def cast_model(b,d,z,paths,times):
    out,ev,ret=z;a=d['h'];k=SELF-LOCAL;side=d['side'];j=d['j']
    profile=bytearray(b[23]);state=bytearray(b[13]);player=bytearray(b[15]);notify=b[14]
    need=[];expect=0;pos=side*0x120;current=STATS+pos;issued=False
    def panel(i):
        t=0x120*i;row=16+0x6c*i
        need.append(('panel',BOARD+row))
        def signal(x,code):need.append(('immediate',get(b[24],row+28+4*x),code))
        def clamped(x):
            v=min(10,max(0,signed(get(profile,t+x))));put(profile,t+x,v);return v
        active=clamped(0x68);partial=clamped(0x6c)
        for n in range(active):signal(n,20);signal(n,2)
        if get(b[25],i*256+24)==1 and active<7:signal(active,7);active+=1;paths['active_extra']+=1
        if partial and active<7:signal(active,2);signal(active,17+partial);active+=1;paths['partial_icon']+=1
        for n in range(active,7):signal(n,3)
        paths['display']+=1
    def refresh():
        if d['visible']:panel(d['owner'])
    def notice(code,pan=0):
        nonlocal notify
        need.append(('notice',code,pan&MASK))
        notify=rect.expected_queue(notify,code,pan&MASK,times,paths)
    def use(h):
        n=signed(get(profile,pos+0x68));partial=signed(get(profile,pos+0x6c))
        cap=min(7,max(0,signed(get(profile,pos+0x74))))
        put(profile,pos+0x74,cap)
        if h==MAM:
            n=min(10,max(0,n));put(profile,pos+0x68,n)
            if n>=cap:paths['capped']+=1;return False
        if h in (SET,USE):
            amount=d['amount']if h==SET else n-1
            put(profile,pos+0x68,min(cap,max(0,amount)));refresh()
            paths['low'if amount<0 else 'high'if amount>cap else 'inside']+=1
        else:
            need.append(('increment',current))
            if n>=cap:put(profile,pos+0x6c,0);paths['full_count']+=1;return True
            notice(46);partial+=1
            if partial>=3:
                put(profile,pos+0x6c,0);put(profile,pos+0x68,n+1)
                need.append(('gain',current,1,1));notice(46);refresh();paths['gain']+=1
            else:put(profile,pos+0x6c,partial);paths['partial']+=1
            refresh()
        return True
    def own(off,v):put(state,k+off,v)
    def create(point):
        nonlocal issued
        label=(get(b[2])+1)&65535 or 1
        handle=(label<<16)|4;issued=True
        need.append(('create',ORIGIN,9,point,0,MASK,0));own(0xd4,handle)
        check(get(out[0],mark(4)+0x4d8)==handle and out[0][mark(4)+0x644]and get(out[2])==label,'handle publication')
        check(get(out[1],4)==ptr(6)+0x634 and get(out[3],0x238)==(get(b[3],0x238)+1)&MASK,'reservation')
        paths['created']+=1
    if a in (MAR,BIND):
        need.append(('bind',SELF,side));clock(state,k+4,0);clock(state,k+0x88,-1)
        own(0xc0,-1);own(0xcc,side);own(0xd0,SIDES+60*side)
        if a==MAR:own(0xb0,0);own(0xb4,1);own(0xd4,0)
        paths['lifetime_'+str(get(b[13],k+20)&1)]+=1
        paths['timer_'+str(get(b[13],k+0x98)&1)]+=1
    elif a==RAN:
        if signed(get(state,k+0xf0))>0:expect=1;paths['busy']+=1
        else:
            state[k+0x9c:k+0xa8]=d['point']
            x,y=struct.unpack_from('<ff',d['point'])
            px,py=[int(t*128.)&MASK for t in (x,y)]
            put(player,0xc18,px);put(player,0xc1c,py);put(profile,pos+24,400)
            need.append(('power',PLAYER,px,py,400));notice(13,520 if side else -520)
            clock(state,k+0xec,600);paths['activated']+=1
    elif a==PL:
        if get(state,k+0xdc):expect=MASK;paths['busy']+=1
        else:
            own(0xdc,1);own(0xd8,10);clock(state,k+0x88,0)
            need.append(('post',mk.target(1-side),1-side,NAME,(bytes(20)+word(4000)+bytes(60)).hex()))
            create(SELF+24);paths['requested']+=1
    elif a in STOCK:expect=None;use(a)
    elif a==DISPLAY:panel(side);expect=None
    else:
        check(a==MAM,'unknown EX')
        if not use(a):expect=1
        else:
            p=PLAYER+0x68c;spot=d['point'].hex();radius=fbits(40.)
            create(p)
            need.extend([('erase',p,spot,radius,0,99999,0),('contact',p,spot,radius,1)])
            need.extend(('target',UNIT+i*64,spot,radius,0,1)for i in range(d['laser_count'])if (j+i)%3!=0)
            token=get(b[20+side]);base=POOLS[side]+0x6414
            need.extend([('circle',POOLS[side],p,spot,radius,0,1,20),('find',POOLS[side],token)])
            i=side*0x500;record=bytearray(b[22][i:i+200])
            flags=(get(record,20)&~0x3e)|0x13
            for off,value in [(8,0),(12,base),(16,base),(20,flags),(24,radius),(32,0),(0x90,token),
                              (0x98,20),(0x9c,0),(0xa0,9999999),(0xa4,1),(0xa8,0),(0xac,0),(0xb0,0),(0xb8,0),(0xc0,side)]:
                put(record,off,value)
            record[0x34:0x7c]=d['point']+bytes(60)
            clock(record,0x7c,1)
            check(record==out[22][i:i+200],'circle record '+str(mismatch(record,out[22][i:i+200])))
            nxt=(token+1)&65535 or 1
            check(get(out[20+side])==side<<16|nxt and get(out[20+side],20)==mk.rec(side,0)+4,'live circle')
            check(out[21-side]==b[21-side]and out[29]==b[29],'unrelated circle or field')
            if nxt==1:paths['wrap']+=1
            cancelled=[e[1]for e in ev if e[0]=='cancel']
            check(set(cancelled)=={0,4}and len(cancelled)==2,'wrong cancellation '+str(cancelled))
            check(get(out[27],0x38)==get(b[27],0x38)+len(cancelled)and out[27][24:44]==bytes(20),'cursor or count')
            for i in range(5):
                u=STRIDE*i+0x1044
                check(get(out[28],u)==(4 if i in cancelled else get(b[28],u)),'active projectile')
            paths['cancelled']+=len(cancelled)
    paths.update('event_'+e[0]for e in ev)
    subset=[e for e in ev if e[0]in ('bind','power','post','create','panel','immediate','increment','gain','notice','erase','contact','target','circle','find')]
    check(need==subset,'events '+str(first_delta(need,subset))[:390])
    check(ret==expect and state==out[13]and player==out[15]and notify==out[14] and profile==out[23],
          'role result '+str((ret,expect,mismatch(state,out[13]),mismatch(player,out[15]),mismatch(notify,out[14]),mismatch(profile,out[23]))))
    check(out[16:20]==b[16:20]and out[10:13]==b[10:13]and out[6:9]==b[6:9]and out[24:26]==b[24:26],'unrelated state')
    if not(a==MAM and issued):check(out[20:23]==b[20:23]and out[26:]==b[26:],'unrelated field')
    if not issued:check(out[1:10]==b[1:10],'unrelated bank')
    if not need:check(out[:23]==b[:23]and out[24:]==b[24:]and not ev,'extra rejection side effects')

def direct(seed,n):
    plan,cs=start();obs={};bad={}
    for c in cs.values():configure(c,cs['R'].img,plan)
    times={i:struct.unpack('<h',cs['R'].read(TIMES+20*i,2))[0]for i in (13,46)}
    def scan(v,p,n,pair):
        c,a=pair
        if c.watching==a:c.blocks.add((p,n))
    for c in cs.values():
        c.watching=None
        for a in ROOTS:
            start_=c.addr[a]
            size=plan['procedures'][hex(a)]['length']if c.mode=='R'else c.img.procs[start_][0][1]
            c.v.hook_add(UC_HOOK_BLOCK,scan,(c,a),begin=start_,end=start_+size-1)
    for a in ROOTS:
        h=hex(a);row=plan['procedures'][h];paths=Counter();fails=0;hooks={};lens={}
        totals,writes=({m:hashlib.sha256()for m in cs}for _ in range(2));project=hashlib.sha256()
        for m,c in cs.items():
            p=c.addr[a];lens[m]=row['length']if m=='R'else c.img.procs[p][0][1]
            c.watching=a
        for j in range(n):
            b,g,d=fixture(seed,j,a)
            for m,c in cs.items():
                try:result,w=run(c,b,g,d)
                except Exception as e:raise ValueError((h,m,j,str(e),c.callsites[:14]))from e
                totals[m].update(trace_hash(result));writes[m].update(repr(w).encode())
                if m=='R':
                    ref=result;desired,pairs=service_writes(w,c.os);paths['pairs']+=pairs
                    project.update(repr(desired).encode())
                    try:cast_model(b,d,result,paths,times)
                    except Exception as e:raise ValueError((h,j,str(e)))from e
                elif result!=ref or desired!=w:
                    msg=dict(case=j,state=reason(ref,result)if ref!=result else None,order=first_delta(desired,w)if w!=desired else None)
                    bad.setdefault(h,{}).setdefault(m,dict(n=0,first=msg))['n']+=1;fails+=1
            paths['side_'+str(d['side'])]+=1
        blocks={}
        for m,c in cs.items():blocks[m]=c.seen(a,lens[m])
        obs[h]=dict(cases=n,models=row['details'].get('models',[]),paths=paths,expected=totals['R'].hexdigest(),hashes={m:t.hexdigest()for m,t in totals.items()},
             writes={m:t.hexdigest()for m,t in writes.items()},with_private_lock=project.hexdigest(),failures=fails,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cs.values()),failures=sum(t['failures']for t in obs.values())),observations=obs,differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
