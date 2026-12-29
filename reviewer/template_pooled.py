"""Behavior of state copy, link initialization, interpolation and hierarchical transforms.
All inputs are synthetic numbers or local test pointers. No image, script stream or saved verdict is supplied."""
import sys
import math
sys.path[:0]=['/judge','/libpy']
from bare import *
def rounded(v):return single(fbits(v))
def timer(buf,t):
    flag=get(buf,t+16)
    put(buf,t,-1);put(buf,t+4,0);put(buf,t+8,0)
    if not flag&1:put(buf,t+12,0);put(buf,t+16,flag|1)
def links(buf,p):
    buf[0x5f4:0x614]=bytes(32)
    put(buf,0x578,0)
    for j in range(5):
        k=0x50c+16*j
        buf[k:k+16]=word(p)+bytes(12)
def sample(k,j,r):
    p=DATA+128+(j%16)*4
    x=bytearray(r.randbytes(0x2400));q=0x800;t=0xb00
    put(x,q+0x210,p+0x1000);put(x,q+0x224,p+t)
    n=r.randrange(192) if k=='prepare_program'else j%3
    put(x,t+4*n,0 if j%3==0 else p+0x2000)
    y=x.copy();ecx=p;args=();want=None
    if k=='load_template':
        where=0x1000+n*0x634
        y[:0x4d8]=x[where:where+0x4d8];links(y,p);timer(y,0x4e0);timer(y,0x4f4)
        ecx=p+q;args=(p,n)
    else:
        for off in (0x54,0x58,0x5c,0x60,0x6c,0x70,0x494):put(y,off,fbits(1))
        put(y,0x498,fbits(math.pi));put(y,0x49c,65536);put(y,0x4ac,MASK)
        y[0x3d4:0x414]=struct.pack('<16f',*[float(i%5==0)for i in range(16)])
        y[0x4b4:0x4d0]=bytes(28)
        for off in (0x4b4,0x4b5,0x4c0):y[off]=1
        put(y,0x564,0);put(y,0x568,0)
        for off in (0x4e0,0x4f4):put(y,off,-999999);put(y,off+4,0);put(y,off+8,0)
        links(y,p)
        if k=='prepare_program':
            ecx=p+q;args=(p,n)
            if not get(x,t+4*n):y[:0x634]=bytes(0x634);want=MASK
            else:
                want=0;struct.pack_into('<H',y,0x45c,n)
                put(y,0x1c,get(x,q));put(y,0x20,get(x,q));put(y,0x28,n);put(y,0x2c,0)
                y[0x4c3]=0;y[0x4c0]=2;y[0x4b4]=0;timer(y,0x4e0);timer(y,0x4f4)
    red=r.randbytes(32)
    return p-16,red[:16]+x+red[16:],red[:16]+y+red[16:],ecx,args,want
def test(seed,count):
    plan,cpus=start();issues={};obs={}
    for c in cpus.values():c.v.hook_del(c.hook)
    for h,row in plan['procedures'].items():
        if h not in ('0x404cf0','0x4c1b10'):continue
        k=row['details']['kind'];a=int(h,16);r=keyed(seed,h)
        hashes={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256()
        hooks={};fail=0;paths=collections.Counter()
        for m,c in cpus.items():
            b=c.addr[a];end=b+(row['length']if m=='R'else c.img.procs[b][0][1])-1
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=b,end=end)
        for j in range(count):
            p,x,y,cx,args,ret=sample(k,j,r)
            want=y+(word(ret)if ret is not None else b'');ref.update(want);paths[str(ret)]+=1
            for m,c in cpus.items():
                c.write(p,x);result=c.call(a,cx,edx=j,args=args,clobber=j,limit=64000)
                now=c.read(p,len(x))+(word(result)if ret is not None else b'')
                hashes[m].update(now)
                if now!=want:
                    fail+=1;idx=mismatch(now,want);issues.setdefault(h,{}).setdefault(m,dict(index=j,offset=idx,expected=want[idx:idx+8].hex(),actual=now[idx:idx+8].hex()))
        blocks={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);blocks[m]=c.seen(a,row['length'] if m=='R'else c.img.procs[c.addr[a]][0][1])
        obs[h]=dict(cases=count,failures=fail,models=[],hashes={m:x.hexdigest()for m,x in hashes.items()},expected=ref.hexdigest(),
            paths=paths,blocks=blocks,same_observed_blocks=blocks['A']==blocks['B']==blocks['R'])
    return dict(summary=dict(roots=len(obs),cases=len(obs)*count,invocations=sum(v.calls for v in cpus.values()),failures=sum(q['failures']for q in obs.values()),models=[]),observations=obs,differences=issues)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
