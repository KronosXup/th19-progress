"""Check actual binary32 results and promoted stack arguments, including the sign bit of zero."""
import sys,math
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
ATAN,ACOS,TAN,MOD=0x404390,0x4043c0,0x4043f0,0x404480
NUMERIC={ATAN:(0x47a1b0,math.atan),ACOS:(0x47a160,math.acos),TAN:(0x47a110,math.tan),MOD:(0x47a060,math.fmod)}
CLIENT=DATA+64
def flag(c,b):
    if c.mode=='R':
        check(c.img.code_end<0x639000,'startup variable')
        c.v.mem_protect(0x639000,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.v.mem_write(0x639150,word(b));c.v.mem_protect(0x639000,4096,UC_PROT_READ)
def monitor(c,a):
    c.trace=[];c.bad=[]
    c.v.hook_del(c.hook);p=c.addr[a]
    c.body=load('plan')['procedures'][hex(a)]['length']if c.mode=='R'else c.img.procs[p][0][1]
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.body-1)
    def observe(vm,at,size,b):
        c.trace.append((b,c.read(vm.reg_read(SP)+4,16 if b==MOD else 8).hex()))
    def store(vm,k,p,n,v,o):
        if not(STACK-65536<=p and p+n<=STACK):c.bad.append((p,n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,store)
    for b,(lib,_)in NUMERIC.items():
        if lib in c.addr:
            ip=c.addr[lib];c.v.hook_add(UC_HOOK_CODE,observe,b,begin=ip,end=ip)
def inputs(r,j,a):
    t=(-0.,0.,-.5,.5,-1.,1.,-.9999999,.9999999,-.125,.125)
    x=t[j%len(t)] if j<32 else r.uniform(-1.,1.) if a==ACOS else r.uniform(-100.,100.)
    if a!=MOD:return [single(fbits(x))]
    y=(.125,-.25,.5,-1.,1.,2.,3.,9.)[j%8] if j<32 else r.uniform(.01,8.)*(-1 if j%2 else 1)
    return [single(fbits(x)),single(fbits(y))]
def direct(seed,n):
    errors={};obs={};check(n%2==0,'two startup modes')
    plan=load('plan')
    for a,(lib,fn)in NUMERIC.items():
        h=hex(a)
        if a==MOD and h not in plan['procedures']:continue
        check(h in plan['procedures'],'missing unary')
        r=keyed(seed,'trig-'+h);p=Counter();_,cpus=start()
        for c in cpus.values():monitor(c,a)
        wanted=hashlib.sha256();actual={m:hashlib.sha256()for m in cpus}
        for j in range(n):
            mode=j%2;args=inputs(r,j//2,a)
            for c in cpus.values():flag(c,mode)
            p['startup_'+str(mode)]+=1
            p['negative_zero']+=int(fbits(args[0])==0x80000000)
            p['positive_zero']+=int(fbits(args[0])==0)
            buffer=r.randbytes(160);code=fbits(fn(*args))
            want=[(a,b''.join(struct.pack('<d',x)for x in args).hex())]
            desired=word(code)+buffer+repr(want).encode();wanted.update(desired)
            for m,c in cpus.items():
                c.write(CLIENT,buffer);c.trace.clear();c.bad.clear()
                c.call(a,fp=tuple(fbits(x)for x in args),clobber=j,limit=500000)
                bits=c.v.reg_read(X0)&MASK;after=c.read(CLIENT,len(buffer))
                got=word(bits)+after+repr(c.trace).encode()
                actual[m].update(got)
                if desired!=got or c.bad:
                    d=errors.setdefault(h,{}).setdefault(m,dict(n=0,first=[],by_startup=[0,0]))
                    if len(d['first'])<16:d['first'].append(dict(case=j,x=args,expected=hex(code),observed=hex(bits),trace=list(c.trace),writes=list(c.bad)))
                    d['n']+=1;d['by_startup'][mode]+=1
        blocks={m:c.seen(a,c.body)for m,c in cpus.items()}
        lost=sum(d['n']for d in errors.get(h,{}).values())
        obs[h]=dict(cases=n,failures=lost,expected=wanted.hexdigest(),hashes={m:d.hexdigest()for m,d in actual.items()},
            paths=p,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
            models=['compiled mathematical support for the external CRT, tested on finite numeric inputs'])
    total=n*len(obs)
    return dict(observations=obs,differences=errors,summary=dict(roots=len(obs),cases=total,invocations=3*total,
                failures=sum(r['failures']for r in obs.values())))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
