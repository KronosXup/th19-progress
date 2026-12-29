"""Item ownership, lookup, nearest selection and layer callbacks.
The renderer stops at layer choice and object submission. All prior list and projection code runs."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
RETURN=0x5208e0
LOW=0x520ad0
HIGH=0x520b00
NEAR=0x521b70
ROOTS={RETURN,LOW,HIGH,NEAR}
SUBMIT=0x520b70
LAYER=0x4cc030
DRAW=0x4c50f0
RELEASE=0x4cb3d0
MARK=0x4cb710
LOOKUP=0x4cb8b0
ANM=0x5d19bc
PAUSE=0x5d1a54
B=DATA+0x100
L=0xb000
MAN=B+0x6000
SLOTS=[B+0x100+0xcf0*i for i in range(6)]
X=B+0x9b00
STATE=B+0x9d00
BOX=DATA+0x16000
H=BOX+0xff858
META=0xc0
def slot(j):return MAN+0x754+0x64c*j
def get_at(buf,p):return get(buf,p-B)
def put_at(buf,p,*values):
    for i,v in enumerate(values):put(buf,p-B+4*i,v)
def f(x):return single(fbits(x))
def build(r,j,a):
    buf=bytearray(r.randbytes(L));meta=bytearray(r.randbytes(META))
    flags=[0,4,1,8,0x800,0xffffffff,0x10][j%7];pause=0 if j%4==0 else STATE
    put_at(buf,STATE+0x140,flags)
    active=j%5+1 if a==RETURN else j%6
    entries=r.sample(SLOTS[:5],active)
    put(meta,4,entries[0]if entries else 0);put(meta,16,entries[-1]if entries else H)
    put(meta,36,j%4);put(meta,0xa8,j%2)
    for k in range(4):put(meta,20+4*k,r.choice(entries+[0,0,0]))
    for k,item in enumerate(entries):
        put_at(buf,item,item,entries[k+1]if k+1<len(entries)else 0,entries[k-1]if k else H,H)
        put_at(buf,item+0xcc8,r.choice([0,1,2,5]));put_at(buf,item+0xcd8,r.choice([0,0,-1,1]))
        buf[item-B+0x4c8]=r.choice([0,1,1,1]);buf[item-B+0xafc]=r.choice([0,1,1])
        for p in [0x48,0x67c]:put_at(buf,item+p,fbits(r.choice([-8.,-9.,-30.,-7.,0.,24.,30.,r.uniform(-64,64)])))
        for p in [0xc80,0xc84,0xc88]:put_at(buf,item+p,fbits(r.uniform(-240.,240.)))
    for p in [0,4,8]:put_at(buf,X+p,fbits(r.uniform(-210.,210.)))
    radius=fbits(r.choice([0.,20.,150.,400.,-30.,r.uniform(-240.,240.)]))
    if entries and j%9==1:
        radius=fbits(10.)
        put_at(buf,X,0,0)
        for i,t in enumerate(entries):
            put_at(buf,t+0xc80,fbits(10. if i!=2 else 9.),0);put_at(buf,t+0xcc8,1)
    if a==RETURN:
        item=entries[j%active];home=40 if j%2 else 80
        spare=SLOTS[-1] if j%3 else 0
        put(meta,home+4,spare);put(meta,home+16,spare or H+home)
        put_at(buf,item+16,H+home)
        if spare:put_at(buf,spare,spare,0,H+home,H+home)
        addr=slot(2);live=0x77440002
        handle=[0,live,live^0x40000,live][j%4]
        put_at(buf,item+0xc7c,handle)
        put_at(buf,addr+0x4d8,live);buf[addr-B+0x644]=int(j%7!=0)
        children=[addr,slot(3),slot(4)]
        for t,q in enumerate(children):
            link=slot(3+t)+0x50c if t+1<len(children)else 0
            put_at(buf,q+0x540,link)
            if link:put_at(buf,link,children[t+1],0)
        if j%13==0:put_at(buf,item+12,0)
    out=buf.copy();after=meta.copy();ev=[];tags=[];ret=None
    if a==RETURN:
        params=dict(ecx=item)
        put_at(out,item+0xcc8,0);put_at(out,item+0xc7c,0)
        valid=handle==live and buf[addr-B+0x644]
        if valid:
            for t in children:put_at(out,t+0x578,1)
        tags.append('tree'if valid else 'stale_or_empty')
        nxt=get_at(buf,item+4);prev=get_at(buf,item+8)
        if get_at(buf,item+12)and get(meta,16)==item:put(after,16,prev)
        if nxt:put_at(out,nxt+8,prev)
        if prev==H:put(after,4,nxt)
        elif prev:put_at(out,prev+4,nxt)
        put_at(out,item+4,spare,H+home,0)
        if spare:put_at(out,spare+8,item)
        put(after,home+4,item);put(after,home+12,H+home)
        if not spare:put(after,home+16,item)
        tags.append('nonempty_destination' if spare else 'empty_destination')
    else:
        if a==NEAR:params=dict(ecx=BOX,args=(X,),fp=(0,0,radius));ret=0
        else:params=dict(args=(BOX,),pop=0);ret=1
        if a!=NEAR and pause and flags&4:tags.append('paused')
        else:
            if a!=NEAR:ev.append(('layer',12 if a==HIGH else 6,j%2))
            depth=get(meta,36)
            if get(meta,20+4*depth):
                if depth==3:tags.append('depth_cap')
                depth=min(depth+1,3)
            put(after,36,depth)
            best=f(single(radius)*single(radius))
            for i,p in enumerate(entries):
                live=get_at(out,p+0xcc8)
                if a==NEAR:
                    dx=f(single(get_at(buf,p+0xc80))-single(get_at(buf,X)))
                    dy=f(single(get_at(buf,p+0xc84))-single(get_at(buf,X+4)))
                    d=f(f(dx*dx)+f(dy*dy))
                    if live and d<best:best=d;ret=p
                elif a==HIGH and live and out[p+0x4c8-B] and signed(get_at(out,p+0xcd8))<=0:
                    q=p-B;raw=buf[q+0xc80:q+0xc8c]
                    for k in [0x628,0xc5c]:out[q+k:q+k+12]=raw
                    pending=entries[i+2]if i+2<len(entries)else 0
                    if single(get_at(buf,p+0x48))>=-8.:
                        ev.append(('draw',p+0x14,depth,pending,sha(out[q:q+0xcf0])));put_at(out,p+0xcd0,0);tags.append('normal')
                    else:
                        if out[q+0xafc]:
                            fade=f(single(get_at(out,p+0x67c))+8.)
                            put_at(out,p+0x67c,fbits(8.))
                            out[q+0xaf7]=255 if fade>=32. else int(f(f(fade/32.)*255.))&255
                            ev.append(('draw',p+0x648,depth,pending,sha(out[q:q+0xcf0])));tags.append('alternate')
                        else:tags.append('alternate_absent')
                        put_at(out,p+0xcd0,1)
            put(after,20+4*depth,0);put(after,36,max(depth-1,0))
            if a==NEAR:tags.append('found' if ret else 'miss')
    return buf,meta,pause,params,out,after,ev,ret,tags
def setup(c):
    v=c.v;v.mem_map(H&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(c.addr[ANM],word(MAN));c.log=[];c.outside=[]
    def guard(vm,k,p,n,value,_):
        if any(b<=p and p+n<=b+length for b,length in [(B,L),(H,META),(STACK-65536,65536)]):return
        c.outside.append((hex(p),n))
    def stop(vm,p,n,k):
        sp=vm.reg_read(SP)
        check(vm.reg_read(CX)==MAN,'invalid draw context')
        if k==LAYER:
            c.log.append(('layer',*struct.unpack('<II',c.read(sp+4,8))));args=2
        else:
            target=get(c.read(sp+4,4));args=1
            parent=next((q for q in SLOTS if target-q in (0x14,0x648)),None)
            check(parent is not None,'foreign item')
            depth=get(c.read(H+36,4));check(depth<4,'cursor outside list')
            c.log.append(('draw',target,depth,get(c.read(H+20+4*depth,4)),sha(c.read(parent,0xcf0))))
        vm.reg_write(CX,0x44110908);vm.reg_write(AX,0);vm.reg_write(DX,0x77665544)
        vm.reg_write(SP,sp+4+args*4);vm.reg_write(IP,get(c.read(sp,4)))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    for k in [DRAW,LAYER]:
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,stop,k,begin=p,end=p)
def encode(mem,meta,events,result):return bytes(mem)+bytes(meta)+repr((events,result)).encode()
def run(seed,n):
    plan,cpus=start();obs={};diff={};total=0
    for c in cpus.values():setup(c)
    for a in sorted(ROOTS):
        h=hex(a);r=keyed(seed,h);row=plan['procedures'][h];count=Counter();fails=0
        sums={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256()
        for j in range(n):
            buf,meta,pause,params,out,after,events,ret,tags=build(r,j,a)
            edge=r.randbytes(16);expected=encode(out,after,events,ret);ref.update(expected)
            count.update(tags);total+=1
            for m,c in cpus.items():
                c.log.clear();c.outside.clear()
                c.write(B-16,edge+buf+edge);c.v.mem_write(H-16,edge+meta+edge);c.v.mem_write(c.addr[PAUSE],word(pause))
                val=c.call(a,**params,clobber=j,limit=120000)
                actual=encode(c.read(B,L),c.read(H,META),c.log,val if ret is not None else None)
                check(c.read(B-16,16)==edge==c.read(B+L,16)and c.read(H-16,16)==edge==c.read(H+META,16),'item region overflow')
                sums[m].update(actual)
                if actual!=expected or c.outside:
                    at=mismatch(actual,expected);fails+=1
                    diff.setdefault(h,{}).setdefault(m,dict(case=j,first=at,outside=c.outside[:3],events=[events[:3],c.log[:3]],result=[ret,val],near=[expected[at:at+12].hex(),actual[at:at+12].hex()]if at is not None else None))
        seen={}
        for m,c in cpus.items():
            def size(p):
                if m!='R':return c.img.procs[c.addr[p]][0][1]
                if p in (LAYER,DRAW):return 1387 if p==LAYER else 3530
                if p==SUBMIT:return 448
                if p in (RELEASE,MARK,LOOKUP):return plan['anchors'][hex(p)]['body']
                return plan['procedures'][hex(p)]['length']
            deps=[RELEASE,MARK,LOOKUP]if a==RETURN else[SUBMIT,LAYER,DRAW]if a in (LOW,HIGH)else[]
            for p in set(deps)&{LAYER,DRAW}:check(not any(c.addr[p]<t<c.addr[p]+size(p) for t,w in c.blocks),'unexpected graphics path')
            seen[m]=c.seen(a,size(a),[(x,size(x))for x in deps])
        obs[h]=dict(cases=n,failures=fails,models=row['details'].get('models',[]),expected=ref.hexdigest(),hashes={m:s.hexdigest()for m,s in sums.items()},paths=count,blocks=seen,same_observed_blocks=seen['R']==seen['A']==seen['B'])
    return dict(summary=dict(roots=len(obs),invocations=sum(c.calls for c in cpus.values()),cases=total,failures=sum(v['failures']for v in obs.values())),observations=obs,differences=diff)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
