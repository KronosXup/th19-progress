"""Test the two callbacks with real label wrappers, append, copy and guards.
Only the bounded CRT formatting endpoint is a service. No device calls."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from labels_probe import LABEL,BUFFER,OPTIONS,APPEND,COPY,COOKIE,SECPRINT,LOCALS,Q,HEADER,COUNT,QLEN
CALLER,METHOD=0x552530,0x552640
MENU=DATA+0x600
N=304
TITLE,EFFECT,QUIT,CURSOR=0x5a0e6c,0x5a0e78,0x5a0e80,0x5a0e88
FORMATS={TITLE:b'Sound Test\n',EFFECT:b'S.E. %d',QUIT:b'Quit',CURSOR:b'>'}
GLOBALS=(0x5c3d80,0x5d1a34,0x62eeb0)
def f(x):return single(fbits(x))
def position(x,y):return struct.pack('<3f',x,y,0.)
def observe(c):
    c.events=[];c.outside=[]
    def track(vm,t,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK or Q+HEADER<=p and p+n<=Q+COUNT+8:return
        c.outside.append((p,n))
    def enter(vm,p,n,a):
        sp=vm.reg_read(SP)
        def args(n):return struct.unpack('<'+'I'*n,c.read(sp+4,n*4))
        if a==LABEL:
            q,pt,fmt=args(3)
            check(q==Q and sp<pt and pt+12<=c.high,'receiver and coordinate pointer')
            key,=[h for h in FORMATS if c.addr[h]==fmt]
            c.key=key;c.pos=pt;c.ap=sp+16;c.fmt=fmt
            c.words=c.read(c.ap,4 if key==EFFECT else 0)
            c.events.append(('label',key,c.read(pt,12),c.words,get(c.read(Q+COUNT+4,4))))
        elif a==BUFFER:
            buf,size,fmt,locale,ap=args(5)
            check(size==256 and fmt==c.fmt and not locale and ap==c.ap and sp<buf and buf+size<=c.high,'wrapper ABI')
            c.buf=buf;c.events.append(('buffer',size))
        elif a==OPTIONS:c.events.append(('options',))
        elif a==SECPRINT:
            lo,hi,dest,cap,fmt,locale,ap=args(7)
            check(dest==c.buf and cap==256 and not locale and c.fmt==fmt and c.ap==ap,'formatter stack')
            active=c.read(fmt,len(FORMATS[c.key])+1)
            check(active==FORMATS[c.key]+bytes(1)and c.read(ap,len(c.words))==c.words,'format payload')
            data=active[:-1]
            if c.words:data=data%signed(get(c.words))
            check(len(data)<cap,'format overflow')
            c.response=data+bytes(1);vm.mem_write(dest,c.response)
            c.events.append(('format',c.key,c.words,lo+(hi<<32)))
            vm.reg_write(AX,len(data));vm.reg_write(CX,0x286433);vm.reg_write(DX,0xdededa)
            vm.reg_write(SP,sp+4);vm.reg_write(IP,get(c.read(sp,4)))
        elif a==APPEND:
            pt,msg=args(2)
            check(vm.reg_read(CX)==Q and pt==c.pos and msg==c.buf and c.read(msg,len(c.response))==c.response,'queue inputs')
            c.events.append(('append',get(c.read(Q+COUNT,4)),get(c.read(Q+COUNT+4,4))))
        else:
            check(a==COOKIE and vm.reg_read(CX)==c.cookie,'stack guard')
            c.events.append(('guard',))
    c.v.hook_add(UC_HOOK_MEM_WRITE,track)
    for h in [LABEL,BUFFER,OPTIONS,APPEND,COOKIE,SECPRINT]:
        at=c.addr[h];c.v.hook_add(UC_HOOK_CODE,enter,h,begin=at,end=at)
def fixture(r,j,count=None):
    obj=bytearray(r.randbytes(N));q=bytearray(r.randbytes(QLEN))
    choice=r.choice([-2147483648,-10,-1,0,1,2,1234,2147483647,r.randint(-100,100)])
    effect=r.choice([-2147483648,-1,0,1,9999,2147483647,r.randrange(-500,500)])
    put(obj,0x20,(1,0,1,MASK,3,1)[j%6]);put(obj,0x24,choice);put(obj,0xfc,effect)
    if count is None:count=(0,1,316,317,318,319,320,100,r.randrange(321))[j//2%9]
    put(q,COUNT,count)
    opt=r.getrandbits(64);cookie=r.getrandbits(32);scale=r.choice([0.,0.5,0.75,1.,1.25,1.5,2.])
    return bytes(obj),bytes(q),(opt,cookie,scale)
def model(obj,q,env):
    opt,_,scale=env;target=bytearray(q);events=[]
    selected=signed(get(obj,36));num=signed(get(obj,252));full=get(obj,32)==1
    items=[(TITLE,0,0)]
    if full:items+=[(EFFECT,42,16),(QUIT,42,26),(CURSOR,32,f(f(f(selected)*10)+16))]
    color=get(q,COUNT+4)
    for tag,x,y in items:
        data=word(num)if tag==EFFECT else b''
        text=(b'S.E. '+str(num).encode('ascii')if tag==EFFECT else FORMATS[tag])+b'\0'
        count=get(target,COUNT)
        events.extend([('label',tag,position(x,y),data,color),('buffer',256),('options',),('format',tag,data,opt),('append',count,color),('guard',)])
        if count<320:
            at=HEADER+316*count
            target[at:at+len(text)]=text
            for k,v in enumerate((x,y,0.)):put(target,at+256+4*k,fbits(f(v)*scale))
            for dst,source in [(268,4),(272,12),(276,16),(280,52),(288,20),(296,28),(300,36),(304,40),(308,44),(312,48)]:
                put(target,at+dst,get(q,COUNT+source))
            put(target,COUNT,count+1)
        put(target,HEADER+316*(get(target,COUNT)-1)+292,1)
    if full:put(target,COUNT+4,MASK)
    return obj,bytes(target),events,1,True
def invoke(c,a,obj,q,env,j):
    opt,cookie,scale=env
    c.cookie=cookie;c.high=STACK-256-4*((c.calls+1)%27);c.events.clear();c.outside.clear()
    c.write(MENU,obj);c.write(Q,q)
    values=(struct.pack('<Q',opt),word(cookie),word(Q),word(fbits(scale)))
    for h,v in zip((LOCALS,*GLOBALS),values):c.v.mem_write(c.addr[h],v)
    z=c.call(a,clobber=j,limit=200000,**(dict(args=(MENU,),pop=0)if a==CALLER else dict(ecx=MENU)))
    clean=not c.outside and all(c.read(c.addr[h],len(v))==v for h,v in zip((LOCALS,*GLOBALS),values))
    return c.read(MENU,N),c.read(Q,QLEN),c.events[:],z,clean
def blob(t):return t[0]+t[1]+repr(t[2:]).encode()
def coverage(c,a,plan):
    def n(h):
        if c.mode!='R':return c.img.procs[c.addr[h]][0][1]
        if h in (COPY,COOKIE,SECPRINT):return {COPY:90,COOKIE:14,SECPRINT:65}[h]
        return plan['procedures'][hex(h)]['length']
    return c.seen(a,n(a),[(h,n(h))for h in (LABEL,BUFFER,OPTIONS,SECPRINT,APPEND,COPY,COOKIE)])
def direct(seed,n):
    plan,cpus=start();obs={};bad={}
    for c in cpus.values():observe(c)
    for a in (CALLER,METHOD):
        h=hex(a);r=keyed(seed,'text/'+h);truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};failed=0;paths=Counter()
        for j in range(n):
            obj,q,env=fixture(r,j);want=model(obj,q,env)
            paths['menu' if len(want[2])>6 else 'title']+=1
            paths['calls']+=len(want[2])//6;paths['full']+=get(q,COUNT)==320
            paths['negative']+=signed(get(obj,252))<0 and get(obj,32)==1
            truth.update(blob(want))
            for m,c in cpus.items():
                got=invoke(c,a,obj,q,env,j);hashes[m].update(blob(got))
                if got!=want:
                    failed+=1
                    t=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=dict(case=j,queue=mismatch(got[1],want[1]),
                          ret=got[3],event=mismatch(want[2],got[2]),clean=got[4])))
                    t['n']+=1
        blocks={m:coverage(c,a,plan)for m,c in cpus.items()}
        obs[h]=dict(cases=n,paths=paths,failures=failed,expected=truth.hexdigest(),hashes={m:t.hexdigest()for m,t in hashes.items()},
              models=['bounded CRT formatter from actual arguments'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=obs,differences=bad,summary=dict(cases=n*2,roots=2,invocations=n*6,failures=sum(q['failures']for q in obs.values())))
def history(seed,n):
    plan,cpus=start();r=keyed(seed,'labels/restore')
    for c in cpus.values():observe(c)
    hist=Counter();ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus}
    for j in range(n):
        obj,q,env=fixture(r,j,j%315)
        q=paint(q,COUNT+4,r.getrandbits(24)|0xaa000000)
        short=paint(obj,32,0);long=paint(obj,32,1)
        first=model(short,q,env);target=model(short,first[1],env)
        ref.update(blob(first)+blob(target))
        for name,c in cpus.items():
            a=invoke(c,CALLER,short,q,env,j);snap=a[1]
            b=invoke(c,METHOD,short,snap,env,j)
            check(a==first and b==target,'direct menu path')
            other=invoke(c,CALLER,long,snap,env,j)
            check(other==model(long,snap,env),'speculative path')
            fixed=invoke(c,METHOD,short,snap,env,j)
            check(fixed==b,'correction mismatch');hist['corrected']+=1
            for k,label in [(COUNT,'omitted_count'),(COUNT+4,'omitted_color')]:
                broken=paint(snap,k,get(other[1],k))
                check(invoke(c,METHOD,short,broken,env,j)!=b,'missing negative '+label)
                hist[label]+=1
            hashes[name].update(blob(a)+blob(fixed))
    return dict(summary=dict(roots=2,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),
             history=hist,expected=ref.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},additional_credit=0,differences={})
if __name__=='__main__':print(json.dumps((history if sys.argv[-1]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
