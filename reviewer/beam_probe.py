"""Read and write numerical descriptors, run the bounded beam command and callback paths.
Neither candidate sees the retail result. All expected state, callback order, orientation
and single-precision results are computed from the input, including any chained call."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
import math
STORE,ACTIONS,CONTACT,SHORT,LONG=0x4cd7b0,0x528f90,0x529070,0x52b490,0x52dff0
RATE,SLOTS,TICK,ADV=0x5c6418,0x596da0,0x4026c0,0x4bd660
BASE=DATA+0x4000
SIZE=0x5800
ACTOR=0x100
POINT=0x3000
BANK=0x3400
ENTRY=0x3800
SRC=0x4400
VIRTUAL=0x4800
SCRIPTS=0x5000
PROGRAM=0x5200
TABLE=BASE+0x64c0780
PORT=0x3500000
def f(z):return single(fbits(z))
def fp(data,at):return single(get(data,at))
def initial(c):
    v=c.v;v.hook_del(c.hook)
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    v.mem_map(TABLE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(c.addr[0x5d19bc],word(BASE))
    v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_protect(c.addr[RATE]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    check(get(c.read(c.addr[SLOTS],4))==c.addr[RATE],'unbound clock')
    c.trace=[];c.stray=[]
    def monitor(v,k,p,n,val,ctx):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        if p==c.addr[RATE]and n==4:c.trace.append(('speed',val&MASK));return
        if BASE<=p and p+n<=BASE+c.size:return
        c.stray.append((hex(p),n))
    def callback(v,p,n,key):
        actor=v.reg_read(CX);sp=v.reg_read(SP)
        check(actor==BASE+ACTOR,'wrong callback actor')
        if p==PORT:
            c.trace.append(('status',actor-BASE,c.reply));v.reg_write(AX,c.reply);pop=4
        elif p==PORT+16:
            arg=get(c.read(sp+4,4));check(arg==0 and c.reply==0,'wrong setup')
            c.trace.append(('configure',actor-BASE,arg));v.reg_write(AX,0xeeff3355);pop=8
        else:raise ValueError('unregistered callback')
        v.reg_write(CX,0xee00ccaa);v.reg_write(DX,0x77ee22ff)
        v.reg_write(SP,sp+pop);v.reg_write(IP,get(c.read(sp,4)))
    def at(v,p,n,name):c.trace.append((name,v.reg_read(CX)-BASE))
    v.hook_add(UC_HOOK_MEM_WRITE,monitor)
    for a in [PORT,PORT+16]:v.hook_add(UC_HOOK_CODE,callback,begin=a,end=a)
    for a,name in [(ADV,'advance'),(TICK,'tick')]:
        p=c.addr[a];v.hook_add(UC_HOOK_CODE,at,name,begin=p,end=p)
def tick(data,at,rate,connected):
    now=signed(get(data,at+4));base=fp(data,at+8)
    put(data,at,now);put(data,at+12,0)
    if connected and not f(.99)<rate<f(1.01):
        base=f(base+rate);put(data,at+4,int(base))
    else:
        base=f(base+1);put(data,at+4,now+1)
    put(data,at+8,fbits(base))
def descriptor(d,r,j,k):
    target=ENTRY+88*k;src=target if j%6==0 else SRC
    put(d,BANK+0x220,BASE+ENTRY)
    x,y=f(r.uniform(-340,340)),f(r.uniform(-100,100))
    for p,n in [(12,x),(16,y),(20,x+r.uniform(.25,512)),(24,y+r.uniform(.25,500)),(28,r.randrange(1,1536)),(32,r.randrange(1,2048)),(80,r.uniform(.05,8)),(84,r.uniform(.25,9))]:put(d,src+p,fbits(n))
    return dict(ecx=BASE+BANK,args=(k,BASE+src))
def normalize(d,k,args):
    idx=ENTRY+k*88;src=args['args'][1]-BASE
    d[idx:idx+88]=d[src:src+88]
    for out,v,base in [(56,12,32),(60,16,28),(64,20,32),(68,24,28)]:
        put(d,idx+out,fbits(fp(d,src+v)/fp(d,src+base)))
    for out,l,u,s in [(76,12,20,80),(72,16,24,84)]:
        put(d,idx+out,fbits(f(fp(d,src+u)-fp(d,src+l))/fp(d,src+s)))
def commands(d,j,r):
    n=j%25
    put(d,ACTOR+0x818,n)
    state=[0,0,1,1<<39,r.getrandbits(64)][(j//7)%5]
    put(d,ACTOR+0x820,state);put(d,ACTOR+0x824,state>>32)
    for z in range(24):
        p=ACTOR+0x8f0+44*z
        tag=r.choice([0,0x40000000,0x80,0x80,0x400,0x100000,0x100000,0x40000400,0x40000080,0x80000000,r.getrandbits(32)])
        if j%17==0:tag=[0x80,0x400,0x100000][z%3]
        put(d,p+24,tag);put(d,p+28,int(j%17==0 or r.randrange(3)!=0));put(d,p+8,r.choice([0,1,-1,r.getrandbits(32)]))
    out=d.copy();types=Counter()
    while n<24:
        at=ACTOR+0x8f0+n*44;tag=get(d,at+24);arg=get(d,at+8)
        key=(tag^0x40000000)<<32 if tag&0x40000000 else tag
        if not key:types['zero']+=1;break
        if state and not get(d,at+28):types['busy']+=1;break
        if key==0x80:put(out,ACTOR+0x85c,arg);types['inhibit']+=1
        elif key==0x400:put(out,ACTOR+28,3);types['transition']+=1
        elif key==0x100000:out[ACTOR+0x11cb]=int(arg!=0);types['mode']+=1
        elif key>=1<<32:types['upper']+=1
        else:types['other']+=1
        n+=1;put(out,ACTOR+0x818,n)
    if n==24:types['end']+=1
    return out,types
def contact(d,j,r):
    phi=r.choice([0.,f(1.57079632679),f(-3.14159265359),f(r.uniform(-6.3,6.3))])
    x,y=f(r.uniform(-80,80)),f(r.uniform(-80,80))
    w,length,rad=f(r.uniform(0,45)),f(r.uniform(0,450)),f(r.uniform(0,14))
    mode=j%16
    if mode<8:
        w,length,rad,phi,x,y=10.,64.,2.,0.,0.,0.
        u,v=[(66,0),(-2,0),(34,7),(34,-7),(66.00001,0),(-2.00001,0),(34,7.00001),(34,-7.00001)][mode]
    else:
        u,v=0.,0.
        if mode!=8:
            ox=r.uniform(-rad*2,length*1.1);oy=r.uniform(-w*1.2,w*1.2)
            u=math.cos(phi)*ox-math.sin(phi)*oy;v=math.sin(phi)*ox+math.cos(phi)*oy
    u,v=f(x+u),f(y+v)
    for p,n in [(ACTOR+0x60,x),(ACTOR+0x64,y),(ACTOR+0x78,phi),(ACTOR+0x7c,length),(ACTOR+0x80,w),(POINT,u),(POINT+4,v)]:put(d,p,fbits(n))
    a,b=f(u-x),f(v-y);sn,cs=f(math.sin(-phi)),f(math.cos(-phi))
    along=f(f(a*cs)-f(b*sn));side=f(f(b*cs)+f(a*sn))
    hit=f(along-rad)<=length and f(side-rad)<=f(w/2)and f(along+rad)>=0 and f(side+rad)>=f(-w/2)
    return (BASE+POINT,fbits(rad)),2*int(hit),('edge_'if mode<8 else'turn_')+('hit'if hit else'miss')
def data(r,j,src,a,chain=False):
    d=bytearray(src);timing=f([0.,.5,.99,.995,1.,1.001,1.01,1.5,3.][j%9]);wired=bool((j//3)%3)
    idx=j%29;bank=r.randrange(256);reply=0;params=dict(ecx=BASE+ACTOR);result=None
    trace=[];stats=Counter();first=None;saved=None
    if a==ACTIONS:
        d=d[:0x2000];out,stats=commands(d,j,r)
    elif a==CONTACT:
        d=d[:POINT+16];params['args'],result,path=contact(d,j,r);out=d.copy();stats[path]+=1
    elif a==STORE:
        params=descriptor(d,r,j,idx);out=d.copy();normalize(out,idx,params)
        stats['identical'if params['args'][1]!=BASE+SRC else'distinct']+=1
    else:
        check(a in (SHORT,LONG),'undeclared caller')
        if chain:first=descriptor(d,r,j,idx)
        else:
            put(d,BANK+0x220,BASE+ENTRY)
            for off in (72,76):put(d,ENTRY+idx*88+off,fbits(r.uniform(.25,60)))
        put(d,ACTOR,BASE+VIRTUAL);put(d,VIRTUAL+0x18,PORT);put(d,VIRTUAL+0x50,PORT+16)
        put(d,BANK+0x224,BASE+SCRIPTS);put(d,SCRIPTS,BASE+PROGRAM)
        reply=r.choice([MASK,1,0x80000000]) if (j//5)%6==1 else 0
        offset=r.choice([0.,-0.,.25,-.03125])
        for p,q in [(0x7c,r.uniform(0,1024)),(0x80,r.uniform(.125,40)),(0x88,offset)]:put(d,ACTOR+p,fbits(q))
        root=ACTOR+(0xd10 if a==SHORT else 0xcec)
        objects=[root+0x634*t for t in range(2+(a==LONG))]
        op=[None,-1,1,2,2][j%5];put(d,PROGRAM,(8<<16)|((op or -1)&65535));put(d,PROGRAM+4,0)
        put(d,PROGRAM+8,(8<<16)|65535);put(d,PROGRAM+12,0)
        for obj in objects:
            d[obj:obj+0x634]=bytes(0x634)
            put(d,obj+0x1c,bank);put(d,obj+0x20,bank);put(d,obj+0x24,idx)
            put(d,obj+0x2c,0 if op is not None else -1);d[obj+0x4b4]=1
            put(d,obj+0x4bc,r.choice([0,0,16,0]));put(d,obj+0x56c,fbits(r.choice([0,.25,1.25])))
        for off in [ACTOR+0x4c,*[obj+0x4f4 for obj in objects]]:
            t=r.randrange(-80,140);put(d,off+4,t);put(d,off+8,fbits(t+r.choice([0,.5,.75])));put(d,off+12,r.choice([0,1,7,MASK]))
        out=d.copy()
        if first:normalize(out,idx,first);saved=bytes(out)
        trace.append(('status',ACTOR,reply));result=int(bool(reply))
        if not reply:
            stats['configure']+=1;trace.append(('configure',ACTOR,0))
            out[root+0x4b9]=1
            for at,start,entry in [(0x54,0x80,76),(0x58,0x7c,72)]:
                put(out,root+at,fbits(fp(d,ACTOR+start)/fp(out,ENTRY+idx*88+entry)))
            for n,obj in enumerate(objects):
                if n==1 and offset:stats['skip_secondary']+=1;continue
                trace.append(('advance',obj));stats['advance']+=1
                current=timing
                if get(d,obj+0x4bc)&16:current=1.;trace.append(('speed',fbits(current)))
                lag=fp(d,obj+0x56c)
                if lag>0:
                    current=f(timing-f(lag*timing));trace.append(('speed',fbits(current)))
                    if current<0:current=0.;trace.append(('speed',fbits(current)));stats['clamp']+=1
                if op is not None:
                    tick(out,obj+0x4f4,current,wired);put(out,obj+0x2c,-1);stats['op_'+str(op)]+=1
                    if op!=2:out[obj+0x4b4]=0
                trace.append(('speed',fbits(timing)))
            if a==LONG:
                trace.append(('tick',ACTOR+0x4c));tick(out,ACTOR+0x4c,timing,wired);stats['clock']+=1
            put(out,ACTOR+0x18,get(d,ACTOR+0x18)&~32)
        else:stats['early']+=1
    return bytes(d),bytes(out),params,result,trace,stats,bank,fbits(timing),wired,reply,first,saved
def test(seed,n,chain=False):
    plan,cpus=start()
    for c in cpus.values():initial(c)
    report={};errors={}
    for a in ((SHORT,LONG)if chain else(STORE,ACTIONS,CONTACT,SHORT,LONG)):
        h=hex(a);r=keyed(seed,h+('/chained'if chain else''));src=r.randbytes(SIZE);row=plan['procedures'][h]
        lens={};hooks={};digest=hashlib.sha256();scores={m:hashlib.sha256()for m in cpus};paths=Counter();bad=0
        for m,c in cpus.items():
            p=c.addr[a];lens[m]=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+lens[m]-1)
        for j in range(n):
            before,out,params,ret,events,stats,bank,rate,wired,reply,first,saved=data(r,j,src,a,chain)
            paths.update(stats);expected=(saved or b'')+out+repr((ret,events,rate)).encode();digest.update(expected)
            table=bytearray(1024);put(table,bank*4,BASE+BANK)
            for m,c in cpus.items():
                c.v.mem_write(TABLE,bytes(table));c.v.mem_write(c.addr[RATE],word(rate));c.v.mem_write(c.addr[SLOTS],word(c.addr[RATE]if wired else 0))
                c.size=len(before);c.write(BASE,before);c.trace.clear();c.reply=reply
                mid=b''
                try:
                    if first:
                        c.call(STORE,**first,clobber=j);mid=c.read(BASE,c.size)
                        check(not c.trace,'unexpected descriptor callback')
                    value=c.call(a,**params,clobber=j,limit=150000)
                except Exception as exc:raise ValueError(str((h,j,m,str(exc),c.trace[:15])))from exc
                after=c.read(BASE,c.size);seen=get(c.read(c.addr[RATE],4))
                check(c.read(TABLE,1024)==table and c.read(0,4)==word(MASK) and not c.stray,'stray write or bad restore '+str(c.stray[:4]))
                raw=mid+after+repr((value if ret is not None else None,c.trace,seen)).encode();scores[m].update(raw)
                if expected!=raw:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,first_byte=mismatch(out,after),intermediate=mismatch(saved or b'',mid),
                      expected=events[:18],actual=c.trace[:18],rates=[rate,seen],returns=[ret,value]))
        seen={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);seen[m]=c.seen(a,lens[m])
        report[h]=dict(cases=n,paths=paths,failures=bad,expected=digest.hexdigest(),hashes={m:s.hexdigest()for m,s in scores.items()},
            models=row['details'].get('models',[]),blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(cases=len(report)*n,invocations=sum(c.calls for c in cpus.values()),roots=len(report),chained=chain,
        failures=sum(q['failures']for q in report.values())),observations=report,differences=errors)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]),len(sys.argv)>3)))
