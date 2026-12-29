"""Independent producer, vararg and queue checks. Simulate the C formatter only.
Preserve the original and candidate copy, color choice, stack guard and all control flow."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
OPTIONS=0x401f50
BUFFER=0x401a80
DEFAULT=0x401ac0
FIXED={0x403ae0:260,0x40ae90:256,0x413f60:128}
FREE=0x416360
STREAM=0x433900
WIDE=0x438390
LIMITED=0x43bb10
LABEL=0x4e75a0
FPS=0x50e8d0
ROOTS={OPTIONS,BUFFER,DEFAULT,*FIXED,FREE,STREAM,WIDE,LIMITED,LABEL,FPS}
APPEND=0x4e6c30
COPY=0x46d433
COOKIE=0x462f2d
SECPRINT=0x472bf7
COMMON=0x472bb6
FPRINT=0x472ace
WPRINT=0x472c38
ENDPOINTS={COMMON:7,SECPRINT:7,FPRINT:6,WPRINT:7}
LOCALS=0x5d1990
FORMAT=0x599b7c
Q=DATA+0x3000
HEADER=0xc78
COUNT=0x19778
QLEN=0x197b8
PT=DATA+0x20
TIMING=DATA+0x80
FMT=DATA+0x200
ARGS=DATA+0x500
OUT=DATA+0x600
LOCALE=DATA+0xc00
ENV=0xd00
def setup(c):
    v=c.v
    c.events=[];c.outside=[]
    def guard(vm,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        if c.q and ((Q+HEADER<=p and p+n<=Q+COUNT+8)):return
        c.outside.append((hex(p),n))
    def route(vm,p,n,fn):
        sp=vm.reg_read(SP);case=c.case
        def args(k):return struct.unpack('<'+'I'*k,c.read(sp+4,4*k))
        if fn==LABEL:
            obj,pos,fmt=args(3)
            check(obj==Q and fmt==case['fmt'],'unexpected label target')
            check(pos==PT if c.entry==LABEL else sp<pos and pos+12<=c.initial_sp,'unexpected point storage')
            check(c.read(pos,12)==case['pt'],'point received by label')
            c.ap=sp+16;c.position=pos
            c.events.append(('label',get(c.read(Q+COUNT+4,4)),c.read(pos,12).hex()))
        elif fn==BUFFER:
            dst,size,fmt,loc,ap=args(5)
            check([size,fmt,loc,ap]==[case['cap'],case['fmt'],case['locale'],c.ap],'wrong va_list wrapper')
            if c.q:check(sp<dst and dst+size<=c.initial_sp,'local output pointer')
            else:check(dst==OUT,'wrong direct output pointer')
            c.buffer=dst
            c.events.append(('checked',size,loc))
        elif fn==OPTIONS:c.events.append(('options',))
        elif fn==APPEND:
            pt,src=args(2)
            check(vm.reg_read(CX)==Q and pt==c.position and src==c.buffer,'queue inputs changed')
            check(c.read(src,len(case['reply']))==case['reply'],'format result lost')
            c.events.append(('append',get(c.read(Q+COUNT,4)),get(c.read(Q+COUNT+4,4))))
        elif fn==COOKIE:
            check(vm.reg_read(CX)==case['cookie'],'stack guard mismatch')
            c.events.append(('guard',))
        else:
            check(fn in ENDPOINTS and fn==case['endpoint'],'wrong output service')
            values=args(ENDPOINTS[fn]);opt=values[0]|(values[1]<<32)
            if fn==FPRINT:out,fmt,loc,ap=values[2:];cap=0
            else:out,cap,fmt,loc,ap=values[2:]
            check(out==c.buffer and ap==c.ap and fmt==case['fmt'],'argument or buffer pointer mismatch')
            check(c.read(ap,len(case['words']))==case['words'],'wrong variadic payload')
            check(c.read(fmt,len(case['format']))==case['format'],'format content changed')
            c.events.append(('format',fn,opt,cap,loc,c.read(ap,len(case['words'])).hex()))
            if fn!=FPRINT:
                check(len(case['reply'])<=case['room'],'unchecked simulated output')
                vm.mem_write(out,case['reply'])
            vm.reg_write(AX,case['n']&MASK);vm.reg_write(CX,0x11223344);vm.reg_write(DX,0x99aabbee)
            vm.reg_write(SP,sp+4);vm.reg_write(IP,get(c.read(sp,4)))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    for a in [LABEL,BUFFER,APPEND,OPTIONS,COOKIE,*ENDPOINTS]:
        loc=c.addr[a];v.hook_add(UC_HOOK_CODE,route,a,begin=loc,end=loc)
def make(r,j,a):
    env=bytearray(r.randbytes(ENV))
    opt=r.getrandbits(64);cookie=r.getrandbits(32);scale=fbits(r.choice([.5,.75,1.,1.5,2.0]))
    queue=a in (LABEL,FPS)
    q=bytearray(r.randbytes(QLEN))if queue else bytearray()
    count=r.choice([0,1,2,100,318,319,320,j%321])
    if queue:put(q,COUNT,count)
    title='%d %08X'
    x1=r.getrandbits(32);x2=r.getrandbits(32)
    vals=(x1,x2);reply=title%(signed(x1),x2)
    cap=FIXED.get(a,r.choice([32,64,128,256,260]))
    if a==FREE:cap=MASK
    if a==STREAM:cap=0
    if queue:cap=256
    locale=LOCALE if a==BUFFER and j%2 else 0
    endpoint={WIDE:WPRINT,STREAM:FPRINT,FREE:COMMON,LIMITED:COMMON}.get(a,SECPRINT)
    width=2 if a==WIDE else 1
    mode=r.choice([15,4,4,0,7,1,-1])&MASK
    control=(r.choice([2,2,1]),r.choice([3,3,4]))
    live=a!=FPS or j%8!=0
    allowed=a!=FPS or ((mode not in (15,4)or control==(2,3))and live)
    rate=single(fbits(r.choice([0.,29.9999,30.,30.1,39.9999,40.,40.1,59.8,60.,120.,r.uniform(0.,240.)])))
    put(env,TIMING-DATA+0x38,fbits(rate))
    if a==FPS:
        x,y,z=588.,470.,0.;title='%2.1ffps';reply=title%(float(rate)+.05)
        vals=struct.unpack('<II',struct.pack('<d',float(rate)+.05))
    else:x,y,z=[r.randint(-9000,9000)*.0625 for _ in range(3)]
    pt=struct.pack('<3f',x,y,z);env[PT-DATA:PT-DATA+12]=pt
    if a==LABEL and j%5==0:
        title='%0255u';reply=title%x1;vals=(x1,)
    conv='utf-16-le'if width==2 else 'ascii'
    fmt=(title+'\0').encode(conv);words=b''.join(word(t)for t in vals)
    env[FMT-DATA:FMT-DATA+len(fmt)]=fmt
    env[ARGS-DATA:ARGS-DATA+len(words)]=words
    n=len(reply)
    if not queue and a!=OPTIONS and j%4==0:
        n=r.choice([-2147483648,-17,-2,-1]);reply=''
    data=(reply+'\0').encode(conv)
    expected=[];out=env.copy();after=q.copy()
    tags=[]
    if a==OPTIONS:args=();ret='options'
    elif a==BUFFER:args=(OUT,cap,FMT,locale,ARGS);ret=max(n,-1)
    elif a in (*FIXED,FREE,STREAM):args=(OUT,FMT,*vals);ret=n if a==STREAM else max(n,-1)
    elif a==FPS:args=(TIMING,);ret=1
    elif a==LABEL:args=(Q,PT,FMT,*vals);ret=None
    else:args=(OUT,cap,FMT,*vals);ret=max(n,-1)
    if allowed:
        if queue:
            if a==FPS:
                ink=0xff5050ff if rate<30. else 0xffa0a0ff if rate<40. else MASK
                put(after,COUNT+4,ink)
                tags.append('color_%08x'%ink)
                if rate==30. or rate==40.:tags.append('threshold')
            expected.append(('label',get(after,COUNT+4),pt.hex()))
        if endpoint==SECPRINT and a!=OPTIONS:expected.append(('checked',cap,locale))
        expected.append(('options',))
        if a!=OPTIONS:
            flags=opt|int(endpoint in (COMMON,WPRINT))
            expected.append(('format',endpoint,flags,cap,locale,words.hex()))
            if n<0:tags.append('negative_status')
        if queue:
            expected.append(('append',count,get(after,COUNT+4)))
            if count<320:
                at=HEADER+316*count
                after[at:at+len(data)]=data
                for k,w in enumerate((x,y,z)):put(after,at+256+4*k,fbits(w*single(scale)))
                for target,origin in [(268,4),(272,12),(276,16),(280,52),(288,20),(292,32),(296,28),(300,36),(304,40),(308,44),(312,48)]:
                    put(after,at+target,get(after,COUNT+origin))
                put(after,COUNT,count+1)
                tags.append('append')
            else:tags.append('full')
            put(after,HEADER+316*(get(after,COUNT)-1)+292,1)
            expected.append(('guard',))
            if a==FPS:put(after,COUNT+4,MASK)
            if len(data)==256:tags.append('limit')
        elif a not in (OPTIONS,STREAM):out[OUT-DATA:OUT-DATA+len(data)]=data
    else:tags.append('suppressed_by_mode' if mode in (15,4)and control!=(2,3)else'missing_queue')
    parameters=dict(fmt=FMT,format=fmt,cap=cap,room=min(cap,512)*width,reply=data,n=n,words=words,locale=locale,pt=pt,cookie=cookie,endpoint=endpoint)
    values={LOCALS:struct.pack('<Q',opt),0x5c3d80:word(cookie),0x62c450:word(mode),0x62b254:word(control[0])+word(control[1]),0x5d1a34:word(Q if live else 0),0x62eeb0:word(scale)}
    if isinstance(ret,int):ret&=MASK
    return env,q,args,parameters,values,pack(out,after,expected,ret),expected,ret,tags
def pack(data,q,events,result):return bytes(data)+bytes(q)+repr((events,result)).encode()
def run(seed,small,big):
    plan,cpus=start()
    for c in cpus.values():
        setup(c)
        check(c.read(c.addr[FORMAT],9)==b'%2.1ffps\0','wrong rate format')
    obs={};diff={};total=0
    for a in sorted(ROOTS):
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h);qcase=a in (LABEL,FPS)
        count=big if qcase else small
        failures=0;ref=hashlib.sha256();digest={m:hashlib.sha256()for m in cpus};stats=Counter()
        for j in range(count):
            env,q,args,case,values,expected,seq,ret,tags=make(r,j,a)
            stats.update(tags);stats.update(t[0] for t in seq)
            ref.update(expected);total+=1;guard=r.randbytes(16)
            for m,c in cpus.items():
                c.case=case.copy();c.entry=a;c.q=qcase
                if a==FPS:c.case['fmt']=c.addr[FORMAT]
                c.events.clear();c.outside.clear();c.initial_sp=STACK-256-4*((c.calls+1)%27)
                c.position=PT;c.buffer=OUT
                c.ap=ARGS if a==BUFFER else c.initial_sp+(12 if a in (*FIXED,STREAM,FREE) else 16)
                for p,v in values.items():c.v.mem_write(c.addr[p],v)
                c.write(DATA,env)
                if qcase:c.write(Q-16,guard+q+guard)
                got=c.call(a,args=args,pop=0,clobber=j)
                if a==OPTIONS and got==c.addr[LOCALS]:got='options'
                data=pack(c.read(DATA,ENV),c.read(Q,QLEN)if qcase else b'',c.events,None if ret is None else got)
                digest[m].update(data)
                if qcase:check(c.read(Q-16,16)==guard==c.read(Q+QLEN,16),'write beyond last record')
                for p,v in values.items():check(c.read(c.addr[p],len(v))==v,'global modified')
                if data!=expected or c.outside:
                    failures+=1;at=mismatch(data,expected)
                    diff.setdefault(h,{}).setdefault(m,dict(case=j,first=at,expected=seq,observed=c.events.copy(),ret=[ret,got],outside=c.outside[:3],near=[expected[at:at+8].hex(),data[at:at+8].hex()]if at is not None else None))
        blocks={}
        for m,c in cpus.items():
            def length(p):
                if m!='R':return c.img.procs[c.addr[p]][0][1]
                if p in ENDPOINTS:return 65 if p!=FPRINT else 164
                if p in (COOKIE,COPY):return {COOKIE:14,COPY:90}[p]
                return plan['procedures'][hex(p)]['length']
            extras=set()
            if a!=OPTIONS:extras.add(OPTIONS);extras.add(case['endpoint'])
            if case['endpoint']==SECPRINT and a not in (OPTIONS,BUFFER):extras.add(BUFFER)
            if qcase:extras.update((APPEND,COOKIE,COPY))
            if a==FPS:extras.add(LABEL)
            for p in extras&set(ENDPOINTS):
                check(not any(c.addr[p]<t<c.addr[p]+length(p) for t,k in c.blocks),'formatting beyond defined boundary')
            blocks[m]=c.seen(a,length(a),[(p,length(p))for p in extras])
        obs[h]=dict(cases=count,failures=failures,models=row['details'].get('models',[]),paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],expected=ref.hexdigest(),hashes={m:obj.hexdigest()for m,obj in digest.items()})
    return dict(observations=obs,differences=diff,summary=dict(cases=total,roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values()),modeled=[hex(p)for p in sorted(ENDPOINTS)]))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
