"""Run two complete rendering callbacks in independent CPUs with the
preexisting isolated device model. Invoke release and signal callbacks both
directly and through the retail entry points; dispatchers are not imitated.
No callback or game method is intercepted."""
import sys
sys.path[:0]=['/judge','/libpy']
from materials_probe import *
import materials_probe as M
TRAIL=DATA+0x2100
PARENTS=DATA+0x5200
MAG,OFFSETS=0x62eeb0,0x62ce48
PROJECT,COMPOSE,POLYLINE=0x404050,0x404230,0x4c3f40
SIN,COS=0x404450,0x404420
DISPATCH,RETIRE,PURGE,SIGNAL=0x4c50f0,0x4cbbd0,0x4d05a0,0x403fa0
TYPES=((64,3,3,0x4daf00,0x4dafb0,0x4dafc0,'_long_trail_handlers'),
       (20,7,4,0x4dc440,0x4dc4f0,0x4dc500,'_short_trail_handlers'))
WINDOW=80*20
FIRST=COLORED-WINDOW
FREES=ANM+0x64c076c
SLOT=ANM+0x754
GROUP=ANM+0x714
WIDTH=0x634
def configure(c):
    c.frames=[];c.info={};c.trail={}
    c.v.mem_map(FIRST&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    def consumed(v,p,n,_):
        sp=v.reg_read(SP);args=struct.unpack('<5I',c.read(sp+4,20))
        if args[1]==3:
            check(args[0]==DEV and args[3]==c.trail['cursor']and args[4]==20 and args[2]+1==c.trail['n'],'polyline device contract')
            c.frames.append(('vertices',args[2]+1,sha(c.read(args[3],20*(args[2]+1)))))
    pos=PORT+83*8;c.v.hook_add(UC_HOOK_CODE,consumed,begin=pos,end=pos)
    M.setup(c)
    def visit(v,pc,n,a):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        def arg(i):return get(c.read(sp+4*i,4))
        if a==POLYLINE:
            check(STACK-65536<=arg(2)<=STACK-12,'projection result not on calling frame')
            note=(a,arg(1),c.read(arg(2),12).hex(),arg(3),arg(4))
        elif a==BLEND:note=(a,cx,arg(1))
        elif a in (SIN,COS):note=(a,v.reg_read(X0)&MASK)
        elif a in (PROJECT,COMPOSE):note=(a,cx,c.read(arg(1),12).hex()if a==PROJECT else '')
        elif a in (0x4dafc0,0x4dc500):note=(a,arg(1),arg(2))
        else:note=(a,arg(1))
        c.frames.append(note)
    for a in (PROJECT,COMPOSE,BLEND,POLYLINE,SIN,COS,*[a for t in TYPES for a in t[3:6]]):
        p=c.addr[a];c.v.hook_add(UC_HOOK_CODE,visit,a,begin=p,end=p)
    for width,draw,aux,main,release,notify,profile in TYPES:
        if c.mode=='R':slots=(0x596470+4*draw,0x596498+4*aux,0x596420+4*aux)
        else:
            base=c.img.symbols[profile]
            slots=tuple(base+4*i for i in range(3))
        for off,h in zip(slots,(main,release,notify)):
            check(off in c.img.reloc and get(c.read(off,4))==c.addr[h],'different callback identity '+hex(h))
    if c.mode=='R':
        for a in (DISPATCH,RETIRE,PURGE,SIGNAL):c.addr[a]=a
    return c
def make(seed,j,kind):
    width,draw,aux,main,release,notify,_=kind
    r=keyed(seed,'trails/%x/%d'%(main,j))
    state,q=M.new(r,j,BLEND);b=bytearray(state[0]);o=ITEM-DATA
    b[o+0x4b4]=0
    put(b,o+0x570,TRAIL);put(b,o+0x5fc,draw);put(b,o+0x600,aux);put(b,o+0x604,aux)
    depth=(j//4)%4;parents=bytearray(r.randbytes(WIDTH*3))
    for k in range(1+depth):
        data,pos=(b,o)if not k else(parents,(k-1)*WIDTH)
        for off in (0x30,0x34,0x38,0x614,0x618,0x61c,0x4a0,0x4a4,0x4a8):
            put(data,pos+off,fbits(r.uniform(-200,200)))
        for off in (0x54,0x58):put(data,pos+off,fbits(r.choice([0.,-.5,1.,.625,1.25,2.])))
        put(data,pos+0x44,fbits(r.uniform(-6.29,6.29)))
        flags=((j+k)&1)*2|(((j+k)//2)&1)*0x40000
        if (j+2*k)%11==5:flags|=0x100
        put(data,pos+0x4bc,flags)
        data[pos+0x4cd]=(j//3+k)%3;data[pos+0x4ce]=(j+k*2)%7
        put(data,pos+0x564,PARENTS+k*WIDTH if k<depth else 0)
    n=[2,width,3,width-1,5,r.randint(2,width)][(j//4)%6]
    room=n+(0,1,2,8)[j%4];cursor=COLORED-20*room
    for k in range(width*2):put(b,TRAIL-DATA+4*k,fbits(r.uniform(-100.,100.)))
    put(b,TRAIL-DATA+width*12+8,n)
    mag=word(fbits((.5,1.,1.25,2.)[(j//5)%4]));offsets=struct.pack('<4i',*[r.randrange(-250,250)for _ in range(4)])
    q.update(n=n,cursor=cursor,submit=room>n+1,depth=depth)
    return (bytes(b),*state[1:5],word(cursor)+word(FIRST),state[6]),bytes(parents),mag,offsets,r.randbytes(WINDOW),q
def prime(c,t):
    state,parents,mag,offsets,window,q=t
    M.load_state(c,state);c.write(PARENTS,parents)
    c.v.mem_write(c.addr[MAG],mag);c.v.mem_write(c.addr[OFFSETS],offsets);c.v.mem_write(FIRST,window)
    c.allowed=[(ANM,1),(ANM+0xbc,8),(CACHE,20),(PENDING,4),(RING,12),(COLORED,4),(FIRST,WINDOW),(FLAG,4)]
    c.result=q['reply'];c.count=q['count'];c.trail=q
    c.frames.clear();c.writes.clear();c.events.clear();c.bad.clear()
def run_trail(c,j,t,kind,via=False):
    prime(c,t);width,_,_,main,release,notify,_=kind
    ret=c.call(DISPATCH if via else main,args=(ITEM,),pop=1 if via else 0,limit=100000,clobber=j)
    check(ret==(MASK if via else 0),'callback status')
    check(not c.bad and c.read(PARENTS,len(t[1]))==t[1],'unexpected writes '+str(c.bad[:3]))
    check(c.read(c.addr[MAG],4)==t[2]and c.read(c.addr[OFFSETS],16)==t[3],'changed globals')
    check(c.frames[:2]==[(main,ITEM),(BLEND,ANM,ITEM)]and c.frames[2][:2]==(PROJECT,ITEM),'wrong callback sequence')
    path=[v for v in c.frames if v[0]==POLYLINE];submitted=[v for v in c.frames if v[0]=='vertices']
    check(len(path)==1 and path[0][1]==t[-1]['n']and path[0][3:]==(TRAIL,TRAIL+8*width),'wrong line args')
    check(len(submitted)==int(t[-1]['submit']),'device draw branch')
    return M.current(c),c.read(FIRST,WINDOW),tuple(c.events),tuple(c.writes),tuple(c.frames)
def terminal(c,j,t,kind):
    prime(c,t);main,release,notify=kind[3:6];code=(0x7ffffffd+j*71111)&MASK
    check(c.call(release,args=(ITEM,),pop=0,clobber=j)==0,'release')
    check(c.call(notify,args=(ITEM,code),pop=0,clobber=j)==0,'signal')
    check(c.frames==[(release,ITEM),(notify,ITEM,code)]and not c.events and not c.writes and not c.bad,'terminal callback effects')
    return tuple(c.frames)
def original_routes(c,j,t,kind):
    check(c.mode=='R','retail only');aux=kind[2];release,notify=kind[4:6];code=(j*239+4)&MASK
    prime(c,t);c.allowed=[(ITEM+0x454,4)];c.call(SIGNAL,ITEM,args=(code,))
    check(c.frames==[(notify,ITEM,code)]and c.writes==[(ITEM+0x454,4,code)]and not c.bad,'retail notification')
    for root in (RETIRE,PURGE):
        c.frames.clear();c.writes.clear();c.bad.clear()
        c.allowed=[(ANM,0x1100),(FREES,20)]
        c.write(ANM,bytes(0x1100));c.v.mem_write(FREES,bytes(20))
        c.write(GROUP,word(SLOT+0x50c)*2);c.write(SLOT+0x508,word(GROUP)+word(SLOT))
        c.write(SLOT+0x4d8,word(0x10000)+word(0));c.write(SLOT+0x600,word(aux));c.write(SLOT+0x644,b'\1')
        if root==RETIRE:c.call(root,args=(SLOT,))
        else:c.call(root,GROUP)
        check(c.frames==[(release,SLOT)]and not c.bad and not c.events,'retail release '+str(c.bad[:2]))
        check(c.read(GROUP,8)==bytes(8)and c.read(SLOT+0x644,1)==b'\0'and get(c.read(FREES+4,4))==SLOT+0x634,'not released')
def run(seed,n):
    plan,cpus=start();stats=Counter();hashes={m:hashlib.sha256()for m in cpus};first={}
    for c in cpus.values():configure(c)
    for kind in TYPES:
        for j in range(n):
            t=make(seed,j,kind);h=hex(kind[3]);old=None
            for m,c in cpus.items():
                result=run_trail(c,j,t,kind)
                tails=terminal(c,j,t,kind)
                if j%7==3:
                    replay=run_trail(c,j+999,t,kind)
                    check(replay==result,'rollback drift')
                if m=='R':
                    old=result,tails
                    stats[h+'_submit']+=int(t[-1]['submit']);stats[h+'_reject']+=int(not t[-1]['submit'])
                    stats[h+'_sine']+=sum(a[0]==SIN for a in result[-1])
                    stats[h+'_parents']+=sum(a[0]==COMPOSE for a in result[-1])
                    if j%5==0:
                        check(run_trail(c,j,t,kind,True)==result,'retail dispatch')
                        original_routes(c,j,t,kind);stats[h+'_from_callers']+=1;stats[h+'_dispatch_submit']+=int(t[-1]['submit'])
                if old!=(result,tails):
                    z=next((k for k,(u,v) in enumerate(zip(old[0],result))if u!=v),5)
                    stats[m+'_delta']+=1;first.setdefault(m,dict(entry=h,case=j,component=z))
                hashes[m].update(repr((result,tails)).encode())
            stats['cases']+=1;stats['rollbacks']+=int(j%7==3)
    coverage={}
    for m,c in cpus.items():
        coverage[m]={}
        for a in [a for t in TYPES for a in t[3:6]]+[PROJECT,COMPOSE,BLEND,POLYLINE]:
            row=plan['procedures'].get(hex(a));p=c.addr[a]
            length=(row['length']if row else 3)if m=='R'else c.img.procs[p][0][1]
            actual={off for x,nbytes in c.blocks if p<=x<p+length for off in range(x-p,x-p+nbytes)}
            check(all(0<=i<length for i in actual),'block extent')
            coverage[m][hex(a)]=dict(covered=len(actual),body=length)
    return dict(summary=dict(cases=2*n,invocations=sum(c.calls for c in cpus.values()),failures=len(first)),counts=stats,hashes={m:h.hexdigest()for m,h in hashes.items()},coverage=coverage,differences=first,credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
