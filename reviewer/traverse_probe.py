"""Observe full lists, neighbors and cursors, including the fourth level where another begin overwrites a cursor."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
FIRST=0x40e0d0
NEXT=0x40e0a0
END=0x40e070
E_FIRST=0x40eab0
E_END=0x40ea60
REMOVE=0x40eb10
ROOTS=(FIRST,NEXT,END,E_FIRST,E_END,REMOVE)
B=DATA+0x4000
SIZE=0x1800
LIST=0x80
HEAD=0x300
OBJECT=0x800
STORE=0x1200
OWN=0x1300
LINK=0x1408
def bind(c):
    c.escapes=[]
    def capture(v,k,p,n,value,ctx):
        if STACK-65536<=p and p+n<=STACK:return
        if B<=p and p+n<=B+SIZE:return
        c.escapes.append((hex(p),n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,capture)
def build(d,r,n,level,busy):
    put(d,LIST+4,B+HEAD if n else 0);put(d,LIST+16,B+HEAD+(n-1)*16 if n else B+LIST)
    put(d,LIST+36,level)
    for i in range(4):
        other=B+HEAD+16*r.randrange(n)if n else 0
        if i==level:other=B+HEAD+16*r.randrange(max(n,1)) if busy else 0
        put(d,LIST+20+i*4,other)
    for k in range(max(n,1)):
        p=HEAD+k*16;put(d,p,B+OBJECT+0x20*k)
        put(d,p+4,B+p+16 if k+1<n else 0);put(d,p+8,B+p-16 if k else B+LIST);put(d,p+12,B+LIST)
def step(d,a,stats):
    level=get(d,LIST+36);cur=LIST+20+level*4;src=get(d,cur)
    if a in (END,E_END):
        put(d,cur,0);put(d,LIST+36,max(0,level-1));stats['pop'if level else'base']+=1;return None
    if a in (FIRST,E_FIRST):
        if src:
            if level==3:stats['depth_limit']+=1
            level=min(level+1,3);put(d,LIST+36,level);cur=LIST+20+level*4
            stats['nested']+=1
        src=get(d,LIST+4)
    if not src:
        put(d,cur,0);stats['empty']+=1;return 0
    off=src-B;rest=get(d,off+4)
    put(d,cur,rest);stats['more'if rest else'last']+=1
    return get(d,off)
def deletion(d,j,r,stats):
    put(d,STORE+0x38,r.choice([0,1,2,20,MASK]));owner=[0,1,2][(j//4)%3]
    put(d,LINK+12,B+OWN if owner else 0);put(d,OWN+16,B+LINK if owner==2 else B+0x15d0)
    first=0x1500 if j&1 else 0;last=0x1580 if j&2 else 0
    for off,p,side in [(4,first,8),(8,last,4)]:
        put(d,LINK+off,B+p if p else 0)
        if p:put(d,p+side,B+LINK)
    out=d.copy()
    if owner==2:put(out,OWN+16,get(d,LINK+8));stats['tail']+=1
    if not owner:stats['detached']+=1
    if first:put(out,first+8,get(d,LINK+8));stats['next']+=1
    if last:put(out,last+4,get(d,LINK+4));stats['prior']+=1
    out[LINK+4:LINK+16]=bytes(12);put(out,STORE+0x38,get(d,STORE+0x38)-1)
    return out
def receiver(a):
    if a==REMOVE:return B+STORE
    return B+LIST-(0x4b4c if a in (E_FIRST,E_END)else 0x8156d4)
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():bind(c)
    for a in ROOTS:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE);stats=Counter()
        digest=hashlib.sha256();seen={m:hashlib.sha256() for m in cpus};fail=0
        for j in range(n):
            d=bytearray(src);args=();ret=None
            if a!=REMOVE:
                build(d,r,(j//8)%10,j%4,bool(j%8>=4));out=d.copy();ret=step(out,a,stats)
            else:out=deletion(d,j,r,stats);args=(B+LINK-8,)
            want=bytes(out)+(word(ret)if ret is not None else b'');digest.update(want)
            for m,c in cpus.items():
                c.write(B,d);value=c.call(a,ecx=receiver(a),args=args,clobber=j)
                after=c.read(B,SIZE);raw=after+(word(value)if ret is not None else b'');seen[m].update(raw)
                if raw!=want or c.escapes:
                    fail+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,first=mismatch(out,after),returns=[ret,value],outside=c.escapes[:2]))
                    c.escapes.clear()
        marks={m:c.seen(a,plan['procedures'][h]['length']if m=='R'else c.img.procs[c.addr[a]][0][1])for m,c in cpus.items()}
        obs[h]=dict(cases=n,failures=fail,paths=stats,models=[],expected=digest.hexdigest(),hashes={m:q.hexdigest() for m,q in seen.items()},
              blocks=marks,same_observed_blocks=marks['R']==marks['A']==marks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(q['failures']for q in obs.values())),observations=obs,differences=errors)
def resume(seed,n):
    plan,cpus=start()
    for c in cpus.values():bind(c)
    r=keyed(seed,'nested_projectiles');checks=Counter();bad={};trace={m:hashlib.sha256()for m in cpus};expect=hashlib.sha256()
    for j in range(n):
        d=bytearray(r.randbytes(SIZE));count=r.randrange(4,10);build(d,r,count,0,False)
        levels=1+j%5
        prefix=[FIRST]*levels
        suffix=[NEXT,NEXT]+[END,NEXT]*(levels-1)+[NEXT]*(count+1)+[END]
        current=d.copy();values=[]
        for a in prefix+suffix:
            val=step(current,a,checks);values.append((val,bytes(current)))
        for m,c in cpus.items():
            c.write(B,d)
            def execute(seq,k):
                for i,a in enumerate(seq,k):
                    value=c.call(a,ecx=receiver(a));observed=c.read(B,SIZE);ret,out=values[i]
                    result=(value if ret is not None else None)
                    if (result,observed)!=(ret,out)or c.escapes:bad.setdefault(m,dict(j=j,index=i,at=hex(a),mismatch=mismatch(out,observed),returns=[ret,result]))
                    trace[m].update(observed+word(result or 0))
                    if m=='R':expect.update(out+word(ret or 0))
            execute(prefix,0);snapshot=c.read(B,SIZE);cursor=LIST+20+4*get(snapshot,LIST+36)
            execute(suffix[:1],len(prefix));advanced=c.read(B,SIZE)
            # Failure injection uses the candidate's own state, never data read from a different image.
            wrong=paint(snapshot,cursor,get(advanced,cursor))
            c.write(B,wrong);incorrect=c.call(NEXT,ecx=receiver(NEXT))
            check(incorrect!=values[len(prefix)][0]and not c.escapes,'failure injection did not change result')
            checks['detected_missing_cursor']+=1
            c.write(B,snapshot);execute(suffix,len(prefix))
            c.write(B,snapshot);execute(suffix,len(prefix))
            checks['restores']+=2
    out={m:q.hexdigest()for m,q in trace.items()}
    check(set(out.values())=={expect.hexdigest()}and not bad,'chained state mismatch '+str(bad))
    return dict(summary=dict(roots=3,windows=n,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=len(bad),additional_credit=0),
        checks=checks,differences=bad,hashes=out,expected=expect.hexdigest())
if __name__=='__main__':print(json.dumps((resume if len(sys.argv)>3 else run)(sys.argv[1],int(sys.argv[2]))))
