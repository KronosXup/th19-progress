"""Run the constructor and two live effect records together, changing rate guesses before replay.
The driver orders explicit operations. It does not replace all projectile scheduling or claim whole-frame sync."""
import sys
sys.path[:0]=['/judge','/libpy']
from acceleration_probe import *
CTOR=0x40d5a0
BEGIN=0x40e260
P=DATA+0x3400
RATE=(1.,.5,1.,1.5,1.,1.,2.,1.)
PREDICT=(2.,2.,2.,2.,2.)
PAIRS=((0x525900,0x52e540),(0x52e6c0,0x52e540),(0x4f0eb0,0x4f0c80))
def direct_selector(c,raw,j):
    p=DATA+0x7800+(j%16)*4
    c.write(p-16,raw);c.base=p;c.size=0;c.bad.clear();c.writes.clear();c.events.clear()
    values=[]
    for k in range(14):
        q=c.call(AT,p,args=(k,),clobber=j+k)
        check(q==p+80*k and not c.bad and not c.writes,'wrong live slot')
        values.append(q-p)
    check(c.events==[(AT,0,t)for t in range(14)]and c.read(p-16,len(raw))==raw,'selector mutated array')
    return bytes(raw)+repr(values).encode()
def discrepancy(c,ref):
    p=c.addr[AT];width=32
    if c.mode=='R':
        check(c.read(p,32)==ref and c.read(p+20,12)==bytes([204])*12,'incorrect original interval')
        return dict(length=20,span=32,sha256=sha(ref),credited=False)
    sym='?select@Effects@@QAEPAUMovementAction@@H@Z'
    n=c.img.procs[p][0][1];span=min(q-p for q in c.img.starts if q>p)
    value=c.read(p,span)
    check(c.img.symbols[sym]==p and c.img.units[sym]=='services.obj','different translation unit')
    check((n,span,mismatch(ref,value))==(18,width,3),'unreviewed access variant')
    return dict(length=n,span=span,first=3,sha256=sha(value),credited=False)
def initialize(c,p,pair,b,j):
    size,origin,flags,vec,scalar,angle=record(pair[0])
    c.write(p-16,b);c.base=p;c.size=size;c.bad.clear();c.events.clear();c.writes.clear()
    if pair[0] in LONG:
        value=c.call(CTOR,p,clobber=j,limit=90000)
        check(c.read(0,4)==word(MASK)and value==p and c.bad==[('0x0',4)]*6,'projectile setup '+str((value,p,c.read(0,4),c.bad[:8])))
        c.seh[len(c.bad)]+=1
        expected_blank=bytearray(b);expected_blank[16:-16]=bytes(size)
        for off,m in ((0x18+0x45e,2),(0x18+0x582,2),(0x6a4,4),(0xae4,4),(0xf49,3)):
            expected_blank[16+off:16+off+m]=b[16+off:16+off+m]
        check(c.read(p-16,size+32)==expected_blank,'new slot or retained bytes differ')
    c.write(p+flags,word(4|(1<<21)|0x1000)+word(0xaabbccdd))
    for off,x in ((vec,1.25),(vec+4,-.5),(vec+8,.125),(scalar,-.75),(angle,-1.)):
        c.write(p+off,word(fbits(x)))
    for i,a in enumerate(pair):
        base=p+origin+80*INDEX[a]
        c.write(base,bytes(80))
        c.base=base;c.size=20;c.bad.clear();c.events.clear();c.writes.clear()
        c.call(BEGIN,base,fp=(0x1034,fbits(0.)),clobber=j)
        check(c.read(base,20)==word(-1)+bytes(12)+word(1)and not c.bad,'record timer initialization')
        for off,x in ((20,.125*(i+1)),(40,.25+.125*i),(44,-.75+.25*i),(48,-.5+i)):c.write(base+off,word(fbits(x)))
        c.write(base+52,word(2+i+(j%2)))
    c.v.mem_write(c.addr[SPEED],word(fbits(1.)))
