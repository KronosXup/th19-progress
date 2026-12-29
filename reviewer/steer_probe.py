"""Cross-check the three x86 callers against a truth table and the measured internal ABI.
Check memory guards and read all arguments at the real entry to the common method."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ROOTS=(0x4f8c50,0x4f8d10,0x4f8ea0)
CALLEE=0x4f8dd0
BASE=DATA+0x300
NAV=0x70
TARGET=0x190
ENEMY=0x300
FLAGS=ENEMY+0x63a0
NAV_THIS=BASE+NAV-0x36ee88
SIZE=ENEMY+0x68e4+0x40
def f(n):return single(fbits(n))
def bind(c):
    c.trace=[];c.stray=[]
    def watch(v,p,n,ctx):
        sp=v.reg_read(SP)
        c.trace.append((v.reg_read(CX),get(c.read(sp+4,4)),v.reg_read(X0+2)&MASK,v.reg_read(X0+3)&MASK,get(c.read(sp+8,4))))
    def stores(v,t,p,n,value,ctx):
        if STACK-65536<=p and p+n<=STACK:return
        if n==4 and p-BASE-NAV in [0x1c,0x20,0x2c,0x30,0x34]:return
        c.stray.append((hex(p),n))
    p=c.addr[CALLEE]
    c.v.hook_add(UC_HOOK_CODE,watch,begin=p,end=p);c.v.hook_add(UC_HOOK_MEM_WRITE,stores)
def sample(r,a,j,src):
    d=bytearray(src);stats=Counter()
    flags=(r.getrandbits(32)&~0x780000)|(((j//19)%8)<<20)|(((j//11)%2)<<19)
    x=f(r.choice([0.,-12.5,50.,r.randrange(-1000,1000)]))
    y=f(r.choice([0.,128.,127.99999,128.00002,r.uniform(-120,540)]))
    put(d,NAV,fbits(x));put(d,NAV+4,fbits(y))
    initial=[0,1,2,3,4,5,6,7,8,9,0xffffffff][(j//5)%11]
    put(d,NAV+0x2c,initial);put(d,NAV+0x20,r.choice([0,MASK,MASK-1,r.getrandbits(32)]))
    put(d,FLAGS,flags);put(d,TARGET+0x34,BASE+ENEMY)
    direct=a==CALLEE
    valid=bool(flags&0x700000)and not flags&0x80000
    if direct:
        tol=f(r.choice([0.,.125,8.,12.,r.uniform(1.,80.)]))
        hi=f(r.choice([0.,40.,256.,r.uniform(32,410)]))
        lo=f(r.choice([0.,16.,80.,160.,r.uniform(-90,260)]))
        if lo>hi:stats['overlap_high_first']+=1
    else:
        if valid:stats['focused']+=1
        if flags&0x80000 and flags&0x700000:stats['veto']+=1
        if y==128.:stats['height_equal']+=1
        tol,hi,lo=(12.,256.,160.)
        if valid and y>128:
            tol,hi,lo=(8.,256.,80.)if a==ROOTS[0]else (12.,40.,16.);stats['adjusted']+=1
    dx=(0.,-64.,64.,-tol,tol,-tol-.125,tol+.125,tol-.125,-tol+.125,63.875,64.125,-63.875,-64.125,r.uniform(-180,180))[j%14]
    dy=(0.,lo,hi,lo-.125,lo+.125,hi-.125,hi+.125,r.uniform(-30,300))[(j//14)%8]
    px=f(x+dx);py=f(y-dy)
    put(d,TARGET,fbits(px));put(d,TARGET+4,fbits(py))
    expected=bytearray(d);args=(BASE+TARGET,);fp=(r.getrandbits(32),r.getrandbits(32),fbits(tol),fbits(hi))
    if direct:args+=(fbits(lo),)
    else:
        if f(px-64)<x<f(px+64):put(expected,NAV+0x30,1);stats['near']+=1
        if x in (f(px-64),f(px+64)):stats['outer_equal']+=1
        if valid:
            put(expected,NAV+0x34,1);put(expected,NAV+0x20,get(d,NAV+0x20)+1);put(expected,NAV+0x1c,20)
            if get(d,NAV+0x20)==MASK:stats['wrap']+=1
        fp=fp[:2]+(r.getrandbits(32),r.getrandbits(32))
    dxcode=4 if x<f(px-tol)else 3 if x>f(px+tol)else initial
    dycode=1 if y>f(py+hi)else 2 if y<f(py+lo)else 0
    if x in (f(px-tol),f(px+tol)):stats['x_equal']+=1
    if y in (f(py+lo),f(py+hi)):stats['y_equal']+=1
    result=({3:5,4:6}.get(dxcode,1)if dycode==1 else {3:7,4:8}.get(dxcode,2)if dycode==2 else dxcode)
    stats['heading_'+str(result)]+=1
    put(expected,NAV+0x2c,result)
    return bytes(d),bytes(expected),dict(ecx=NAV_THIS,edx=r.getrandbits(32),args=args,fp=fp),[(NAV_THIS,BASE+TARGET,fbits(tol),fbits(hi),fbits(lo))],stats
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():bind(c)
    for a in (*ROOTS,CALLEE):
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE)
        scores={m:hashlib.sha256() for m in cpus};want=hashlib.sha256()
        failures=0;paths=Counter()
        for j in range(n):
            d,expected,params,trace,stats=sample(r,a,j,src);paths.update(stats)
            value=expected+word(0)+repr(trace).encode();want.update(value)
            for m,c in cpus.items():
                c.write(BASE,d);c.trace.clear();v=c.call(a,**params,clobber=j)
                after=c.read(BASE,SIZE);raw=after+word(v)+repr(c.trace).encode();scores[m].update(raw)
                if raw!=value or c.stray:
                    errors.setdefault(h,{}).setdefault(m,dict(index=j,first_byte=mismatch(expected,after),returns=v,flags=hex(get(d,FLAGS)),
                        expected=trace,observed=c.trace.copy(),outside=c.stray[:3]))
                    failures+=1;c.stray.clear()
        marks={}
        for m,c in cpus.items():
            def length(t):return plan['procedures'][hex(t)]['length'] if m=='R' else c.img.procs[c.addr[t]][0][1]
            marks[m]=c.seen(a,length(a),[]if a==CALLEE else[(CALLEE,length(CALLEE))])
        required=['x_equal','y_equal']+(['veto','adjusted','height_equal','wrap','near','outer_equal']if a!=CALLEE else['overlap_high_first'])
        if n>=1024:check(all(paths[k]for k in required+['heading_'+str(i)for i in range(1,9)]),'missing equality or direction')
        obs[h]=dict(cases=n,failures=failures,paths=paths,models=[],expected=want.hexdigest(),hashes={m:q.hexdigest()for m,q in scores.items()},
            blocks=marks,same_observed_blocks=marks['R']==marks['A']==marks['B'])
    return dict(observations=obs,differences=errors,summary=dict(cases=len(obs)*n,roots=len(obs),invocations=sum(c.calls for c in cpus.values()),
        failures=sum(i['failures']for i in obs.values()),inner_calls=3*n))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
