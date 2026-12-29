"""Connect creation, activation, time progression, both sprite writes and retirement.
Correction begins before activation. Failed-control trials omit the generation or an active
random stream. No animation return values are passed from the observer to any processor."""
import sys
sys.path[:0]=['/judge','/libpy']
from bloom_probe import *
import bloom_probe as primary
MEMORY=0x62ad48
NEW=0x4633bd
RETURN=0x417090
CLEAR=0x416fc0
GEN_SLOT=2
R4_SLOT=5
OWNER=9
OPS=side_ops.PAIRS
def link(c,plan):
    primary.initialize(c,plan);v=c.v
    c.storage=c.addr[MEMORY]
    c.mutex[c.storage]=2
    side_ops.write_pages(c,c.storage,48)
    c.heap=None if c.mode=='R'else c.img.symbols['_factory_heap']
    if c.heap:side_ops.write_pages(c,c.heap,16)
    def allocation(vm,p,n,_):
        sp=vm.reg_read(SP)
        check(get(c.read(sp+4,4))==0xa0 and c.read(c.storage+40,8)==word(41)+word(1),'unowned allocation')
        c.callsites.append(('heap',0xa0))
        if c.mode=='R':
            address=get(c.read(sp,4));check(c.img.code(address),'bad heap return')
            vm.reg_write(AX,CLOCK_OWNER);vm.reg_write(SP,sp+4);vm.reg_write(IP,address)
    q=c.addr[NEW];v.hook_add(UC_HOOK_CODE,allocation,begin=q,end=q)
def create(c,a,case,j):
    data,glob,info,actors,positions,template,strength,side,choice=case
    rows=place(c,a,case)
    f,t,k=next(q for q in OPS if q[1]==ROOTS[a][-1]);buf=bytearray(data[OWNER])
    buf[16:-16]=bytes([j%251+1])*0xa0
    c.write(BASE,buf);c.v.mem_write(c.storage,LOCK_INIT)
    saved=c.regions.copy();c.regions.append((c.storage,48))
    if c.heap:
        c.v.mem_write(c.heap,word(CLOCK_OWNER)+word(160)+bytes(8));c.regions.append((c.heap,16))
    actual=c.call(f,ecx=0x67dd1254,args=(side,),pop=0,clobber=j)
    c.regions=saved
    check(actual==CLOCK_OWNER and not c.held and not c.bad and c.read(0,4)==word(MASK),'creation guard')
    check(c.callsites==[('enter',2),('heap',160),('leave',2)],'duplicate or missing allocation')
    check(c.read(c.storage,48)==LOCK_INIT,'allocator still held')
    if c.heap:check(c.read(c.heap,16)==word(CLOCK_OWNER)+word(160)*2+word(1),'guest heap state')
    expected=bytearray(buf[:16]+bytes(0xa0)+buf[-16:])
    for off,value in ((0,c.addr[k]),(4,MASK),(20,1),(0x64,side),(0x68,c.addr[SIDES]+side*60)):put(expected,off+16,value)
    check(c.read(BASE,EXTENT)==expected,'unbound constructor output')
    rows[OWNER]=c.read(BASE,EXTENT)
    check(all(rows[i]==c.read(p,n) for i,(p,n)in enumerate(c.regions)),'factory altered pool')
    c.callsites.clear()
    return rows
def snap(c):
    regs=c.regions+[(PLAYER_A+0x68c,12),(PLAYER_A+0x10000+0x68c,12),(c.addr[SIDES],120),(c.storage,48),(0,4)]
    if c.heap:regs.append((c.heap,16))
    return tuple((a,c.read(a,n))for a,n in regs)
def rewind(c,prev,skip=-1):
    for i,(p,b)in enumerate(prev):
        if i!=skip:c.v.mem_write(p,b)
    if skip<0:check(snap(c)==prev,'incomplete rewind')
    c.callsites.clear();c.draws.clear();c.bad.clear()
def mark(c,owner,table,side):
    sample=[c.read(a,n)for a,n in c.regions]
    b=sample[OWNER]
    check(get(b,16)==c.addr[table]and get(b,16+0x68)==c.addr[SIDES]+60*side,'lost ownership')
    sample[OWNER]=paint(paint(b,16,table),16+0x68,SIDES+60*side)
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'boundary at frame')
    check(all(c.read(p,48)==LOCK_INIT for p in c.mutex),'lock drift')
    return trace_hash((sample,c.callsites,owner))
def target(c,k,expected):
    p=get(c.read(CLOCK_OWNER,4))
    check(get(c.read(p+k*4,4))==c.addr[expected],'wrong live dispatch')
