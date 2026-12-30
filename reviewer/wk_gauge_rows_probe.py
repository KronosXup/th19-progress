"""Real gauge actions, sprite lookup, child animation, numeric script and live queue effects.
The archived OS thread/lock model remains. No slot, count, sprite or scene methods are replaced."""
import sys
sys.path[:0]=['/judge','/libpy']
from feedback_probe import *
LIFE,EVENT,SHOW,LOSS,SET,DEC=0x5141c0,0x515200,0x5142f0,0x537750,0x537820,0x537af0
ROOTS=(LIFE,EVENT,SHOW,LOSS,SET,DEC)
SIGNAL,HIDE=0x4cb7a0,0x4cb420
SCENE_PTR,SIDE_ARRAY,SECONDARY_PTR=0x5d1a50,0x5d1a60,0x5d1a34
SCENE=DATA+0x9000; PROFILE=DATA+0xa000; CONTROL=DATA+0xa300; EXTRA=DATA+0xb000
TEMPLATE=DATA+0x12000;SECONDARY=DATA+0x22000
CAPACITY=48
PROFILE_STRIDE=0x100
ROW=0x10
def prepare(c,a):
    setup(c)
    c.v.mem_map(POOL+0x6000,((mark(CAPACITY)+4095)&~4095)-0x6000,UC_PROT_READ|UC_PROT_WRITE)
    c.regions[0]=(POOL,mark(CAPACITY))
    for p,n in [(SCENE_PTR,4),(SIDE_ARRAY,120),(SECONDARY_PTR,4)]:protect(c,c.addr[p],n)
    check(c.addr[SIDE_ARRAY]+0x1c==c.addr[0x5d1a7c]and c.addr[SIDE_ARRAY]+0x2c==c.addr[0x5d1a8c],'inconsistent side fields')
    c.regions.extend([(SCENE,0x500),(PROFILE,0x400),(c.addr[SIDE_ARRAY],120),(c.addr[SCENE_PTR],4),
                      (c.addr[SECONDARY_PTR],4),(SECONDARY+0x197b8,4),(EXTRA,0x300),(TEMPLATE,20*WIDTH)])
    c.n=load('plan')['procedures'][hex(a)]['length']if c.mode=='R'else c.img.procs[c.addr[a]][0][1]
    p=c.addr[a];c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
    def visit(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if k in ROOTS:c.sequence.append((hex(k),cx))
        elif k==SIGNAL:c.sequence.append(('signal',*struct.unpack('<2I',c.read(sp+4,8))))
        elif k==HIDE:c.hides.append(cx)
        elif k==CREATE:
            out,source,script,point,angle,layer,opts,direct=struct.unpack('<8I',c.read(sp+4,32))
            if point:check(STACK-65536<=point<=STACK-12,'not a local coordinate')
            pos=struct.unpack('<3I',c.read(point,12)) if point else None
            c.sequence.append(('create',cx,script,pos,angle,layer,opts,direct))
    for t in (*ROOTS,SIGNAL,HIDE,CREATE):
        p=c.addr[t];c.v.hook_add(UC_HOOK_CODE,visit,t,begin=p,end=p)
def fixture(seed,j,a):
    state,gl,kw,ret,info=seed_state(seed,j,CREATE)
    r=keyed(seed,hex(a)+'/life/'+str(j));q=list(state);ob=bytearray(q[0]);table=bytearray(q[1]);bank=bytearray(q[3])
    ob.extend(bytes(mark(CAPACITY)-len(ob)));ob[0x714:0x754]=bytes(64)
    side=j%2;present=(j//2)%4!=0 or a in (LIFE,SHOW,EVENT)
    row=ROW+0x6c*side;slot=PROFILE_STRIDE*side
    life=bytearray(r.randbytes(0x400));scene=bytearray(r.randbytes(0x500));sides=bytearray(r.randbytes(120))
    def choice(values):return r.choice(values)
    limits=(-2147483648,-1024,-2,-1,0,1,2,3,5,6,7,8,9,10,11,45,2147483647)
    for k in range(2):
        put(scene,ROW+0x6c*k+0x64,k);put(scene,ROW+0x6c*k+0x68,SIDE_ARRAY+k*60)
        put(sides,k*60+0x2c,PROFILE+k*PROFILE_STRIDE)
        ptr0=CONTROL+k*40 if (j//3+k)%4 else 0
        put(sides,k*60+0x1c,ptr0);put(life,CONTROL-PROFILE+k*40+24,choice((0,1,1,2)))
        for off in (0x54,0x58,0x68,0x6c,0x74,0xbc):put(life,k*PROFILE_STRIDE+off,choice(limits))
        put(life,k*PROFILE_STRIDE+0xc0,k)
    if j%7==1:put(life,slot+0x54,1)
    if j%11==2:put(life,slot+0x68,7)
    file=get(bank);alternate=(file+1)%32
    source=ORIGINALS-ORIGIN+info['chosen']*WIDTH
    template=bytearray(20*WIDTH)
    put(bank,0x210,TEMPLATE);put(bank,0x20c,20)
    nested=j%3!=0
    for script in (2,3,4,18):
        base=script*WIDTH;template[base:base+WIDTH]=bank[source:source+WIDTH]
        put(template,base+0x1c,file if script==18 else alternate);put(template,base+0x20,file if script==18 else alternate)
        put(template,base+0x28,script);put(template,base+0x2c,0)
        struct.pack_into('<h',template,base+0x45c,script)
        put(template,base+0x4bc,0);template[base+0x4b5]=1
        tape=Script()
        if script in (2,3)and nested:tape.emit(500,0,0,4)
        tape.emit(2,1);code=tape.finish();addr=CODE+script*0x40
        put(bank,SCRIPTS-ORIGIN+4*script,addr)
        bank[addr-ORIGIN:addr-ORIGIN+len(code)]=code
    alt=bytearray(bank[:0x300]);put(alt,0,alternate);put(table,20+alternate*4,EXTRA)
    put(scene,0x41c,ORIGIN)
    ob[mark(0):mark(24)]=bytes(24*STEP)
    for i in range(24):
        k=mark(i);token=0x650000+i;put(ob,k+0x4d8,token);put(ob,k+0x4dc,i);ob[k+0x644]=1
        put(ob,k+0x648,i);put(ob,k+0x53c,ptr(i));put(ob,k+0x1c,file);put(ob,k+0x20,file)
        put(ob,k+0x28,18);put(ob,k+0x2c,-1 if j%5==0 else 0);ob[k+0x4b4]=1
        if i<23:
            token=choice((token,token,token,0,0x660000+i))
            put(scene,row+4*i,token)
    if j%3==1:
        put(ob,mark(0)+0x540,ptr(23)+0x52c)
        struct.pack_into('<4I',ob,mark(23)+0x52c,ptr(23),0,ptr(0)+0x53c,0)
    put(scene,row+0x44,(0,0x650011,0,0x660011)[(j//2)%4])
    for i in range(24,CAPACITY):
        off=mark(i);put(ob,off+0x648,i);ob[off+0x644]=0
        struct.pack_into('<4I',ob,off+0x634,ptr(i),ptr(i+1)+0x634 if i+1<CAPACITY else 0,ptr(i-1)+0x634 if i>24 else FREES,FREES)
    put(table,4,ptr(24)+0x634);put(table,16,ptr(CAPACITY-1)+0x634)
    q[0],q[1],q[3],q[6]=bytes(ob),bytes(table),bytes(bank),word(fbits(1.))
    q.extend([bytes(scene),bytes(life),bytes(sides),word(SCENE if present else 0),word(SECONDARY),word(EXTRA),bytes(alt),bytes(template)])
    args=(choice(limits),)if a in (SET,LOSS)else()
    params=dict(addr=a,ecx=SCENE+row if a in (EVENT,LIFE,SHOW)else PROFILE+slot,args=args,clobber=j,limit=1800000)
    return tuple(q),gl,params,dict(side=side,row=row,slot=slot,present=present,nested=nested)
def expected(case):
    state,gl,args,info=case;row=info['row'];slot=info['slot'];side=info['side'];a=args['addr']
    scene=bytearray(state[9]);life=bytearray(state[10]);sequence=[];stats=Counter()
    def read(off):return signed(get(life,slot+off))
    def change(off,v):put(life,slot+off,v)
    def clamp(off,hi,low=0):
        v=max(low,min(read(off),hi));change(off,v);return v
    def signal(i,code):
        sequence.append(('signal',get(scene,row+4*i),code));stats['signal_'+str(code)]+=1
    def lives():
        sequence.append((hex(LIFE),SCENE+row))
        current=clamp(0x54,7,-1);limit=clamp(0x58,7)
        for i in range(current):signal(i,2)
        for i in range(max(current,0),limit):signal(i,3)
        if current==1:signal(0,7)
    def events():
        sequence.append((hex(EVENT),SCENE+row))
        current=clamp(0x68,10);pending=clamp(0x6c,10)
        for i in range(current):signal(7+i,20);signal(7+i,2)
        if get(state[11],60*side+0x1c)and get(life,CONTROL-PROFILE+40*side+24)==1 and current<7:
            stats['control']+=1;signal(7+current,7);current+=1
        if pending>0 and current<7:
            stats['pending']+=1;signal(7+current,2);signal(7+current,17+pending);current+=1
        for i in range(current,7):signal(7+i,3)
    serial=get(state[2]);free=24;hidden=[]
    def allocate():
        nonlocal serial,free
        serial=((serial+1)&65535)or 1
        free+=1
    if a not in (LIFE,EVENT):sequence.append((hex(a),args['ecx']))
    if a==LIFE:lives()
    if a==EVENT:events()
    if a==SHOW:
        for i in range(clamp(0x58,7)):signal(i,4)
        for i in range(7):signal(7+i,4)
        if not get(scene,row+0x44):
            stats['new_markers']+=1
            for k in (2,3):
                sequence.append(('create',EXTRA,k,None,0,MASK,0,0))
                used=free;hidden.append(used)
                if info['nested']:allocate()
                allocate()
                put(scene,row+0x44+(k-2)*4,serial<<16|used)
        else:stats['existing_markers']+=1
        lives();events()
        n=clamp(0xbc,9);stats['stock_'+str(n)]+=1
        for i in range(n):
            x=1248-32*i if side else 32+32*i
            sequence.append(('create',ORIGIN,18,(fbits(x),fbits(16.),0),0,MASK,0,0))
            allocate();put(scene,row+0x38+4*i,serial<<16|(free-1))
        put(scene,row+0x50,0)
    if a==LOSS:
        cap=clamp(0x58,7);count=read(0x54)
        if count>=cap:change(0x5c,0)
        count=signed(count-1)
        if count>cap:count=cap;change(0x5c,0)
        change(0x54,count)
        if info['present']:lives()
    if a in (SET,DEC):
        v=args['args'][0]if a==SET else signed(read(0x68)-1)
        change(0x68,min(max(v,0),clamp(0x74,7)))
        if info['present']:events()
    stats['left'if not side else'right']+=1;stats['scene'if info['present']else'no_scene']+=1
    return bytes(scene),bytes(life),tuple(sequence),serial,free,hidden,stats
def translate(buf,physical,logical):
    d=bytearray(buf)
    for k in range(2):
        where=ROW+0x6c*k+0x68
        check(get(d,where)==physical+k*60,'owner pointer mismatch')
        put(d,where,logical+k*60)
    return bytes(d)
def run(c,case):
    q,gl,params,info=case
    prep=list(q);prep[9]=translate(q[9],SIDE_ARRAY,c.addr[SIDE_ARRAY])
    start_frame(c,tuple(prep),gl);c.sequence=[];c.hides=[]
    x,events,value=perform(c,params,1 if params['addr']==LOSS else None)
    output=list(x);output[9]=translate(x[9],c.addr[SIDE_ARRAY],SIDE_ARRAY)
    cleaned=tuple((e[0],e[1],e[2],'local'if e[3]else None,*e[4:])if e[0]=='create' else e for e in events)
    return (tuple(output),cleaned,value),tuple(c.sequence),tuple(c.hides)
def validate(case,value,wanted):
    (after,events,ret),trace,hides=value
    scene,life,seq,serial,free,hidden,stats=wanted
    before,gl,params,info=case
    check(after[9]==scene and after[10]==life and trace==seq,'model drift '+str((params,mismatch(scene,after[9]),mismatch(life,after[10]),seq[:8],trace[:8])))
    check(get(after[2])==serial and get(after[1],4)==ptr(free)+0x634,'pool generation or free link')
    check(after[11:15]==before[11:15]and after[16]==before[16],'bank, sides or template changed')
    check(ret==(1 if params['addr']==LOSS else None),'result')
    check(get(after[3],0x238)==(get(before[3],0x238)+free-24-len(hidden)*(1+int(info['nested'])))&MASK,'main bank')
    check(get(after[15],0x238)==(get(before[15],0x238)+len(hidden)*(1+int(info['nested'])))&MASK,'secondary bank')
    for k in hidden:
        p=mark(k)
        check(not after[0][p+0x4b5]and not after[0][p+0x4cd]and after[0][p+0x614:p+0x620]==struct.pack('<3f',476. if info['side']else 164.,16.,0.),'marker position or visibility')
        if info['nested']:check(not after[0][mark(k+1)+0x4b5],'child left visible')
    check(hides==tuple(ptr(k+1)for k in hidden if info['nested']),'hide callback sequence')
def digest(value):
    return trace_hash(value[0])+repr(value[1:]).encode()
def direct(seed,n):
    total=0;obs={};differences={}
    for a in ROOTS:
        plan,cpu=start();h=hex(a);stats=Counter();bad=0;dig={m:hashlib.sha256()for m in cpu}
        for c in cpu.values():prepare(c,a)
        for j in range(n):
            case=fixture(seed,j,a);want=expected(case)
            for m,c in cpu.items():
                try:v=run(c,case)
                except Exception as exc:raise ValueError((h,m,j,str(exc),c.sequence[-4:],c.callsites[-5:]))from exc
                if m=='R':
                    validate(case,v,want);ref=v;stats.update(want[-1]);stats['hidden_children']+=len(v[2])
                    stats['advances']+=sum(e[0]=='run'for e in v[0][1])
                if v!=ref:
                    bad+=1;d=differences.setdefault(h,{}).setdefault(m,dict(n=0,case=j,first=reason(ref[0],v[0]),expected=ref[1][:6],actual=v[1][:6]));d['n']+=1
                dig[m].update(digest(v))
        total+=bad;blocks={m:c.seen(a,c.n)for m,c in cpu.items()};hashes={m:z.hexdigest()for m,z in dig.items()}
        external=dict(cpu['R'].os)
        declarations=list(plan['procedures'][h]['details'].get('models',[]))
        if a==SHOW:
            declarations.append('OS thread and lock')
        check(not external or declarations,'unexpected external service')
        obs[h]=dict(cases=n,observed_os=external,failures=bad,blocks=blocks,paths=stats,same_observed_blocks=blocks['A']==blocks['B']==blocks['R'],hashes=hashes,expected=hashes['R'],models=declarations)
    return dict(summary=dict(roots=len(ROOTS),cases=n*len(ROOTS),invocations=3*n*len(ROOTS),failures=total),differences=differences,observations=obs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
