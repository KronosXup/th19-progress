"""Direct role methods and the horizontal queue adapter. Screen and projectile endpoints
are modeled here, then checked with real consumer code in the separate activation trace."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
RAN,MARISA,PAN=0x419000,0x53d9b0,0x4bb8a0
FLASH,FIELD,LIST,MAKE,FIND=0x4b9f00,0x4ee0d0,0x5303f0,0x51f320,0x520240
TIMES,SPEED,TABLE,ANM,NOTICE,PLAY,STOP_NOTE=0x5c4e0a,0x5c6418,0x596da0,0x5d19bc,0x625440,0x4bb8d0,0x4bb7d0
SIDE=0x5d1a60;B=DATA+0x200;N=0xd300;O=B+0x40;STATS=B+0x270;LOCAL=B+0x470
VIEW=B+0x640;LASER=B+0x800;MAN=B+0x1000;PLAYER=B+0x3400;TIMER=PLAYER+0x2074
EFFECT=B+0x6000;LIVE=EFFECT+0x6414;SPARE=EFFECT+0x643c;RECORD=B+0xc600
QUEUE_SIZE=0x22f4
def f(x):return single(fbits(x))
def g(c,p):return get(c.read(p,4))
def wr(b,p,*words):
    for i,v in enumerate(words):put(b,p-B+4*i,v)
def slot(i):return MAN+0x754+i*0x64c
def init(c,plan):
    v=c.v;v.hook_del(c.hook);c.sides=c.addr[SIDE+48]-48;c.q=c.addr[NOTICE]
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    if c.mode!='R':check(c.sides==c.img.symbols['_drop_sides'],'side base')
    check(g(c,c.addr[TABLE])==c.addr[SPEED],'clock table')
    v.mem_write(c.addr[ANM],word(MAN));v.mem_write(c.addr[SPEED],word(fbits(1.)))
    v.mem_protect(c.q&~4095,((c.q+QUEUE_SIZE+4095)&~4095)-(c.q&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.locations={};c.width={}
    def touched(vm,k,p,n,x,_):
        if STACK-65536<=p and p+n<=STACK:return
        if p==0 and n==4 and c.entry!=PAN:return
        if p==c.addr[SPEED] and n==4:p=SPEED
        elif c.q<=p and p+n<=c.q+QUEUE_SIZE:p+=NOTICE-c.q
        elif 0x1a000000 <= p and p+n <= 0x1a816000:pass
        else:
            check(c.entry!=PAN and B<=p and p+n<=B+N,'bad target '+hex(p))
            if RECORD<=p<RECORD+0x400 and (p-RECORD)%256==0xc4 and n==4:
                check(x&MASK==c.sides+c.side*60,'record side')
                x=SIDE+c.side*60
        c.writes.append((p,n,x&((1<<(8*n))-1)))
    def entry(vm,p,n,h):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX)
        arg=lambda i:g(c,sp+4+i*4)
        if h==PLAY:
            check(cx==c.q,'wrong notice instance')
            c.events.append(('notice',arg(0),arg(1)))
        elif h==STOP_NOTE:c.events.append(('stop',arg(0)))
        elif h==FLASH:
            c.events.append(('screen',cx,vm.reg_read(DX),arg(0),arg(1),arg(3),arg(4)))
        elif h in (LIST,FIELD):
            check(cx==(LASER if h==LIST else 0x1a000000),'foreign area')
            if h==FIELD:check(arg(3)==arg(4)==0,'unexpected field mode')
            a=arg(2)if h==FIELD else vm.reg_read(X0+3)&MASK
            c.events.append(('list'if h==LIST else'field',c.read(arg(0),12),c.read(arg(1),12),a))
        elif h==MAKE:
            check(cx==EFFECT,'foreign pool')
            c.events.append(('add',c.read(arg(1),12),vm.reg_read(X0+3)&MASK,*[arg(i)for i in range(2,6)]))
        elif h==FIND:
            check(cx==EFFECT,'lookup side')
            c.events.append(('find',arg(0)))
        elif h==0x4cb830:c.events.append(('signal',arg(0),arg(1)))
        if h==FLASH:
            check(c.img.code(g(c,sp)),'external return')
            vm.reg_write(AX,0);vm.reg_write(CX,0x44221100);vm.reg_write(DX,0x44660021)
            for i in range(4):vm.reg_write(X0+i,0x7fc04320+i)
            vm.reg_write(SP,sp+(24 if h==FIELD else 4));vm.reg_write(IP,g(c,sp))
    def block(vm,p,n,h):
        at=p-c.addr[h];check(0<=at and at+n<=c.width[h],'block escape '+hex(h))
        c.locations[h].add((at,n))
    v.hook_add(UC_HOOK_MEM_WRITE,touched)
    for h in (FLASH,FIELD,LIST,MAKE,FIND,PLAY,STOP_NOTE,0x4cb830):
        p=c.addr[h];v.hook_add(UC_HOOK_CODE,entry,h,begin=p,end=p)
    for h in (RAN,MARISA,PAN):
        p=c.addr[h];c.width[h]=plan['procedures'][hex(h)]['length']if c.mode=='R'else c.img.procs[p][0][-1]
        c.locations[h]=set();v.hook_add(UC_HOOK_BLOCK,block,h,begin=p,end=p+c.width[h]-1)
def queue(r,j,code):
    orig=bytearray(r.randbytes(QUEUE_SIZE))
    for i in range(12):put(orig,28+520*i,code+100+i);put(orig,32+520*i,0)
    spot=(j//8)%12
    if j%8<7:
        put(orig,28+520*spot,-1 if j%8 in (0,1) else code)
        put(orig,32+520*spot,(0,0,0,1,59,60,65)[j%8])
    return bytes(orig)
def expected_queue(buf,id,pan,times,paths):
    out=bytearray(buf)
    for i in range(12):
        at=28+520*i;code=signed(get(out,at))
        if code<0:
            put(out,at,id);put(out,at+4,1);put(out,at+8,pan);put(out,0x1a88+24*id,times[id])
            paths['new']+=1;break
        if code==id:
            n=get(out,at+4)
            if n>=60:paths['full']+=1;break
            paths['limit'if n==59 else'append']+=1
            put(out,at+8+n*4,pan);put(out,at+4,n+1);break
    else:paths['no_row']+=1
    return bytes(out)
def setup_role(r,j,h,active=False):
    b=bytearray(r.randbytes(N));side=j%2
    n=8 if active else (1,4,9,16,20,44)[(j//2)%6];i=1 if active else (1,2,n-1,n,n+1,n+9,n+10,n+11)[(j//12)%8]
    if i<1:i=1
    first=550 if active else (-1,0,524,4900,2500,1721,3499)[j%7]
    scale=fbits(19.25 if h==MARISA else 39.5)
    point=struct.pack('<3f',r.uniform(-140,140),0 if h==MARISA else r.uniform(36,390),r.uniform(-1,1))
    b[O+0x30-B:O+0x3c-B]=point
    def clock(p,t):wr(b,p,t-1,t,fbits(float(t)),0,1)
    wr(b,O+4,n);clock(O+8,i-1)
    for a,x,y,meth in [(O+0x88,first,0,0),(O+0xc8,fbits(1.),scale,4)]:
        wr(b,a,x,y,0,0,0);clock(a+20,i-1);wr(b,a+40,n,meth)
    wr(b,O+0xc0,side,LOCAL)
    wr(b,LOCAL,VIEW,PLAYER);wr(b,LOCAL+0x14,LASER);wr(b,LOCAL+0x2c,STATS,EFFECT)
    wr(b,LASER+0x14,0);wr(b,LASER+0x24,0,0,0,0,0)
    saved=(-1,0,100,2500,3100,480)[(j//3)%6];wr(b,STATS+0x24,first,saved)
    wr(b,TIMER+12,j%4,(j//8)%2)
    for ix in range(3):
        p=slot(ix);wr(b,p+0x4d8,((ix+1)<<16)+ix);b[p+0x644-B]=1
        wr(b,p+0x540,0);wr(b,p+0x604,0)
    main=(0x20001 if active else(0x20001,0,0xef0001)[(j//7)%3])
    secondary=0x30002 if active or j%3 else 0;wr(b,O+0x78,main,secondary)
    key=(side<<16)+(65535 if j%4<2 else 53)
    wr(b,EFFECT+0x6410,key);wr(b,EFFECT+0x647c,side)
    wr(b,LIVE,0,0,0,0,LIVE,0,0,0,0,0);wr(b,SPARE,0,RECORD+4,0,0,RECORD+772)
    for k in range(4):
        p=RECORD+k*256;wr(b,p,0,p,p+260 if k<3 else 0,p-252 if k else SPARE,SPARE)
        wr(b,p+0xc4,0)
    args=dict(h=h,n=n,i=i,side=side,key=key,main=main,secondary=secondary,point=point,first=first,saved=saved,last=single(scale))
    return bytes(b),queue(r,j,44),args
def reset(c,data,q,side,edge):
    c.v.mem_write(c.q,q);c.side=side
    if data is not None:
        c.write(B-16,edge+data+edge)
        sides=bytearray(120);put(sides,60*side+48,EFFECT)
        c.v.mem_write(c.sides,bytes(sides))
def fire(c,h,j,edge,notice=None):
    c.entry=h;c.writes=[];c.events=[]
    if h==PAN:
        ident,value=notice
        ret=c.call(h,ecx=c.q,args=(ident,),fp=(0x7fc000cc,0x1234,value),clobber=j)
        return b'',c.read(c.q,QUEUE_SIZE),tuple(c.events),None
    ret=c.call(h,ecx=O,limit=1200000,clobber=j)
    check(edge==c.read(B-16,16)==c.read(B+N,16)and g(c,0)==MASK,'bad guard or exception head')
    data=bytearray(c.read(B,N))
    for i in range(4):
        at=RECORD+i*256+0xc4-B
        if get(data,at):
            check(get(data,at)==c.sides+c.side*60,'owner linkage');put(data,at,SIDE+c.side*60)
    return bytes(data),c.read(c.q,QUEUE_SIZE),tuple(c.events),ret
def validate(result,args,paths):
    b,q,events,status=result
    h,n,i,side,key,main,emission,point,first,saved,last=args.values()
    read=lambda p:get(b,p-B)
    check(status==int(i>=n+10)and read(O+12)==i,'timer or exit')
    amount=int(f(f(-first*f(i/n))+first))if i<n else 0
    if i>=n+10:amount=saved
    check(read(STATS+0x24)==max(0,min(2500,amount)),'profile meter')
    paths['side'+str(side)]+=1
    stream=[]
    if i<n:
        paths['active']+=1
        check(read(TIMER+4)==40 and read(TIMER)==39,'protected timer')
        t=f(1.-f(i/n));scale=f(1.+f(f(last-1.)*f(1.-f(t*t))))
        check(read(O+0xf8)==fbits(scale),'active scale')
        if main==0x20001:
            paths['present']+=1
            check(read(slot(1)+0x54)==fbits(scale) and read(slot(1)+0x58)==fbits(1. if h==MARISA else scale)
                  and b[slot(1)+0x614-B:slot(1)+0x620-B]==point,'animation position')
        else:paths['absent']+=1
        if h==RAN and emission:check(b[slot(2)+0x614-B:slot(2)+0x620-B]==point,'second handle')
        if h==MARISA:point=paint(point,4,fbits(224.))
        width=fbits(f(scale*(2 if h==MARISA else 7)));height=fbits(448. if h==MARISA else scale)
        size=word(width)+word(height)+word(0)
        for j,a in enumerate([0]if h==MARISA else[0,fbits(1.5707963267948966)]):
            stream.extend([('field',point,size,a),('list',point,size,a),('add',point,width,height,a,1,20),('find',key)])
            base=RECORD+256*j
            check(read(base+0x90)==key and read(base+0x14)&0x11==0x11 and read(base+0x24)==a and
                read(base+0x2c)==width and read(base+0x30)==height and read(base+0xc4)==SIDE+side*60,'marker')
            paths['wrapped']+=int((key&65535)==65535)
            key=(side<<16)+(((key+1)&65535)or 1)
        check(read(EFFECT+0x6410)==key,'generation')
    elif i==n:
        paths['threshold']+=1
        stream=[('signal',emission,1),('signal',main,1),('screen',1,15,6,6,103,side),('stop',49),('notice',44,0)]
    elif i>=n+10:paths['expired']+=1
    else:paths['cooldown']+=1
    check(tuple(stream)==events,'unexpected call sequence '+str((stream[:4],events[:4])))
def digest(x):return hashlib.sha256(x[0]+x[1]+repr(x[2:]).encode()).digest()
def direct(seed,n):
    plan,cs=start();obs={};bad={}
    for c in cs.values():init(c,plan)
    life={}
    for i in range(90):
        values={struct.unpack('<h',c.read(c.addr[TIMES]+i*20,2))[0]for c in cs.values()}
        check(len(values)==1,'different notice lifetime');life[i]=values.pop()
    for h in (PAN,MARISA,RAN):
        r=keyed(seed,'area/'+hex(h));paths=Counter();truth=hashlib.sha256()
        hashes,writes=({m:hashlib.sha256()for m in cs}for _ in range(2))
        count=n*2 if h==PAN else n
        for j in range(count):
            edge=r.randbytes(16)
            if h==PAN:
                idx=j%90;position=fbits([-192.,192.,0.,-0.,1.125,-2.59,r.uniform(-360,360)][j%7])
                key=int(f(f(single(position)*1000.)/192.))&MASK
                b=None;q=queue(r,j,idx);arg=(idx,position);side=0
                want=(b'',expected_queue(q,idx,key,life,paths),(('notice',idx,key),),None)
            else:b,q,meta=setup_role(r,j,h);arg=None;side=meta['side']
            for m,c in cs.items():
                reset(c,b,q,side,edge);got=fire(c,h,j,edge,arg)
                if m=='R':
                    if h!=PAN:
                        try:validate(got,meta,paths)
                        except Exception as exc:raise ValueError((hex(h),j,str(exc)))from exc
                        want=got
                    truth.update(digest(want));order=c.writes.copy()
                hashes[m].update(digest(got));writes[m].update(repr(c.writes).encode())
                if got!=want or order!=c.writes:
                    report=dict(case=j,mem=mismatch(want[0],got[0]),queue=mismatch(want[1],got[1]),calls=got[2]==want[2],
                       wrong_order=order!=c.writes,first=[[i,x,y]for i,(x,y)in enumerate(zip(order,c.writes))if x!=y][:2])
                    check(m!='R','original '+str(report));d=bad.setdefault(hex(h),{}).setdefault(m,dict(n=0,first=report));d['n']+=1
        coverage={}
        for m,c in cs.items():
            loc=sorted(c.locations[h]);coverage[m]=dict(body=c.width[h],blocks=loc,covered=len({i for a,b in loc for i in range(a,a+b)}))
        obs[hex(h)]=dict(cases=count,paths=paths,models=[]if h==PAN else['screen allocation','projectile consumer'],
            failures=len(bad.get(hex(h),{})),hashes={m:z.hexdigest()for m,z in hashes.items()},expected=truth.hexdigest(),
            blocks=coverage,same_observed_blocks=coverage['R']==coverage['A']==coverage['B'],writes={m:z.hexdigest()for m,z in writes.items()})
    return dict(summary=dict(roots=3,cases=sum(z['cases']for z in obs.values()),invocations=sum(c.calls for c in cs.values()),failures=len(bad)),observations=obs,differences=bad)
def history(seed,n):
    plan,cs=start();totals=Counter();hashes={m:hashlib.sha256()for m in cs}
    for c in cs.values():init(c,plan)
    for h in (RAN,MARISA):
        for j in range(n):
            r=keyed(seed,'rect-restore/'+hex(h)+'/'+str(j))
            b,q,meta=setup_role(r,j,h,True);edge=r.randbytes(16)
            for m,c in cs.items():
                def snap():
                    check(g(c,0)==MASK,'exception head')
                    return c.read(B,N),c.read(c.q,QUEUE_SIZE)
                def back(saved,ignore=None):
                    data,notices=saved
                    if ignore:data=paint(data,ignore-B,g(c,ignore))
                    reset(c,data,notices,meta['side'],edge)
                def call():
                    result=fire(c,h,j,edge)
                    return digest(result)+repr(c.writes).encode()
                reset(c,b,q,meta['side'],edge);before=snap()
                first=call();mid=snap();second=call();end=snap()
                check(g(c,O+12)==2 and g(c,RECORD+0x14)&0x11==0x11,'direct live path')
                back(before)
                c.write(O+0xc8,word(fbits(2.)))
                wrong=call()
                check(wrong!=first,'wrong scale undetected')
                back(before,EFFECT+0x6410);lost=call()
                check(lost!=first,'missing generation');totals['omitted_generation']+=1
                back(before,O+12);late=call()
                check(late!=first,'late clock');totals['omitted_age']+=1
                back(mid);check(call()==second and snap()==end,'middle restore');totals['midpoint']+=1
                back(before);check(call()==first and call()==second and snap()==end,'entry replay');totals['corrected']+=1
                hashes[m].update(first+second+wrong+lost+late)
    h={m:v.hexdigest()for m,v in hashes.items()};check(len(set(h.values()))==1,'different trace')
    return dict(summary=dict(cases=2*n,roots=2,windows=2*n,invocations=sum(c.calls for c in cs.values()),failures=0),
         history=totals,hashes=h,expected=h['R'],differences={})
if __name__=='__main__':
    mode=sys.argv[3];check(mode in ('direct','history'),'unknown selection')
    print(json.dumps((direct if mode=='direct'else history)(sys.argv[1],int(sys.argv[2]))))
