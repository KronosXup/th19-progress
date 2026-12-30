"""Two lobe shapes in slot 7. Observe the oriented-box primitive before any callers execute."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
import wk_aura_seven_history as prior
ORIN=0x41ca40
RAN,BOX=prior.CROSS,prior.BOX
BASE,OBJ,POINT,SIZE=prior.BASE,prior.OBJ,prior.POINT,prior.SIZE
f=prior.f
def orin(r,j,src):
    data=bytearray(src[:0x200]);active=(0,3,-1,0,7,1,-3,0,1,2)[j%10]
    cx,cy=f(r.uniform(-130,130)),f(r.uniform(-80,400))
    radius=f(r.uniform(.25,72));sat=f(r.uniform(.1,24));reach=f(r.uniform(.001,18))
    sx,sy=f(r.uniform(-180,180)),f(r.uniform(-90,430))
    x,y=f(r.uniform(-220,220)),f(r.uniform(-120,380))
    k=(j//10)%13
    if k<10:
        cx=cy=0.;sx=40.;sy=20.;radius=12.;sat=7.;reach=3.
        x,y=[(0.,0.),(40.,20.),(50.,20.),(49.99,20.),(50.01,20.),(15.,0.),
             (0.,9.),(15.,9.),(12.,9.),(-200.,400.)][k]
        if k==1 and j%2:cx=sx;cy=sy
    for o,v in ((OBJ+0x18,cx),(OBJ+0x1c,cy),(OBJ+0x9c,radius),(OBJ+0xd8,sat),
                (OBJ+0xdc,sx),(OBJ+0xe0,sy),(POINT,x),(POINT+4,y)):put(data,o,fbits(v))
    put(data,OBJ+0xa0,active);ticks='inactive'if active==0 else'positive'if active>0 else'negative'
    if active and prior.point_test(x,y,sx,sy,sat,reach):
        code=-2;calls=[];label=ticks+'_satellite'
    else:
        values=(cx,cy,f(radius*2),radius,0.,x,y,reach)
        calls=[tuple(map(fbits,values))];code=int(prior.box_contact(*values))
        label=ticks+('_main'if code else'_miss')
    b=bytes(data)
    return b,dict(ecx=BASE+OBJ,args=(BASE+POINT,fbits(reach))),b,code&MASK,calls,label
def single(seed,a,n):
    plan,cpus=start();h=hex(a);r=keyed(seed,h);src=r.randbytes(SIZE)
    want=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};stats=Counter();issues={}
    for m,c in cpus.items():
        prior.init(c);p=c.addr[a]
        c.length=plan['procedures'][h]['length']if m=='R'else c.img.procs[p][0][1]
        c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.length-1)
    for j in range(n):
        b,params,after,ret,events,kind=orin(r,j,src)if a==ORIN else prior.shape(r,j,a,src)
        expected=after+word(ret)+repr(events).encode();want.update(expected);stats[kind]+=1
        for m,c in cpus.items():
            c.write(BASE,b);c.valid=len(b);c.trace.clear()
            answer=c.call(a,**params,clobber=j,limit=120000)
            if a==BOX:answer&=255
            got=c.read(BASE,len(b))+word(answer)+repr(c.trace).encode();hashes[m].update(got)
            if got!=expected or c.escapes:
                e=issues.setdefault(m,dict(index=j,kind=kind,returns=[signed(ret),signed(answer)],events=events,observed=c.trace[:3],count=0))
                e['count']+=1;c.escapes.clear()
    blocks={m:c.seen(a,c.length)for m,c in cpus.items()}
    if a==ORIN and n>=130:
        check(all(stats[k]for k in ('inactive_main','inactive_miss','positive_main','positive_miss','positive_satellite','negative_satellite')),'missing live circle state')
    data=dict(cases=n,models=[],paths=stats,failures=sum(v['count']for v in issues.values()),expected=want.hexdigest(),
              hashes={m:d.hexdigest()for m,d in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return data,issues
def measured(seed,n):
    d,e=single(seed,ORIN,n)
    return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=d['failures']),observations={hex(ORIN):d},differences={hex(ORIN):e}if e else {})
def observe_box(seed,n,early):
    q,errors=single(seed,BOX,n)
    check(not errors and q.keys()==early.keys()and all(q[k]==early[k]for k in q if k not in ('blocks','same_observed_blocks')),'box traces changed')
    check(q['blocks']['R']['covered']==493 and all(t['covered']==t['body']for t in q['blocks'].values()),'incomplete oriented box')
    return q
def run(seed,n):
    out=measured(seed,n)
    d,e=single(seed,BOX,n);out['observations'][hex(BOX)]=d
    if e:out['differences'][hex(BOX)]=e
    out['summary']=dict(roots=2,cases=n*2,invocations=n*6,failures=out['summary']['failures']+d['failures'])
    return out
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
