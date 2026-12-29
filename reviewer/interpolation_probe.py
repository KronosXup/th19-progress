"""Independent memory model, including self-copy, aliased input, and signed timer endpoints."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
BASE=DATA+256
O=64
def model(r,k,j):
    src=bytearray(r.randbytes(640));a=r.getrandbits(32);b=r.getrandbits(32);left=480;right=528
    if j%7==0:right=left
    if k=='copy_vec':
        if j%4==0:left=O
        dest=src.copy();dest[O:O+12]=src[left:left+12]
        return src,dest,(BASE+left,),12,'self' if left==O else 'other'
    tick=0
    if k=='restore_ticks':
        tick=O
        if j%5==0:left=O
        raw=[0,1,-1,0x7fffffff,0x80000000,0x80000001,16777215,16777217,-16777217,0x40000040,0xc0000040]
        put(src,left+4,r.choice(raw)if j%2 else a)
        n=get(src,left+4);args=(BASE+left,);span=20
        alias=left==O
    else:
        n=0
        width,start,span={'start_rgb':(12,0xe8,0x170),'start_alpha':(4,0x140,0x170),'start_scalar':(4,0,48)}[k]
        e=O+start;tick=e+5*width
        alias=left==right
        args=(a,b,BASE+left,BASE+right)
        if k=='start_alpha':args=(a,b,r.getrandbits(32),r.getrandbits(32));alias=False
    # Both branches must be exercised independently from the source timer's current value.
    put(src,tick+16,(get(src,tick+16)&~1)|((j//2)%2))
    dest=src.copy()
    if k!='restore_ticks':
        if k=='start_rgb':pair=[b''.join(word(c)for c in src[s:s+3])for s in (left,right)]
        elif k=='start_scalar':pair=[src[s:s+4]for s in (left,right)]
        else:pair=[word(v&255)for v in args[2:]]
        for p,v in ((0,pair[0]),(1,pair[1]),(4,pair[0])):dest[e+p*width:e+(p+1)*width]=v
        put(dest,tick+20,a);put(dest,tick+24,b)
    flag=get(src,tick+16)
    if not flag&1:
        put(dest,tick+12,0);put(dest,tick+16,flag|1)
    put(dest,tick,n-1);put(dest,tick+4,n);put(dest,tick+8,fbits(float(signed(n))))
    return src,dest,args,span,str((flag&1,alias))
def guard(v,kind,p,n,value,c):
    if STACK-65536<=p and p+n<=STACK:return
    if not(BASE+O<=p and p+n<=c.end):c.bad.append([p,n])
def run(seed,count):
    plan,cpus=start()
    for c in cpus.values():
        c.bad=[]
        c.v.hook_add(UC_HOOK_MEM_WRITE,guard,c)
    obs={};diff={}
    for h,row in plan['procedures'].items():
        a=int(h,16);r=keyed(seed,h);k=row['details']['kind']
        hashes={m:hashlib.sha256()for m in cpus};expected=hashlib.sha256()
        paths=Counter();fails=0
        for j in range(count):
            src,out,args,span,pattern=model(r,k,j);paths[pattern]+=1;expected.update(out)
            for m,c in cpus.items():
                c.end=BASE+O+span;c.write(BASE,src);c.call(a,BASE+O,args=args,clobber=j)
                now=c.read(BASE,len(src));hashes[m].update(now)
                if now!=out or c.bad:
                    fails+=1
                    diff.setdefault(h,{}).setdefault(m,dict(case=j,first=mismatch(out,now),unexpected_writes=c.bad[:2]))
                    c.bad.clear()
        seen={m:c.seen(a,row['length'] if m=='R' else c.img.procs[c.addr[a]][0][1])for m,c in cpus.items()}
        obs[h]=dict(cases=count,models=[],failures=fails,paths=paths,image_blocks=seen,
            expected=expected.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
            same_observed_blocks=all(seen['R']['blocks']==seen[m]['blocks']for m in 'AB'))
    return dict(observations=obs,differences=diff,summary=dict(roots=len(obs),cases=len(obs)*count,invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in obs.values()),models=[]))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