def run_frames(c,a,case,rows,j,inputs,prediction=False,control=False):
    data,glob,meta,actors,positions,template,strength,side,choice=case
    script,n,mode,value,t=ROOTS[a];k=side_ops.UPDATES[t]
    if prediction:
        alt=200 if strength<=100 else 0
        c.write(STAT_A+0x120*side+0x8c,word(alt))
    target(c,2,a)
    ret=c.call(a,CLOCK_OWNER,limit=300000,clobber=j)
    if not(prediction or control):
        valid(c,a,case,rows,ret)
    hs=[mark(c,ret,k,side)];draws=c.callsites.count(('next',4))
    token=get(c.read(CLOCK_OWNER+0x60,4));check((token&65535)==4 and token==get(c.read(ptr(4)+0x4d8,4)),'missing sprite')
    for u,(pos,speed)in enumerate(inputs):
        c.write(PLAYER_A+side*0x10000+0x68c,pos)
        c.v.mem_write(c.addr[SPEED],word(speed));c.callsites.clear()
        target(c,3,t);result=c.call(t,CLOCK_OWNER,clobber=j+u+1,limit=180000)
        check(result==0 and c.callsites==[('lookup',POOL,token)]*2,'missing live lookup')
        if a==0x417840:pos=paint(pos,4,0)
        elif a==0x41b920:pos=paint(pos,4,fbits(single(get(pos,4))-160.0))
        check(c.read(CLOCK_OWNER+0x18,12)==c.read(ptr(4)+0x614,12)==pos,'sprite did not follow')
        val=get(c.read(CLOCK_OWNER+0x9c,4))
        check(c.read(ptr(4)+0x54,8)==word(val)+word(val if t in (0x416e80,0x4194d0)else fbits(1)),'incorrect scaling')
        hs.append(mark(c,result,k,side))
    if len(inputs)==64:
        check(get(c.read(CLOCK_OWNER+0x94,4))==0,'incomplete curve')
        final_level=(200 if strength<=100 else 0)if prediction else min(max(strength,0),200)
        check(val==fbits(final_level*value/100),'final scale differs from clamped strength')
    target(c,6,CLEAR);c.callsites.clear()
    ret=c.call(CLEAR,CLOCK_OWNER,clobber=j)
    check(ret==0 and get(c.read(CLOCK_OWNER+0x60,4))==0 and get(c.read(ptr(4)+0x578,4))==1,'retirement failed')
    hs.append(mark(c,ret,k,side))
    target(c,0,RETURN);c.callsites.clear()
    ret=c.call(RETURN,CLOCK_OWNER,args=(0,),clobber=j)
    check(ret==CLOCK_OWNER,'wrong deactivation')
    hs.append(mark(c,ret,0x5a8b20,side))
    return b''.join(hs),draws
def run_cycle(seed,n):
    plan,cpus=start();r=keyed(seed,'activation-trajectory')
    for c in cpus.values():link(c,plan)
    seen=Counter();sums={m:hashlib.sha256()for m in cpus}
    for j in range(n):
        a=list(ROOTS)[j%5]
        case=list(supply(seed,j,a));case[-1]=0
        length=4+(j%9)
        if (j//5)%5==0:length=64
        inputs=[(struct.pack('<3f',r.uniform(-176,176),r.uniform(-20,448),r.uniform(-1,1)),fbits(1. if length==64 else r.choice([.25,.99,1.,1.25,2.])))for i in range(length)]
        seen[hex(a)]+=1;seen['logical_updates']+=length;seen['long']+=int(length==64);seen['complete_'+hex(a)]+=int(length==64)
        for m,c in cpus.items():
            try:
                rows=create(c,a,case,j);saved=snap(c)
                actual,draws=run_frames(c,a,case,rows,j,inputs);end=snap(c)
                rewind(c,saved)
                pred,_=run_frames(c,a,case,rows,j,inputs,True)
                check(pred!=actual,'wrong prediction missed')
                rewind(c,saved,GEN_SLOT)
                lost,_=run_frames(c,a,case,rows,j,inputs,control=True)
                check(lost!=actual,'missing generation undetected')
                seen['omitted_generation']+=1
                if draws:
                    rewind(c,saved,R4_SLOT)
                    no_rng,_=run_frames(c,a,case,rows,j,inputs,control=True)
                    check(no_rng!=actual,'missing RNG undetected');seen['omitted_rng4']+=1
                rewind(c,saved)
                replay,count=run_frames(c,a,case,rows,j,inputs)
                check(replay==actual and draws==count and snap(c)==end,'window did not reproduce')
                check(c.read(PATTERNS+ROOTS[a][0]*WIDTH,WIDTH)==case[5] and not c.bad,'modified template')
                seen['restored']+=1;seen['wrong_prediction']+=1
                out=actual+pred+lost+replay
                if draws:out+=no_rng
                if m=='R':baseline=out
                check(out==baseline,'timeline mismatch')
                sums[m].update(out)
            except Exception as exc:raise ValueError((m,hex(a),j,c.callsites[:9],str(exc)))from exc
    hands={m:h.hexdigest()for m,h in sums.items()}
    check(seen['restored']==seen['wrong_prediction']==seen['omitted_generation']==n*3 and seen['omitted_rng4']and all(seen[hex(a)] and seen['complete_'+hex(a)] for a in ROOTS),'incomplete controls')
    return dict(summary=dict(roots=17,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
                expected=hands['R'],hashes=hands,history=seen,differences={})
if __name__=='__main__':print(json.dumps(run_cycle(sys.argv[1],int(sys.argv[2]))))
