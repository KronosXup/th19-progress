"""Independent numeric contact oracle and actual release linkage. No input from one CPU to another."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
import math
CIRCLE=0x418690
SQUARE=0x416f10
BAND=0x417a10
CROSS=0x419550
OUTER=0x41fce0
BOX=0x4d44e0
BASIC=0x41e110
CIRCLE_THREE=(0x4264d0,0x42a1b0)
BOX_THREE=(0x4265b0,0x42a290)
END=(0x41fdc0,0x4266d0)
SLOTS={CIRCLE:[0x18],OUTER:[0xb0,0xbc,0xc8],0x4264d0:[0x18,0xac,0xb8],0x42a1b0:[0x18,0xb0,0xbc],0x4265b0:[0x18,0xac,0xb8],0x42a290:[0x18,0xb0,0xbc]}
BASE=DATA+0x400
OBJ=0x40
POINT=0x140
POOL=0x240
SIZE=0x3600
def f(v):return single(fbits(v))
def squared(x,y):return f(f(x*x)+f(y*y))
def box_contact(x,y,w,h,angle,px,py,r):
    sn=f(math.sin(-angle));cs=f(math.cos(-angle));dx=f(px-x);dy=f(py-y)
    u=f(f(dx*cs)-f(dy*sn));v=f(f(dx*sn)+f(dy*cs))
    hx=f(w/2);hy=f(h/2)
    if abs(u)<=f(hx+r) and abs(v)<=hy:return True
    if abs(u)<=hx and abs(v)<=f(hy+r):return True
    return any(squared(f(u+sx*hx),f(v+sy*hy))<f(r*r)for sx in (-1,1)for sy in (-1,1))
def point_test(x,y,px,py,rad,r):
    d=squared(f(x-px),f(y-py))
    return d<=f(f(rad+r)**2)
def shape(r,j,a,src):
    d=bytearray(src[:0x200]);x=f(r.uniform(-200,200));y=f(r.uniform(-200,200))
    rad=f(r.choice([0.,1.,4.,8.,r.uniform(1,25)]));reach=f(r.choice([0.,2.,5.,r.uniform(.5,14)]))
    w=f(r.choice([0.,4.,24.,r.uniform(0,40)]));h=f(r.choice([1.,9.,30.,r.uniform(.25,40)]))
    angle=r.choice([0.,-0.,f(1.57079632679),f(3.14159265359),f(r.uniform(-6.3,6.3))])
    where=SLOTS.get(a,[0x18]);site=(j//9)%len(where)
    mode=j%9
    if mode>=2 and mode<=6:
        x,y=0.,0.;rad,reach=3.,2.;w,h=8.,6.;angle=0.
    pts=[]
    for k,off in enumerate(where):
        if k!=site and mode!=8:u,v=x+499+k,y-699-k
        elif mode==0:u,v=x,y
        elif mode==1:u,v=x+200,y-130
        elif mode==2:u,v=rad+reach,0.
        elif mode==3:u,v=rad,0.
        elif mode==4:u,v=w/2+rad,0.
        elif mode==5:u,v=w/2+rad,h/2+rad
        elif mode==6:u,v=4.,3.
        else:u,v=x+r.uniform(-36,36),y+r.uniform(-36,36)
        u=f(u);v=f(v);pts.append((u,v));put(d,OBJ+off,fbits(u));put(d,OBJ+off+4,fbits(v))
    put(d,OBJ+0x9c,fbits(rad));put(d,OBJ+0x34,fbits(angle));put(d,POINT,fbits(x));put(d,POINT+4,fbits(y))
    u,v=pts[0]
    calls=[];args=(BASE+POINT,fbits(reach));params=dict(ecx=BASE+OBJ,args=args)
    def rect(*values):
        calls.append(tuple(map(fbits,values)))
        return box_contact(*values)
    if a==SQUARE:answer=squared(f(x-u),f(y-v))<f(f(rad*rad)+f(reach*reach))
    elif a==BAND:answer=abs(f(x-u))<rad
    elif a==CROSS:answer=rect(u,v,rad,f(7*rad),0.,x,y,reach)or rect(u,v,f(7*rad),rad,0.,x,y,reach)
    elif a==BASIC:answer=rect(u,v,f(4*rad),rad,angle,x,y,reach)
    elif a in BOX_THREE:
        params.update(args=(BASE+POINT,fbits(angle),fbits(h),fbits(w)))
        answer=any(rect(x,y,w,h,angle,l,k,rad)for l,k in pts)
    elif a==BOX:
        slots=tuple(map(fbits,(x,y,w,h,angle,u,v,rad)))
        params=dict(fp=slots[:4],args=slots[4:],pop=0)
        answer=rect(x,y,w,h,angle,u,v,rad)
    else:
        check(a in SLOTS,'unknown shape')
        answer=any(point_test(l,k,x,y,rad,reach)for l,k in pts)
    kind=('hit'if answer else'miss')+'_'+str(site)+'_'+str(len(calls))
    return bytes(d),params,bytes(d),int(answer),calls,kind
def release(r,j,a,src):
    d=bytearray(src);fields=(0x60,0xa8,0xac)if a==END[0]else(0x60,0xa4,0xa8)
    for p in (0x714,0x71c,0x734,0x73c):put(d,POOL+p,0)
    active=[];keys=[]
    def slot(i):return POOL+0x754+i*0x64c
    for i in range(6):put(d,slot(i)+0x540,0)
    for i,off in enumerate(fields):
        id=((r.randrange(1,60000)<<16)|i);type_id=(j//(5**i))%5
        if type_id==4:id|=0xffff
        put(d,OBJ+off,0 if not type_id else id)
        put(d,slot(i)+0x4d8,id if type_id!=2 else id^0x10000)
        d[slot(i)+0x644]=int(type_id>=2)
        if type_id==4:
            link=0x3300+i*16
            put(d,link,BASE+slot(i));put(d,link+4,0);put(d,POOL+(0x714,0x71c,0x73c)[i],BASE+link)
        if type_id>=3:active.append(i)
        link=0x3220+i*16;put(d,slot(i)+0x540,BASE+link);put(d,link,BASE+slot(3+i));put(d,link+4,0)
        keys.append(BASE+OBJ+off)
    expected=bytearray(d)
    for i in active:
        put(expected,slot(i)+0x578,1);put(expected,slot(i+3)+0x578,1)
    for k in fields:put(expected,OBJ+k,0)
    return bytes(d),dict(ecx=BASE+OBJ),bytes(expected),0,keys,'retired_'+str(len(active))
def init(c):
    c.v.hook_del(c.hook);c.escapes=[];c.trace=[]
    c.v.mem_write(c.addr[0x5d19bc],word(BASE+POOL))
    def stores(v,k,p,n,value,ctx):
        if STACK-65536<=p and p+n<=STACK:return
        if BASE<=p and p+n<=BASE+c.valid:return
        c.escapes.append((hex(p),n))
    def calls(v,p,n,key):
        if key==BOX:
            sp=v.reg_read(SP)
            c.trace.append(tuple(v.reg_read(X0+i)&MASK for i in range(4))+struct.unpack('<4I',c.read(sp+4,16)))
        else:c.trace.append(v.reg_read(CX))
    c.v.hook_add(UC_HOOK_MEM_WRITE,stores)
    for k in (BOX,0x4cb3d0):
        target=c.addr[k];c.v.hook_add(UC_HOOK_CODE,calls,k,begin=target,end=target)
import polygon_probe as polygons
def run(seed,n,extra=False):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():init(c)
    for h,row in ({hex(BASIC):dict(length=100)}if extra else plan['procedures']).items():
        a=int(h,16)
        if h in ADDITIONS or h in NEW_ROOTS or h in CONTACT or h in BEAM_ROOTS or a in polygons.ROOTS:continue
        r=keyed(seed,h);src=r.randbytes(SIZE)
        digest=hashlib.sha256();scores={m:hashlib.sha256()for m in cpus};bad=0;paths=Counter()
        hooks={};lens={}
        for m,c in cpus.items():
            p=c.addr[a];lens[m]=row['length']if m=='R'else c.img.procs[p][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+lens[m]-1)
        for j in range(n):
            before,params,after,ans,events,kind=(release if a in END else shape)(r,j,a,src)
            paths.update([kind]);expected=after+word(ans)+repr(events).encode();digest.update(expected)
            for m,c in cpus.items():
                c.write(BASE,before);c.valid=len(before);c.trace.clear()
                value=c.call(a,**params,clobber=j,limit=100000)
                if a==BOX:value&=255
                final=c.read(BASE,len(before))
                observed=final+word(value)+repr(c.trace).encode();scores[m].update(observed)
                if observed!=expected or c.escapes:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,kind=kind,returns=[ans,value],offset=mismatch(after,final),events=events[:3],trace=c.trace[:3],outside=c.escapes[:3]))
                    c.escapes.clear()
        seen={}
        for m,c in cpus.items():
            c.v.hook_del(hooks[m]);seen[m]=c.seen(a,lens[m])
        obs[h]=dict(cases=n,models=[],paths=paths,failures=bad,expected=digest.hexdigest(),hashes={m:s.hexdigest()for m,s in scores.items()},
           blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(observations=obs,differences=errors,summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(x['failures']for x in obs.values())))

ADDITIONS=['0x41ca40', '0x41cb00', '0x42e500', '0x4d18b0', '0x4e7870']
def joint(seed,n,steps):
    base=run(seed,n);added=polygons.run(seed,steps)
    rows=base['observations']|added['observations']
    totals={k:base['summary'][k]+added['summary'][k]for k in ('cases','roots','invocations','failures')}
    check(len(rows)==18 and len(rows)==totals['roots']and rows.keys()==load('plan')['procedures'].keys()-set(ADDITIONS)-BEAM_ROOTS-CONTACT-NEW_ROOTS,'incomplete group')
    return dict(observations=rows,differences=base['differences']|added['differences'],summary=totals,parts=[base['summary'],added['summary']])

import wk_rotation_probe as beam
BEAM_ROOTS=set(['0x4d5db0', '0x52bbf0'])
def prior_rotation(seed,*params):
    old=joint(seed,*params[:-1])
    new=beam.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==BEAM_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-set(ADDITIONS)-CONTACT-NEW_ROOTS,'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])

import wk_polycontact_probe as contact
CONTACT={hex(h)for h in contact.ROOTS}
def complete(seed,n,steps,rotation,shapes):
    old=prior_rotation(seed,n,steps,rotation)
    fresh=contact.direct(seed,shapes)
    a=old['observations'];b=fresh['observations']
    check(set(b)==CONTACT and not a.keys()&b.keys()and set(a)|set(b)==set(load('plan')['procedures'])-set(ADDITIONS)-NEW_ROOTS,'contact roots')
    # The earlier runner registered its block hook after other roots had already
    # executed the containment routine. Preserve this reading and replay its
    # exact inputs with observers active from the first translated block.
    key=hex(contact.INSIDE)
    instrumented=contact.containment(seed,steps)
    historical=a[key]
    check(set(historical)==set(instrumented) and
          all(historical[k]==instrumented[k]for k in historical if k not in ('blocks','same_observed_blocks')),
          'independent containment replay changed any observable')
    check(all(e['covered']==e['body']==541 for e in instrumented['blocks'].values()) and
          instrumented['same_observed_blocks'],'containment path discrepancy')
    counts={k:old['summary'][k]+fresh['summary'][k] for k in ('roots','cases','invocations','failures')}
    return dict(observations=a|b|{key:instrumented},summary=counts,differences=old['differences']|fresh['differences'],
                prior={k:v for k,v in old.items()if k not in ('observations','differences')},
                prior_containment=historical,additional_path_calls=steps*3,added=fresh['summary'])

import wk_contacts_probe as fresh
NEW_ROOTS=set(['0x417a60', '0x419620', '0x41a830', '0x41a8a0', '0x41e180', '0x423970', '0x4d2c30', '0x4d3c50', '0x4d4020'])
def together(seed,*params):
    old=complete(seed,*params[:-1])
    new=fresh.direct(seed,params[-1])
    a,b=old['observations'],new['observations']
    check(set(b)==NEW_ROOTS and not a.keys()&b.keys() and set(a)|set(b)==set(load('plan')['procedures'])-set(ADDITIONS),'unaccounted procedure')
    counts=dict(old['summary'])
    for k in ('cases','invocations','roots','failures'):counts[k]+=new['summary'][k]
    return dict(observations=a|b,summary=counts,differences=old['differences']|new['differences'],
                prior={k:v for k,v in old.items() if k not in ('observations','differences')},added=new['summary'])
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
