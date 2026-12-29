"""Numeric ECL clients. Returns, range failure edges, remote registers, untouched bytes and bounded copies."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
ROOTS={0x406780,0x407390,0x407c60,0x407c80,0x4080d0,0x4080f0,0x408100,0x408110,0x40ea90,0x40eaa0,
       0x40f760,0x40f790,0x40f7a0,0x40f7c0,0x40f7e0,0x40f7f0,0x40f810,0x40f8f0,0x410030,0x410040,
       0x4100e0,0x50d080,0x50d0f0,0x50d380}
BOUND={0x40f810:16,0x50d080:8,0x50d0f0:8,0x50d380:30}
ARENA=DATA+0x200
SOURCE=DATA+0x10000
TARGET=DATA+0x14000
PEER=DATA+0x20000
VIEW=DATA+0x23000
EXTRA=VIEW+0x81570c
COMBAT=DATA+0x24000
SCORE=0x62b0c0
FAIL=0x4027a0
COPY=0x46d433
WORD64=(1<<64)-1
SPAN={0x407c60:0x650,0x4080d0:0x330,0x408100:0x6a0,0x40f7c0:0x330,
      0x40f7f0:0x6870,0x50d080:0x6870,0x50d0f0:0x6870,0x50d380:0x4ca0}
def quad(n):return struct.pack('<Q',n&WORD64)
def rand(r):return r.choice([0,1,2,8,255,256,258,0x7fffffff,0x80000000,MASK-1,MASK,r.getrandbits(32)])
def setup(c):
    v=c.v;v.mem_map(EXTRA&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    score=c.addr[SCORE];check(c.addr[SCORE+4]==score+4,'discontinuous score')
    v.mem_protect(score&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    for g,p in [(0x5d1a50,ARENA),(0x5d1a3c,COMBAT),(0x5d1a54,ARENA)]:v.mem_write(c.addr[g],word(p))
    c.outside=[];c.text=[];c.errors=0
    def writes(vm,k,p,n,val,raw):
        if STACK-65536<=p and p+n<=STACK:return
        if ARENA<=p and p+n<=ARENA+c.size:return
        if c.entry==0x410040 and score<=p and p+n<=score+8:return
        c.outside.append((hex(p),n))
    def observe(vm,p,n,k):
        if k==FAIL:c.errors+=1;vm.emu_stop();return
        c.text.append(struct.unpack('<III',c.read(vm.reg_read(SP)+4,12)))
    for t in [FAIL,COPY]:
        p=c.addr[t];v.hook_add(UC_HOOK_CODE,observe,t,begin=p,end=p)
    v.hook_add(UC_HOOK_MEM_WRITE,writes)
def fixture(r,j,a):
    size=SPAN.get(a,0x200);src=bytearray(r.randbytes(0x220));buf=bytearray(r.randbytes(size))
    n=rand(r);score=r.choice([0,1,999999998,999999999,10**9,0xffffffff,1<<32,WORD64-2,r.getrandbits(64)])
    ix=j%BOUND[a]if a in BOUND else j%64
    args=();cx=ARENA;dx=rand(r);fp=();ret=None;special=None;calls=[];tags=[]
    rem={TARGET+0x6858:word(rand(r)),EXTRA:word(rand(r)),COMBAT+0x35fc:word(rand(r)),PEER+0x10:word(rand(r)),TARGET:word(VIEW),TARGET+0x28:word(PEER)}
    if a==0x407390:
        for i in [0,4]:
            put(buf,i,fbits(r.uniform(-1100,1100)))
            put(src,i,get(buf,i)if j%5==0 else fbits(r.uniform(-1100,1100)))
    if a in (0x4080d0,0x40f7c0):put(buf,0x310,SOURCE if a==0x40f7c0 or j%2 else 0)
    if a==0x408110:
        put(buf,8,SOURCE if j%3 else 0);put(src,4,n)
    if a==0x40f8f0:put(buf,12,(get(buf,12)&~0x60)|((j%4)<<5))
    if a==0x50d380:put(buf,0x4c84,TARGET)
    out=buf.copy();final=score
    if a==0x406780:put(out,0,0);ret=ARENA
    elif a==0x407390:
        dx=SOURCE;special='xmm'
        def f(x):return single(fbits(x))
        x,y=(f(single(get(buf,i))-single(get(src,i)))for i in [0,4])
        ret=fbits(f(x*x)+f(y*y))
    elif a==0x407c60:args=(SOURCE,);out[0x614:0x620]=src[:12]
    elif a==0x407c80:args=(n,);put(out,0,n)
    elif a==0x4080d0:ret=int(get(buf,0x310)!=0)
    elif a==0x4080f0:
        key=get(buf,4)if j%2 else n;args=(key,);ret=int(key==get(buf,4));special='al'
    elif a==0x408100:ret=ARENA+0x68c
    elif a==0x408110:ret=int(bool(get(buf,8)and (get(src,4)&2)))
    elif a==0x40ea90:ret=get(buf)
    elif a==0x40eaa0:args=(ix,);ret=ARENA+4*ix
    elif a in (0x40f760,0x40f7a0,0x4100e0):
        pos,bit={0x40f760:(0x7c,8),0x40f7a0:(0x18,0),0x4100e0:(0x94,0)}[a]
        put(out,pos,(get(buf,pos)&~(1<<bit))|((n&1)<<bit));args=(n,)
    elif a==0x40f790:put(out,0x7c,get(buf,0x7c)|8)
    elif a==0x40f7c0:ret=get(src,0x1a0)
    elif a==0x40f7e0:fp=(rand(r),n);put(out,0x48,n)
    elif a==0x40f7f0:
        ret=ARENA+0x400;args=(ret,);put(out,0x400,get(buf,0x6858))
    elif a==0x40f810:
        ptr=0 if j%3==0 else TARGET
        args=(ix,ptr);put(out,0x54+4*ix,get(rem[TARGET+0x6858])if ptr else 0)
        tags.append('set' if ptr else 'clear')
    elif a==0x40f8f0:ret=int((get(buf,12)&0x60)==0x40)
    elif a==0x410030:ret=ARENA+0x48
    elif a==0x410040:
        args=(n,);value=(score+n//10)&WORD64;final=min(value,999999999)
        tags.append('cap'if value>=10**9 else'within')
        if value<score:tags.append('u64_wrap')
    elif a in (0x50d080,0x50d0f0):
        size=r.choice([0,1,2,3,32,62,63,r.randrange(64)])
        src[:size+1]=bytes(r.randrange(1,256)for _ in range(size))+b'\0'
        ptr=SOURCE if j%3 else 0;pos=0x63b8+ix*136
        if a==0x50d080:
            flag=r.getrandbits(32);args=(ix,n,flag,ptr);put(out,pos,n)
            if signed(n)<0:
                tags.append('disabled');offsets=[]
            else:put(out,pos+4,flag);offsets=[8,72]
        else:args=(ix,ptr);offsets=[72]
        for k in offsets:
            if ptr:
                out[pos+k:pos+k+size+1]=src[:size+1];calls.append((ARENA+pos+k,64,SOURCE))
            else:out[pos+k]=0
        if offsets:tags.append('missing'if not ptr else 'length_'+str(size))
    elif a==0x50d380:
        args=(ix,);key={0:EXTRA,1:PEER+0x10,29:COMBAT+0x35fc}.get(ix)
        ret=get(rem[key])if key else get(buf,0x4ad0+4*ix)
        tags.append('reg_'+str(ix))
    else:raise ValueError(hex(a))
    return buf,src,rem,score,args,cx,dx,fp,ret,special,calls,tags,out,final
def reject(c,a):
    limit=BOUND[a];bad=[limit,limit+1,127,256,65535,0x7fffffff,0x80000000,MASK]
    for i in bad:
        c.text.clear();c.outside.clear()
        args={0x40f810:(i,0),0x50d080:(i,5,19,SOURCE),0x50d0f0:(i,SOURCE),0x50d380:(i,)}[a]
        init=c.read(ARENA,c.size);k=c.errors
        try:c.call(a,ARENA,args=args)
        except ValueError as e:check('stack or return error'in str(e),'unexpected invalid argument path')
        else:raise ValueError('invalid access returned')
        check(c.errors==k+1 and c.v.reg_read(IP)==c.addr[FAIL],'missed failure edge')
        check(not c.outside and not c.text and c.read(ARENA,c.size)==init,'mutation before failure')
    return len(bad)
def digest(data,score,value,text):
    return bytes(data)+quad(score)+(b''if value is None else word(value))+repr(text).encode()
def run(seed,n):
    plan,cpus=start();total=0;obs={};diff={};neg=Counter()
    for c in cpus.values():setup(c)
    for a in sorted(ROOTS):
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h);ref=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};fails=0;counts=Counter()
        for j in range(n):
            buf,src,rem,score,args,cx,dx,fp,ret,mode,calls,tags,out,post=fixture(r,j,a)
            edge=r.randbytes(16);want=digest(out,post,ret,calls)
            ref.update(want);total+=1;counts.update(tags);counts['copies']+=len(calls)
            for m,c in cpus.items():
                c.entry=a;c.text.clear();c.size=len(buf);c.outside.clear()
                c.write(ARENA-16,edge+buf+edge);c.write(SOURCE,src)
                c.v.mem_write(c.addr[SCORE],quad(score))
                for p,val in rem.items():c.v.mem_write(p,val)
                answer=c.call(a,cx,edx=dx,fp=fp,args=args,clobber=j)
                if mode=='al':answer&=255
                if mode=='xmm':answer=c.v.reg_read(X0)&MASK
                delta=c.read(ARENA,c.size);value=struct.unpack('<Q',c.read(c.addr[SCORE],8))[0]
                data=digest(delta,value,answer if ret is not None else None,c.text)
                hashes[m].update(data)
                check(c.read(ARENA-16,16)==edge==c.read(ARENA+c.size,16)and src==c.read(SOURCE,len(src)),'incorrect boundary or input')
                if data!=want or c.outside:
                    fails+=1;at=mismatch(data,want)
                    diff.setdefault(h,{}).setdefault(m,dict(case=j,first=at,bytes=[want[at:at+8].hex(),data[at:at+8].hex()]if at is not None else None,writes=c.outside[:5],calls=[calls,c.text[:]],result=[ret,answer],score=[score,post,value]))
        seen={};paths={}
        for m,c in cpus.items():
            if m=='R':body=row['length']
            else:
                proc=c.addr[a];body=c.img.procs[proc][0][1]
                if a in BOUND:
                    check(c.read(proc+body-1,1)==b'\xcc','missing trap following nonreturning call')
                    body-=1
            allowed=[]
            if a in (0x50d080,0x50d0f0):allowed.append((COPY,90 if m=='R'else c.img.procs[c.addr[COPY]][0][1]))
            seen[m]=c.seen(a,body,allowed)
            if a in BOUND:
                neg[m]+=reject(c,a)
                check(all(p==c.addr[FAIL]or c.addr[a]<=p and p+length<=c.addr[a]+body for p,length in c.blocks),'escaped rejection')
                path=sorted((p-c.addr[a],length)for p,length in c.blocks if p!=c.addr[FAIL]);c.blocks.clear()
                coverage=set(i for p,l in path+seen[m]['blocks']for i in range(p,p+l))
                check(coverage==set(range(body)),'unexercised body in '+h)
                paths[m]=path
        obs[h]=dict(cases=n,failures=fails,hashes={m:z.hexdigest()for m,z in hashes.items()},expected=ref.hexdigest(),paths=counts,
            blocks=seen,invalid=paths,same_observed_blocks=seen['R']==seen['A']==seen['B']and(not paths or paths['R']==paths['A']==paths['B']))
    return dict(summary=dict(cases=total,roots=len(obs),invocations=sum(c.calls for c in cpus.values())-sum(neg.values()),failures=sum(v['failures']for v in obs.values()),
                rejected=neg,services=[]),differences=diff,observations=obs)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