def state(c,p,n):return c.read(p-16,n+32),c.read(c.addr[SPEED],4)
def restore(c,p,saved):
    c.write(p-16,saved[0]);c.v.mem_write(c.addr[SPEED],saved[1])
    check(state(c,p,len(saved[0])-32)==saved,'incomplete snapshot restoration')
def tick(c,p,pair,rate,j):
    n,q,flags,vec,scalar,angle=record(pair[0]);seq=[]
    for a in pair:
        if not get(c.read(p+flags,4))&(4 if INDEX[a]==1 else 1<<21):continue
        before=c.read(p-16,n+32)
        out=observe(c,a,p,rate,j)
        expect=expected(a,before,rate)
        error=verify(out,expect)
        check(not error,'intermediate change '+str((hex(a),error)))
        seq.append((a,sha(enc(*out[:3])),out[3]))
    return sha(c.read(p-16,n+32)+repr(seq).encode()),len(seq)
def trial(c,p,pair,b,j,counts):
    size,origin,flags,vec,scalar,angle=record(pair[0])
    initialize(c,p,pair,b,j)
    initial=state(c,p,size)
    a=pair if j%2==0 else pair[::-1]
    def replay(speeds):
        return [tick(c,p,a,v,j)for v in speeds]
    head=replay(RATE[:2]);mid=state(c,p,size)
    tail=replay(RATE[2:]);final=state(c,p,size)
    check(head[0][1]==2 and tail[-1][1]==0 and get(c.read(p+flags,4))==0x1000,'expected both flags to clear')
    restore(c,p,initial)
    guessed=replay(PREDICT)
    check(guessed[0]!=head[0] and guessed[-1][1]==0,'wrong-rate branch inactive')
    wrong=state(c,p,size)
    for label,offset,n in (('clock',origin+80,20),('velocity',vec,12),('flags',flags,8)):
        restore(c,p,initial);c.write(p+offset,wrong[0][16+offset:16+offset+n])
        check(replay(RATE[:1])!=head[:1],'omitted '+label+' escaped')
        counts['omitted_'+label]+=1
    restore(c,p,initial)
    check(replay(RATE)==head+tail and state(c,p,size)==final,'initial replay drift')
    counts['restored']+=1
    restore(c,p,mid);guess2=replay(PREDICT[:3])
    check(guess2!=tail[:3],'midpoint prediction ineffective')
    restore(c,p,mid)
    check(replay(RATE[2:])==tail and state(c,p,size)==final,'midpoint drift')
    counts['midpoint']+=1
    counts['correct_steps']+=len(RATE)+len(tail)
    return initial[0]+mid[0]+final[0]+repr((head,tail,guessed,guess2)).encode()
def verify_history(seed,n):
    plan,cpus=start();hashes={m:hashlib.sha256()for m in cpus};counts=Counter()
    ref=cpus['R'].read(AT,32);status={}
    for m,c in cpus.items():
        status[m]=discrepancy(c,ref);prepare(c);c.seh=Counter()
        c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK));c.v.mem_write(0x24,word(41))
    for pair in PAIRS:
        r=keyed(seed,'accelerate-'+hex(pair[0]))
        for j in range(n):
            nbytes=record(pair[0])[0];p=P+16*(j%29)
            b=r.randbytes(nbytes+32);slots=r.randbytes(80*14+32)
            for m,c in cpus.items():
                try:out=direct_selector(c,slots,j)+trial(c,p,pair,b,j,counts)
                except Exception as e:raise ValueError((hex(pair[0]),m,j,str(e),c.events[:5]))from e
                if m=='R':want=out
                check(out==want,'different rollback trajectory')
                hashes[m].update(out)
            counts['projectile'if pair[0]in LONG else'path']+=1
            counts['slot_queries']+=14
    result={m:v.hexdigest()for m,v in hashes.items()}
    return dict(summary=dict(roots=len(ALL),cases=len(PAIRS)*n,windows=len(PAIRS)*n,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
      history=counts,hashes=result,expected=result['R'],selector=status,ctor_handler_writes={m:dict(c.seh)for m,c in cpus.items()},differences={})
if __name__=='__main__':print(json.dumps(verify_history(sys.argv[1],int(sys.argv[2]))))
