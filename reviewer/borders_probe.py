"""Projectile edge selection, reflect, wrap and the live notice queue.
Only bounded numeric views of the entry metadata are mapped; no device service is called."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from collections import Counter
AT,ADD,POST,ANM,NOTICE,DESC=0x40d270,0x404320,0x4bb8d0,0x5d19bc,0x625440,0x5c4e0a
CROSS=0x4ef8e0
BOTTOM,TOP,RIGHT,LEFT=FACES=(0x4f0350,0x4f0480,0x4f05a0,0x4f0720)
ALL=(*FACES,CROSS)
SIZE=0x1088
N=0x22f4
P=DATA+0x300
OWNER=DATA+0x3000
FIELD=OWNER+0x100
BANK=DATA+0x3800
ITEM=DATA+0x4000
DIRECTORY=DATA+0x30000
MANAGER=0x7000000
BANKS=MANAGER+0x64c0780
FOUR=0xae8+80*4
SIX=0xae8+80*6
PI=single(0x40490fdb)
def f(t):return single(fbits(t))
def wrap(t):
    if t>PI:
        for i in range(34):
            t=f(t-2*PI)
            if t<=PI:break
    elif t<-PI:
        for i in range(34):
            t=f(t+2*PI)
            if t>=-PI:break
    return t
def setup(c,plan,delete=True):
    if delete:c.v.hook_del(c.hook)
    c.edge_events=[];c.strays=[];c.marks=[];c.edge_on=False
    v=c.v;meta=plan['anchors'][hex(DESC)]
    desc=b''.join(c.read(c.addr[DESC]+j*20,2)for j in range(90))
    check(sha(desc)==meta['field_sha256'],'duration table')
    c.duration=struct.unpack('<90h',desc)
    c.notice=c.addr[NOTICE];c.base=P
    for g,n in ((c.notice,N),(c.addr[ANM],4)):
        check(not c.img.code(g) and g>=c.img.code_end,'wrong mutable data')
        c.v.mem_protect(g&~4095,((g+n+4095)&~4095)-(g&~4095),UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(c.addr[ANM],word(MANAGER))
    v.mem_map(BANKS&~4095,8192,UC_PROT_READ)
    c.write(OWNER,word(FIELD))
    c.write(BANK+0x220,word(ITEM))
    def stores(v,k,p,n,x,_):
        if not c.edge_on or STACK-65536<=p and p+n<=STACK:return
        if c.base<=p and p+n<=c.base+SIZE:c.marks.append(('owner',p-c.base,n))
        elif c.notice<=p and p+n<=c.notice+N:c.marks.append(('notice',p-c.notice,n))
        else:c.strays.append((hex(p),n))
    def call(v,p,n,k):
        if not c.edge_on:return
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if k==AT:
            check(cx==c.base+0xae8,'wrong effects')
            c.edge_events.append((k,get(c.read(sp+4,4))))
        elif k==ADD:c.edge_events.append((k,v.reg_read(X0)&MASK,v.reg_read(X0+1)&MASK))
        else:
            check(cx==c.notice,'notice destination')
            c.edge_events.append((k,get(c.read(sp+4,4)),get(c.read(sp+8,4))))
    v.hook_add(UC_HOOK_MEM_WRITE,stores)
    for a in (AT,ADD,POST):
        k=c.addr[a];v.hook_add(UC_HOOK_CODE,call,a,begin=k,end=k)
def context(c,p,view):
    width,height,idx,entry,w,h=view;c.base=p
    c.write(FIELD+0x4c,word(fbits(width))+word(fbits(height)))
    c.v.mem_write(BANKS,bytes(256*4))
    c.v.mem_write(BANKS+idx*4,word(BANK))
    c.write(ITEM,bytes(0x58*8));c.write(ITEM+entry*0x58+0x48,word(fbits(h))+word(fbits(w)))
def emit(queue,idx,life):
    n=28
    for k in range(12):
        current=signed(get(queue,n))
        if current<0:
            put(queue,n,idx);put(queue,n+8,0);put(queue,n+4,1);put(queue,0x1a84+24*idx+4,life)
            return 'fresh'
        if current==idx:
            count=get(queue,n+4)
            if count<=59:
                put(queue,n+8+count*4,0);put(queue,n+4,count+1);return 'reuse'
            return 'saturated'
        n+=0x208
    return 'full'
def notice_input(r,j,idx):
    q=bytearray(r.randbytes(N))
    k=j%5
    for i in range(12):
        at=28+0x208*i
        put(q,at,(idx+1+i)%90);put(q,at+4,i)
    if k in (0,1):put(q,28+(0 if not k else 11)*0x208,MASK)
    if k in (2,3):
        p=28+0x208*((j//3)%12);put(q,p,idx);put(q,p+4,59 if k==2 else 60)
    return bytes(q)
def scene(r,a,j):
    b=bytearray(r.randbytes(SIZE+32))
    def set32(k,x):put(b,k+16,x)
    def real(k,x):set32(k,fbits(x))
    width,height=[(-1.,0.,7.,16.,150.,200.)[(j//13+shift)%6]for shift in (0,1)]
    idx=(0,1,255,r.randrange(256))[j%4];entry=(j//8)%8
    w,h=(4.,12.,32.,48.)[j%4],(2.,16.,32.,64.)[(j//4)%4]
    set32(0x1084,OWNER);set32(0x38,idx);set32(0x3c,entry)
    gate_w,gate_h=(32.,100.,296.)[j%3],(64.,220.,448.)[(j//3)%3]
    real(FOUR+0x1c,gate_w);real(FOUR+0x20,gate_h)
    sx=(width if width>0 else gate_w)/2;sy=(height if height>0 else gate_h)/2
    bound={BOTTOM:224.+sy,TOP:224.-sy,RIGHT:sx,LEFT:-sx}
    x,y=f(r.uniform(-300,300)),f(r.uniform(-115,660))
    if a in FACES:
        t=bound[a];off=(-2.,0.,2.,-.125,0.,.125,-1.,1.,.25,-.25)[j%10]
        if a in (BOTTOM,TOP):y=f(t+off)
        else:x=f(t+off)
        set32(FOUR+64,(get(b,16+FOUR+64)&~16)|(16 if (j//10)%2 else 0))
    else:
        k=j%16
        locations=((0.,0.),(0.,448.+h/2),(0.,-h/2),(148.+w/2,150.),(-148.-w/2,145.),
            (-155.,-32.),(300.,600.),(-320.,660.),(0.,448.+h/2-.125),(0.,-h/2+.125),
            (148.+w/2-.125,0.),(-148.-w/2+.125,120.),(220.,215.),(-292.,260.),(0.,-40.),(0.,526.))
        x,y=locations[k]
    real(0x650,x);real(0x654,y)
    theta=[0.,-0.,PI,-PI,2*PI,-2*PI,single(0x40490fdc),single(0xc0490fdc),210.,-210.,320.,-430.,r.uniform(-100,100)]
    real(0x670,theta[(j//2)%len(theta)])
    set32(SIX+60,(j//16)%16)
    set32(SIX+52,[-1,0,1,30][(j//3)%4])
    set32(SIX+56,[0,1,3,32][(j//7)%4])
    key=[0,42,89,46,1,3][(j//9)%6]
    set32(0x6bc,-1 if j%7==1 else key)
    view=(width,height,idx,entry,w,h)
    return bytes(b),notice_input(r,j,key),view
def expected(a,buf,q,view,times):
    after=bytearray(buf);queue=bytearray(q);seq=[];counts=Counter()
    def get32(k):return get(buf,k+16)
    def real(k):return single(get32(k))
    def store(k,x):put(after,k+16,fbits(x))
    x,y=real(0x650),real(0x654);width,height,idx,entry,w,h=view
    ret=0
    if a in FACES:
        vertical=a in (BOTTOM,TOP)
        size=height if vertical else width
        if size<=0.:
            seq.append((AT,4));size=real(FOUR+(32 if vertical else 28));counts['local']+=1
        else:counts['owner']+=1
        p=y if vertical else x
        limit=f((224. if vertical else 0.)+(size/2 if a in (BOTTOM,RIGHT)else -size/2))
        if p==limit:counts['equal']+=1
        if p>=limit if a in (BOTTOM,RIGHT)else p<limit:
            seq.append((AT,4));ret=1
            if get32(FOUR+64)&16:counts['no_change']+=1
            else:
                theta=-real(0x670)
                if not vertical:
                    theta=wrap(f(theta-PI));seq.append((ADD,fbits(theta),0))
                    theta=wrap(f(theta+0.))
                theta=wrap(theta);store(0x670,theta)
                center=448. if vertical else 0.
                extent=size if a in (BOTTOM,RIGHT)else -size
                store(0x654 if vertical else 0x650,f(center+extent)-p)
                counts['reflected']+=1
        else:counts['inside']+=1
    elif f(x+w/2)<=-148. or f(x-w/2)>=148. or f(y+h/2)<=0. or f(y-h/2)>=448.:
        for bit,test,coord,value in [(1,y<0.,0x654,y+f(h+448.)),(2,y>448.,0x654,y-f(h+448.)),
                (4,x<-148.,0x650,x+f(w+296.)),(8,x>148.,0x650,x-f(w+296.))]:
            seq.append((AT,6))
            if get32(SIX+60)&bit and test:
                counts['wrap_'+str(bit)]+=1;store(coord,value)
                seq.append((AT,6));new=signed(get32(SIX+52))+1;put(after,16+SIX+52,new)
                k=signed(get32(0x6bc))
                if k>=0:
                    check(k<90,'invalid notice id')
                    seq.append((POST,k,0));counts[emit(queue,k,times[k])]+=1
                else:counts['silent']+=1
                seq.extend([(AT,6),(AT,6)])
                if new>=signed(get32(SIX+56)):
                    ret=1;put(after,16+0x6a8,get32(0x6a8)^4096)
                    counts['last']+=1
                else:counts['continue']+=1
                break
        else:counts['outside']+=1
    else:counts['visible']+=1
    return (bytes(after),bytes(queue),ret,seq),counts
def observe(c,a,p,j):
    c.edge_events.clear();c.strays.clear();c.marks.clear();c.edge_on=True
    try:value=c.call(a,p,edx=0x11223344,clobber=j)
    finally:c.edge_on=False
    check(not c.strays and get(c.read(c.addr[ANM],4))==MANAGER,'other memory touched')
    return c.read(p-16,SIZE+32),c.read(c.notice,N),value,c.edge_events.copy()
def encode(t):
    raw,queue,value,seq=t
    return raw+queue+word(value)+repr(seq).encode()
def diff(a,b):
    return dict(object=mismatch(a[0],b[0]),queue=mismatch(a[1],b[1]),returned=(a[2],b[2]),calls=(a[3],b[3]))
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():setup(c,plan)
    for a in ALL:
        h=hex(a);r=keyed(seed,h);row=plan['procedures'][h];counts=Counter();bad=0;hooks={}
        source=hashlib.sha256();hs={m:hashlib.sha256()for m in cpus};writes={m:hashlib.sha256()for m in cpus}
        for m,c in cpus.items():
            pc=c.addr[a];extent=row['length'] if m=='R'else c.img.procs[pc][0][1]
            hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=pc,end=pc+extent-1),extent
        for j in range(n):
            p=P+16*r.randrange(32)
            b,q,v=scene(r,a,j)
            want,t=expected(a,b,q,v,cpus['R'].duration);counts.update(t);source.update(encode(want))
            for m,c in cpus.items():
                context(c,p,v);c.write(p-16,b);c.v.mem_write(c.notice,q)
                out=observe(c,a,p,j)
                hs[m].update(encode(out));writes[m].update(repr(c.marks).encode())
                if out!=want:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(index=j,**diff(want,out)))
        blocks={}
        for m,c in cpus.items():
            hook,length=hooks[m];c.v.hook_del(hook);blocks[m]=c.seen(a,length)
        obs[h]=dict(cases=n,failures=bad,expected=source.hexdigest(),hashes={m:v.hexdigest()for m,v in hs.items()},paths=counts,models=[],
            stores={m:v.hexdigest()for m,v in writes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(v['failures']for v in obs.values())),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
