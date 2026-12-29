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
def make(k,j,r):
    p=DATA+64+(j%12)*4
    scope=0x2800
    if k in ('subtract','plus','accumulate'):scope=96
    if k in ('clear_record','clear_curve','tween2','curve','tween3','exclude','list_reset','start'):scope=0x360
    if k in ('tween_rgb','defaults'):scope=0x800
    x=bytearray(r.randbytes(scope));y=x.copy()
    def setboth(at,u):put(x,at,u);put(y,at,u)
    arg=();out=None;fp=None;cx=p
    if k=='load_template':
        index=j%3;cx=p+0x900;arg=(p,index)
        setboth(0xb10,p+0x1000)
        source=0x1000+index*0x634
        y[:0x4d8]=x[source:source+0x4d8]
        links(y,p);timer(y,0x4e0);timer(y,0x4f4)
    elif k=='defaults':
        for off in (0x54,0x58,0x5c,0x60,0x6c,0x70,0x494):put(y,off,fbits(1.))
        put(y,0x498,fbits(math.pi));put(y,0x49c,65536);put(y,0x4ac,MASK)
        y[0x3d4:0x414]=struct.pack('<16f',*[float(i%5==0)for i in range(16)])
        y[0x4b4:0x4d0]=bytes(28)
        for off in (0x4b4,0x4b5,0x4c0):y[off]=1
        put(y,0x564,0);put(y,0x568,0)
        for t in (0x4e0,0x4f4):put(y,t,-999999);put(y,t+4,0);put(y,t+8,0)
        links(y,p)
    elif k.startswith('scale_'):
        offset={'scale_54':0x54,'scale_58':0x58,'scale_5c':0x5c,'scale_x':0x54,'scale_y':0x58}[k]
        depth=1+j%5
        values=[]
        for i in range(depth):
            base=0x634*i
            setboth(base+0x564,p+base+0x634 if i+1<depth else 0)
            scale=rounded(r.choice([0.,-0.,1.,-1.,r.uniform(-4,4),r.uniform(-1.,1.)]))
            setboth(base+offset,fbits(scale));values.append(scale)
            setboth(base+0x4bc,(r.getrandbits(32)&~256)|(256 if (j//5)%6==i else 0))
        count=min(depth,1+(j//5)%6)
        coef=1.
        for v in reversed(values[:count]):coef=rounded(coef*v)
        if k in ('scale_x','scale_y'):
            extra=rounded(r.uniform(-2.0,2.0));setboth(0x74 if k=='scale_x' else 0x78,fbits(extra));coef=rounded(coef*extra)
        fp=fbits(coef)
    elif k in ('subtract','plus','accumulate'):
        A=[rounded(r.uniform(-1e5,1e5)) for _ in range(3)];B=[rounded(r.uniform(-1e5,1e5)) for _ in range(3)]
        for q in range(3):
            setboth(4*q,fbits(A[q]));setboth(16+q*4,fbits(B[q]))
        dst=[32,0,16][j%3];arg=(p+dst,p+16);out=p+dst
        vec=struct.pack('<3f',*[rounded(u-v if k=='subtract'else u+v)for u,v in zip(A,B)])
        if k=='accumulate':y[:12]=vec
        y[dst:dst+12]=vec
    elif k in ('tween2','curve','tween3','tween_rgb'):
        n=r.getrandbits(32);mode=r.getrandbits(32)
        off={'tween2':0,'curve':0,'tween3':0x90,'tween_rgb':0x2c4}[k]
        width=8 if k=='tween2' else 12
        t=off+width*5
        sources=[0x220,0x250,0x280,0x2a0]
        if k=='tween_rgb':sources=[0x600,0x640];setboth(0x4c4,j%2<<16)
        if k!='curve':sources=sources[:2]
        arg=(n,mode,*[p+q for q in sources])
        put(y,t+20,n);put(y,t+24,8 if k=='curve' else mode)
        copies=[]
        for i,q in enumerate(sources):
            v=struct.pack('<3I',*x[q:q+3]) if k=='tween_rgb' else x[q:q+width]
            y[off+i*width:off+(i+1)*width]=v;copies.append(v)
        y[off+4*width:off+5*width]=copies[0]
        if k=='tween_rgb' and not x[0x4c6]:y[0x4c6]=1
        timer(y,t)
    elif k in ('clear_curve','clear_record'):
        count=88 if k=='clear_curve' else 84
        y[:count]=bytes(count);out=p
    elif k in ('change','start'):
        n=r.getrandbits(32);arg=(n,)
        if k=='change':
            put(y,0x17d4,get(x,0x17d0));put(y,0x17d0,n);timer(y,0x298)
        else:put(y,0x1d4,n);put(y,0x1d8,0);timer(y,0x18c)
    elif k=='list_reset':
        q=p+0x200 if j%2 else 0;arg=(q,)
        y[:40]=word(q)+bytes(12)+word(p)+bytes(20)
    elif k=='exclude':
        limit=r.randrange(2,31);n=r.randrange(min(16,limit-1));pos=j%limit
        values=r.sample(range(limit),n);add=pos if j%3==0 else r.randrange(limit)
        if len(set(values+[add]))==limit:assert False
        setboth(0,pos);setboth(8,limit);setboth(212,n)
        for idx,val in enumerate(values):setboth(144+idx*4,val)
        arg=(add,)
        if add not in values:
            put(y,144+4*n,add);put(y,212,n+1);values.append(add)
            while pos in values:pos=(pos+1)%limit
            put(y,0,pos)
    else:raise ValueError(k)
    red=r.randbytes(32);return p-16,red[:16]+x+red[16:],red[:16]+y+red[16:],cx,arg,out,fp
import laser_probe as lasers
import slot_address_probe as extra
import motion_probe as direction
import projectile_probe as state, projectile_cursor as cursor, projectile_release as closing
import initializer_probe as more, action_bank_probe as banks
def run(seed,count):
    plan,cpus=start();issues={};report={};total=0
    for h,row in plan['procedures'].items():
        if h in NEW_ROOTS or int(h,16) in (*more.ROOTS,*banks.ORDER,*state.ROOTS,*cursor.ROOTS,*closing.ROOTS,*direction.ROOTS,*lasers.ROOTS,*extra.ROOTS):continue
        k=row['details']['kind'];r=keyed(seed,h);a=int(h,16)
        expected=hashlib.sha256();digests={m:hashlib.sha256()for m in cpus}
        for j in range(count):
            start_at,source,desired,cx,argv,want,fp=make(k,j,r)
            desired+=word(want) if want is not None else word(fp) if fp is not None else b''
            expected.update(desired)
            for m,c in cpus.items():
                c.write(start_at,source)
                result=c.call(a,cx,edx=j,args=argv,clobber=j,limit=40000)
                got=c.read(start_at,len(source))+(word(result) if want is not None else word(c.v.reg_read(X0)) if fp is not None else b'')
                digests[m].update(got)
                if got!=desired:
                    pos=mismatch(desired,got)
                    issues.setdefault(h,dict(mode=m,index=j,first=pos,original=desired[pos:pos+8].hex(),actual=got[pos:pos+8].hex()))
            total+=1
        coverage={}
        permit=[(int(z,16),v['length']) for z,v in plan['procedures'].items()if v['details']['kind'].startswith('scale_')]
        for m,c in cpus.items():
            length=row['length']if m=='R' else load(m)['observed'][hex(c.addr[a])]['n']
            coverage[m]=c.seen(a,length,permit if k.startswith('scale_')else ())
        hashed={m:t.hexdigest()for m,t in digests.items()}
        check(h in issues or len(set(hashed.values())|{expected.hexdigest()})==1,'unobserved difference')
        report[h]=dict(kind=k,cases=count,executed=coverage['R'],results=hashed,expected=expected.hexdigest(),same_observed_blocks=coverage['A']==coverage['B']==coverage['R'])
    return dict(summary=dict(roots=len(report),cases=total,invocations=total*3,failures=len(issues),services=[]),differences=issues,observations=report)

def joined(seed,count,n,entries,normal,slots,pools,chain,retire,geometry,laser_cases,direct_n):
    a=run(seed,count);b=more.run(seed,n);c=banks.run_extra(seed,entries)
    d=state.run(seed,normal,slots,pools)
    e=cursor.run(seed,chain);f=closing.run(seed,retire)
    g=direction.run(seed,geometry)
    laser=lasers.run(seed,laser_cases)
    allgroups=(a,b,c,d,e,f,g,laser,extra.test(seed,direct_n))

    allowed=load('plan')['procedures'].keys()-NEW_ROOTS
    check(len(a['observations'])==20 and not a['observations'].keys()&b['observations'].keys(),'incorrect previous set')
    allobs={}
    for q in allgroups:
        check(not (allobs.keys()&q['observations'].keys()),'duplicate entry')
        allobs.update(q['observations'])
    check(set(allobs)==allowed and len(allobs)==66,'incomplete controller')
    totals={k:sum(q['summary'][k]for q in allgroups)for k in ('roots','invocations','cases','failures')}
    return dict(observations=allobs,summary=totals,parts=[q['summary']for q in allgroups],system=f['system'],
        differences={k:v for q in allgroups for k,v in q['differences'].items()})

import wk_laser_area_probe as fresh
NEW_ROOTS=set(['0x530180', '0x530250', '0x530320'])
def together(seed,*params):
    old=joined(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures']),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
