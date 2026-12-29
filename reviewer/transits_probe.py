"""Observe real cross-field curve setup. Inputs, not the reference outputs, initialize live images.
Both sides have distinct player and effect-bank owners. Endpoints use explicit float32 arithmetic."""
import sys
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
import spawn_check as stock
from collections import Counter
ARCS={0x41fe00:13,0x421a90:14,0x4239f0:18,0x426700:12,0x428350:17,0x42b330:15,0x41cbb0:31,0x419720:14}
SHORT,SETUP,CURVE,EMBED,INIT,UNIT,ROUTE,INSTALL=0x401960,0x417710,0x407ba0,0x419720,0x404cf0,0x404b70,0x51b6c0,0x4c19c0
KEYS=(SHORT,*ARCS,INSTALL,ROUTE)
SIDES=0x5d1a60
ROUTE_OWNER=0x5d1bd8
OBJ=DATA+0x24020
INBOX=DATA+0x2d000
TEMPLATE=DATA+0x12000
EXTRA=DATA+0x60000
OWNER=9
LOW=OBJ-16
COUNT=0x784+32
TRAVEL=0x4037e0
def actor(i):return DATA+0x30000+i*0x2000
def gate(i):return DATA+0x40000+i*0x10000
def timer(b,t):
    if not get(b,t+16)&1:
        put(b,t+12,0);put(b,t+16,get(b,t+16)|1)
    put(b,t,MASK);put(b,t+4,0);put(b,t+8,0)
def f(x):return single(fbits(x))
def point(x,y,z=0):return struct.pack('<3f',x,y,z)
def project(p,side,ratio):
    x,y,_=struct.unpack('<3f',p)
    return point(f(f(x+320.)+(-156. if not side else 156.))*ratio,f(y+16.)*ratio)
def screen_point(p,side):
    x,y,_=struct.unpack('<3f',p);return point((476. if side else 164.)+x,y+16.)
def unit(v,range_):
    return f(f(f(v)/f(f(f(range_)/2.)-1.))-1.)
def forward(s):
    return (s*48271)%2147483647
def init(c):
    stock.setup(c)
    c.regions.extend([(LOW,COUNT)])
    c.extra=[];c.seq=[]
    def mark_call(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if k in (SHORT,NEXT):
            idx={c.addr[RNG1]:1,c.addr[RNG4]:4}[cx]
            seed=get(c.read(cx+4,4));range_=get(c.read(cx+16,4))
            check(range_!=0,'empty stream')
            c.seq.append((k,idx,seed,range_))
        if k==CURVE:
            frames=get(c.read(sp+4,4));ptrs=struct.unpack('<4I',c.read(sp+12,16))
            c.extra.append((k,cx,frames,*[c.read(t,12).hex()for t in ptrs]))
        elif k in (SETUP,INIT):c.extra.append((k,cx))
        elif k==INSTALL:c.extra.append((k,cx,get(c.read(sp+4,4)),get(c.read(sp+8,4))))
    for a in (SHORT,NEXT,CURVE,SETUP,INIT,INSTALL):
        ix=c.addr[a];c.v.hook_add(UC_HOOK_CODE,mark_call,a,begin=ix,end=ix)
def sample(seed,j,a):
    r=keyed(seed,hex(a)+':transfer:'+str(j))
    state,glob,_,_,info=seed_state(seed,j,CREATE)
    rows=list(state);bank=bytearray(rows[3]);owner=bytearray(r.randbytes(COUNT));side=(j//5)%2 if a==ROUTE else j&1
    ty=j%5;id_=(0,19,22,25,28)[ty]if a==ROUTE else ARCS.get(a,14)
    k=ORIGINALS-ORIGIN+info['chosen']*WIDTH
    template=bytearray(bank[k:k+WIDTH]);put(template,0x28,id_)
    b=bytearray(r.randbytes(84))
    def position():
        return point(r.uniform(-196,196),r.uniform(-64,430),r.uniform(-1,1))
    players=[position(),position()]
    actors=bytearray(120)
    for i in (0,1):
        put(actors,60*i+4,actor(i));put(actors,60*i+8,gate(i))
    if a==ROUTE:
        put(b,0,side);b[4:16]=position();b[16:28]=position();put(b,32,ty)
        put(owner,16+0x3c,0x87650005)
    else:
        for t in range(0,48,12):b[t:t+12]=position()
        put(b,60,side);put(b,76,(0,1,MASK,0)[j//2%4])
    # Both template and installed-object cases have a live script. Only the standalone owner supplies null cases.
    validate=j%6 if a in (EMBED,INSTALL) else 0
    put(bank,0x210,TEMPLATE)
    put(bank,SCRIPTS-ORIGIN+4*id_,0 if validate==1 else CODE)
    put(bank,0x22c,1 if validate==2 else 0)
    if a in (EMBED,INSTALL):
        owner[16+0x13c:16+0x770]=state[0][mark(4):mark(4)+WIDTH]
        for off in (0x4dc,0x4e0,0x4f4,0x544):put(owner,16+0x13c+off,0)
    if a==SHORT:
        for idx in (4,5):
            st=bytearray(rows[idx]);put(st,4,[0,1,2,0x7ffffffe,0x7fffffff,0x80000000,MASK,r.getrandbits(32)][j%8])
            put(st,16,r.choice([1,3,15,0xffff,0xffff00,0x7fffffff,MASK]))
            rows[idx]=bytes(st)
    rows[3]=bytes(bank);rows.append(bytes(owner))
    return dict(state=tuple(rows),glob=glob,info=info,banks=bytes(actors),players=players,data=bytes(b),template=bytes(template),side=side,
                animation=id_,kind=ty,clear=validate in (1,2))
def place(c,case):
    start_frame(c,case['state'],case['glob'])
    c.extra.clear();c.seq.clear()
    c.write(INBOX,case['data']);c.write(TEMPLATE+case['animation']*WIDTH,case['template'])
    c.v.mem_write(c.addr[SIDES],case['banks']);c.v.mem_write(c.addr[ROUTE_OWNER],word(EXTRA));c.write(EXTRA+0xc8,word(ORIGIN))
    for i in (0,1):
        c.write(actor(i)+0x68c,case['players'][i])
        c.write(actor(i)+0x4adc,word(0))
        c.write(gate(i)+0x4adc,word(0 if case['side']==i else ORIGIN))
def stream(data,seen,which):
    s=bytearray(data);vals=[]
    for method,index,before,limit in seen:
        if index!=which:continue
        check(get(s,4)==before and get(s,16)==limit,'RNG state ahead of use')
        after=forward(before);put(s,4,after);put(s,20,after)
        vals.append((method,after&65535 if method==SHORT else after%limit))
    return s,vals
def trajectory(c,case,a,buf,p,span,start,destination,begin,end):
    rec=(CURVE,p,span,start.hex(),destination.hex(),begin.hex(),end.hex())
    check([s for s in c.extra if s[0]==CURVE]==[rec],'curve arguments '+repr([s for s in c.extra if s[0]==CURVE])+' '+str(rec))
    check(buf[:60]==start+destination+begin+end+start and get(buf,80)==span and get(buf,84)==8,'curve write')
    check(buf[60:72]==word(MASK)+bytes(8)and get(buf,76)&1,'timer not running')
def arc(c,case,a,post,values):
    side=case['side'];b=case['data'];data=post[OWNER];old=case['state'][OWNER]
    view=bytearray(old);view[20:20+84]=b
    timer(view,16+0x58)
    view[16+0x128:16+0x138]=word(OBJ)+bytes(12)
    put(view,16+0x774,side);put(view,16+0x778,c.addr[SIDES]+60*side)
    initial=values[0][1];n=50+initial%40 if a==EMBED else 70+initial%60
    put(view,16+0x6c,n)
    ratio=single(get(case['glob'][SCALE]))
    start=project(b[:12],side,ratio);dest=project(b[12:24],1-side,ratio)
    view[16+0x70:16+0x7c]=start;view[16+0x110:16+0x128]=dest+b[12:24]
    if a not in (0x41cbb0,EMBED):put(view,16+0x780,get(b,0x48))
    check([v[0]for v in values[:3]]==[SHORT,NEXT,NEXT],'short then two normal draws')
    rng_range=get(case['state'][4],16)
    begin=point(unit(values[1][1],rng_range)*100.,200.)
    end=point(unit(values[2][1],rng_range)*100.,-300.)
    if get(b,0x4c):begin=b[24:36];end=b[36:48]
    off=16+0xb8;trajectory(c,case,a,data[off:off+88],OBJ+0xb8,n,start,dest,begin,end)
    view[off:off+60]=start+dest+begin+end+start
    timer(view,off+60);put(view,off+80,n);put(view,off+84,8)
    # The 0x634-byte embedded object is itself checked by the direct defaults suite,
    # by installation below, and byte for byte across all images.
    view[16+0x13c:16+0x770]=data[16+0x13c:16+0x770]
    check(c.extra[0]==(SETUP,OBJ)and c.extra[2]==(INIT,OBJ+0x13c),'setup order')
    if a!=EMBED:
        handle=get(post[0],mark(4)+0x4d8);put(view,16+0x138,handle)
        check(('create',ORIGIN,case['animation'],OBJ+0x70,0,MASK,0)in c.callsites,'creation input')
        if a==0x41cbb0:
            check(post[0][mark(4)+0x4ce]==6 and ('lookup',POOL,handle)in c.callsites,'missing scale override')
    if a!=EMBED or not case['clear']:check(get(data,16+0x75c)==OBJ+4,'wrong user data')
    check(data==view,'state field '+str(mismatch(view,data)))
    return paint(data,16+0x778,SIDES+60*side)
def route(c,case,post,values):
    data=post[OWNER];b=case['data'];kind=case['kind'];side=case['side']
    view=bytearray(case['state'][OWNER]);view[16:52]=b[:36]
    n=60+values[0][1]%120;s=get(case['state'][4],16)
    put(view,16+0x38,n);timer(view,16+0x24)
    start=screen_point(b[4:16],side)
    view[16+0x40:16+0x50]=word(OBJ)+bytes(12);view[16+0x50:16+0x98]=start+bytes(60)
    put(view,16+0x98,side);put(view,16+0x9c,c.addr[SIDES]+side*60)
    offset=16+0x10
    if kind==2:
        x=f(f(unit(values[-3][1],s)*48.)+single(get(case['players'][1-side])))
        put(view,offset,fbits(min(140.,max(-140.,x))))
    if kind==3:
        y=f(f(unit(values[-5][1],s)*128.)+144.)
        x=f(f(unit(values[-4][1],s)*64.)-148.)
        if not values[-3][1]&1:x=-x
        put(view,offset,fbits(min(140.,max(-140.,x))));put(view,offset+4,fbits(y))
    dest=screen_point(view[offset:offset+12],1-side)
    begin=point(unit(values[-1][1],s)*100.,-400.)
    end=point(unit(values[-2][1],s)*100.,120.)
    slot=4 if kind else 5
    where=mark(slot);handle=get(post[0],where+0x4d8)
    check(('lookup',POOL,handle)in c.callsites,'trajectory not resolved')
    put(view,16+0x3c,handle)
    trajectory(c,case,ROUTE,post[0][where+0x90:where+0xe8],ptr(slot)+0x90,n,start,dest,begin,end)
    check(view==data,'route field '+str(mismatch(view,data)))
    return paint(data,16+0x9c,SIDES+60*side)
def procedure(c,a,j,case):
    rows=case['state'];target=OBJ;args=(INBOX,)
    if a==SHORT:target=c.addr[RNG1 if j%3 else RNG4];args=()
    elif a==INSTALL:target=ORIGIN;args=(OBJ+0x13c,case['animation'])
    out=c.call(a,target,args=args,clobber=j,limit=300000)
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'state boundary '+repr(c.bad[:3]))
    check(c.read(INBOX,84)==case['data']and c.read(c.addr[SIDES],120)==case['banks'],'read-only input')
    check(c.read(TEMPLATE+case['animation']*WIDTH,WIDTH)==case['template'],'template mutation')
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'unfinished guard')
    post=[c.read(p,n)for p,n in c.regions]
    s1,draws=stream(rows[4],c.seq,1);s4,four=stream(rows[5],c.seq,4)
    check(post[4]==s1 and post[5]==s4 and rows[6]==post[6],'global state')
    if a==SHORT:
        v=out&65535
        check(len(c.seq)==1 and v==(draws or four)[0][1]and c.callsites==[('enter',1),('leave',1)],'bad short draw')
        check(all(x==old for i,(x,old)in enumerate(zip(post,rows))if i not in (4,5)),'unintended output')
    elif a==INSTALL:
        v=None
        check(post[-1][:16+0x13c]==rows[-1][:16+0x13c]and post[-1][16+0x770:]==rows[-1][16+0x770:],'install overflow')
    else:
        check(out==0,'caller return');v=out
        post[OWNER]=route(c,case,post,draws)if a==ROUTE else arc(c,case,a,post,draws)
    if a in (INSTALL,EMBED):
        check(c.extra[-1]==(INSTALL,ORIGIN,OBJ+0x13c,case['animation']),'wrong embedded method')
        ins=post[OWNER][16+0x13c:16+0x770];cleared=case['clear']
        check(get(post[0],0xb4)==(get(rows[0],0xb4)+int(not cleared))&MASK,'install count')
        if cleared:check(ins==bytes(WIDTH),'uncleared invalid entry')
        else:check(get(ins,0x28)==case['animation'] and ('run',OBJ+0x13c)in c.callsites,'embedded VM not executed')
    if a in ARCS and a!=EMBED or a==ROUTE and case['kind']:
        check(get(post[1],4)==get(rows[0],mark(4)+0x638) and post[0][mark(4)+0x644],'free list unchanged')
        check(get(post[0],mark(4)+0x4d8)==((((get(rows[2])+1)&65535)or 1)<<16|4),'wrong new handle')
        check(('template',ORIGIN,ptr(4),case['animation'])in c.callsites,'template selection')
    return tuple(post),(tuple(c.callsites),tuple(c.extra),tuple(c.seq)),v
def run(seed,n,only=()):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():init(c)
    for a in KEYS:
        if only and a not in only:continue
        h=hex(a);row=plan['procedures'][h];r=Counter();bad=0;hooks={}
        hashes={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            p=c.addr[a];size=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+size-1),size)
        for j in range(n):
            case=sample(seed,j,a)
            for m,c in cpus.items():
                place(c,case)
                try:actual=procedure(c,a,j,case)
                except Exception as ex:raise ValueError((h,m,j,str(ex),str(c.extra)[:150],str(c.callsites)[:160]))from ex
                if m=='R':want=actual
                hashes[m].update(trace_hash(actual))
                if actual!=want:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(j=j,delta=str(reason(want,actual))[:348]))
            r['side_'+str(case['side'])]+=1;r['rng1']+=sum(i[1]==1 for i in c.seq);r['rng4']+=sum(i[1]==4 for i in c.seq)
            if a in ARCS:r['override' if get(case['data'],76)else'generated']+=1
            if a==ROUTE:r['type_'+str(case['kind'])]+=1
            if a in (INSTALL,EMBED):r['clear'if case['clear']else'run']+=1
        marks={}
        for m,c in cpus.items():
            idx,size=hooks[m];c.v.hook_del(idx);marks[m]=c.seen(a,size)
        d={m:q.hexdigest()for m,q in hashes.items()}
        obs[h]=dict(cases=n,failures=bad,models=row['details']['models'],paths=r,expected=d['R'],hashes=d,blocks=marks,
           same_observed_blocks=marks['R']==marks['A']==marks['B'])
    return dict(summary=dict(cases=n*len(obs),roots=len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())),
            observations=obs,differences=errors,os=cpus['R'].os)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),[int(h,16)for h in sys.argv[3:]])))
