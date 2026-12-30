"""Exercise each real virtual table with both empty and populated game objects. No selector substitutions."""
import sys,math
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
ROOT=0x4fa3e0
TABLES=(0x5a8458,0x5a8444,0x5a8430)
RNG=0x5c6620;LOCK=0x62aef8
NEXT=0x402540
CALLS=(0x4f8f60,0x4f9530,0x4f8930,0x4f9810,0x4f8ea0,0x4f8d10,0x4f8c50,0x407490,0x407570,0x40cc20,NEXT)
HOST=0xc100080
FIRST=HOST+4
SECOND=FIRST+60*30000
FIELDS=HOST+0x36ee84
SIDE=DATA+0x100;PLAYER=DATA+0x200;STATS=DATA+0x2300
CHARGE=DATA+0x2500;SETTINGS=DATA+0x2600;ENEMY=DATA+0x3000
ITEM=DATA+0x11000;NODE=DATA+0x12000;NODES=DATA+0x12400
OS_BASE=0x3500000
LOCK_INIT=word(0x101)+bytes(36)+word(-1)+word(0)
def f(x):return single(fbits(x))
def mem32(c,a):return get(c.read(a,4))
def configure(c,plan):
    v=c.v;v.hook_del(c.hook)
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(0x24,word(41));v.mem_write(0,word(MASK))
    v.mem_map(HOST&~4095,0x380000,UC_PROT_READ|UC_PROT_WRITE)
    c.held=False;c.os=Counter();c.path=Counter();c.cover=set()
    for k,n in ((RNG,24),(LOCK,48)):
        p=c.addr[k]&~4095;end=(c.addr[k]+n+4095)&~4095
        check(p>=c.img.code_end,'state region')
        v.mem_protect(p,end-p,UC_PROT_READ|UC_PROT_WRITE)
    for table in TABLES:
        a=c.addr[table]
        for i,label in enumerate(plan['anchors'][hex(table)]['pointers']):
            check(mem32(c,a+4*i)==c.addr[int(label,16)]and a+4*i in c.img.reloc,'slot '+str(i))
    if c.mode=='R':
        names=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
        v.mem_map(OS_BASE,4096,UC_PROT_READ|UC_PROT_EXEC)
        def win(vm,p,n,kind):
            sp=vm.reg_read(SP);ret=mem32(c,sp);pop=0
            if kind==0:value=41
            else:
                check(mem32(c,sp+4)==LOCK+8 and c.held==(kind==2),'lock state')
                c.held=kind==1;pop=4;value=0
            c.os[names[kind]]+=1
            vm.reg_write(AX,value);vm.reg_write(SP,sp+4+pop);vm.reg_write(IP,ret)
        for i,entry in enumerate(names):
            pos,=[p for p,z in c.img.imports.items()if z==('kernel32.dll',entry)]
            v.mem_write(pos,word(OS_BASE+16*i))
            v.hook_add(UC_HOOK_CODE,win,i,begin=OS_BASE+16*i,end=OS_BASE+16*i)
    c.state=[(FIELDS,72),(FIRST,120),(SECOND,120),(SIDE,60),(STATS,0xc4),(ENEMY+0x6390,0x24),
             (NODES,40),(NODE,16),(c.addr[RNG],24),(c.addr[LOCK],48)]
    def visit(vm,p,n,k):
        c.path[hex(k)]+=1
        if k==NEXT:
            check(vm.reg_read(CX)==c.addr[RNG],'unexpected stream')
            c.events.append((k,mem32(c,c.addr[RNG]+4)))
        elif k in (0x407490,0x407570,0x40cc20):
            c.events.append((k,vm.reg_read(X0+1)&MASK,vm.reg_read(X0)&MASK if k==0x407490 else 0))
        else:
            check(vm.reg_read(CX)==HOST,'unrelated decision')
            c.events.append((k,vm.reg_read(X0+2)&MASK if k==0x4f8f60 else 0))
    for k in CALLS:
        p=c.addr[k];v.hook_add(UC_HOOK_CODE,visit,k,begin=p,end=p)
    def store(vm,kind,p,n,x,ctx):
        if STACK-65536<=p and p+n<=STACK or p==0 and n==4:return
        for i,(a,k)in enumerate(c.state):
            if a<=p and p+n<=a+k:
                # Lock implementation details are recorded separately from game state.
                if i!=9:c.writes.append((i,p-a,n,x&((1<<(8*n))-1)))
                return
        raise ValueError(('unexpected store',c.mode,hex(vm.reg_read(IP)),hex(p),n))
    v.hook_add(UC_HOOK_MEM_WRITE,store)
    def code(vm,p,n,q):
        c.cover.update(range(p-c.addr[ROOT],p-c.addr[ROOT]+n))
    v.hook_add(UC_HOOK_CODE,code,begin=c.addr[ROOT],end=c.addr[ROOT]+(3729 if c.mode=='R'else c.img.procs[c.addr[ROOT]][0][1])-1)


def fixture(seed,j):
    r=keyed(seed,'cpu choices '+str(j))
    typ=j%12
    x=f((-139.,-127.,-80.,0.,64.,81.,137.,r.uniform(-120,120))[(j//3)%8])
    y=f((24.,98.,130.,191.,320.,344.,395.,402.,423.,430.)[(j//5)%10])
    before=bytearray(72)
    head=int(typ in (3,4,5,6,7,8,10,11))
    enemies=int(typ in (2,6,7,9,11))
    keep=4 if typ in (7,9) else 0
    for i,v in enumerate([head,fbits(x),fbits(y),0,enemies,0,j%18,keep,j%3,j%51,0,2+(j%3),0,0,0,0,1,SIDE]):
        put(before,4*i,v)
    side=bytearray(60)
    for k,p in [(4,PLAYER),(12,NODES-0xff858),(24,CHARGE),(44,STATS),(52,SETTINGS)]:put(side,k,p)
    player=bytearray(0x20f4);put(player,0x20c8,fbits(1.25))
    for i,name in enumerate((512,256,362,181)):put(player,0x20e4+4*i,name)
    stats=bytearray(0xc4)
    for k,z in [(0x24,[0,1800,2300,-15,4000][j%5]),(0x2c,500),(0x30,1200),(0x34,2200)]:put(stats,k,z)
    charge=bytearray(0x98);put(charge,0x94,(100,850,2600)[(j//4)%3])
    settings=bytearray(60);put(settings,52,j%2);put(settings,56,(0,10,100)[(j//3)%3])
    def track(xx,yy,rad,flags,enemy):
        row=bytearray(120)
        for i,q in enumerate([xx,yy,0.,0.,0.,0.,18.,10.,rad,0.,.375,1.]):put(row,i*4,fbits(q))
        put(row,0x30,27);put(row,0x34,enemy);put(row,0x38,flags)
        return row
    off={3:0.,4:-6.,5:18.,6:-24.,7:-13.,8:-66.,10:27.,11:-10.}.get(typ,40.)
    first=track(f(x+off),f(y+(0 if typ!=10 else 2)),100. if typ==3 else 4.,0 if typ==5 else 5 if typ==10 else 1,0)
    second=track(f(x+r.choice([-110.,-10.,91.])),f(y-150.),16.,0,ENEMY)
    foe=bytearray(0x24);put(foe,16,(0x100000,0x180000,0)[j%3]);put(foe,28,0)
    item=bytearray(0x50);put(item,0,fbits(x+24.));put(item,4,fbits(y-31.));put(item,0x48,1)
    nodes=bytearray(40);put(nodes,4,NODE if typ==1 else 0)
    rng=struct.pack('<6I',0,r.randrange(1,0x7ffffffe),0,0xffff00,0xffffff,0)
    return [bytes(w)for w in (before,first,second,side,stats,foe,nodes,word(ITEM)+bytes(12),rng,LOCK_INIT)],[(PLAYER,player),(ITEM+0xc80,item),(CHARGE,charge),(SETTINGS,settings)]


def restore(c,state):
    for (p,n),d in zip(c.state,state,strict=True):
        check(n==len(d),'size '+hex(p));c.v.mem_write(p,bytes(d))


def install(c,table,fx):
    rows,extra=fx
    restore(c,rows)
    for p,b in extra:c.write(p,bytes(b))
    c.v.mem_write(HOST,word(c.addr[table]))


def operation(c,j):
    c.events=[];c.writes=[]
    slot=mem32(c,mem32(c,HOST)+4)
    check(slot==c.addr[ROOT],'wrong method')
    ret=c.call(ROOT,ecx=HOST,clobber=j,limit=3000000)
    state=tuple(c.read(p,n)for p,n in c.state)
    check(state[-1]==LOCK_INIT and not c.held and mem32(c,0)==MASK,'lock leak')
    return (ret,state,tuple(c.events),tuple(c.writes))


def diff(a,b):
    data={}
    if a[0]!=b[0]:data['return']=[a[0],b[0]]
    if a[1]!=b[1]:data['state']=[(i,mismatch(x,y))for i,(x,y)in enumerate(zip(a[1],b[1]))if x!=y]
    for k,n in [(2,'calls'),(3,'writes')]:
        if a[k]!=b[k]:
            l=min(len(a[k]),len(b[k]));i=next((j for j in range(l)if a[k][j]!=b[k][j]),l)
            data[n]=[len(a[k]),len(b[k]),i,a[k][i:i+1],b[k][i:i+1]]
    return data


def direct(seed,n):
    plan,cs=start();stats=Counter();errors={}
    for c in cs.values():configure(c,plan)
    hashes={m:hashlib.sha256()for m in cs}
    for j in range(n):
        fx=fixture(seed,j)
        for t in TABLES:
            for m,c in cs.items():
                install(c,t,fx)
                try:got=operation(c,j)
                except Exception as ex:raise ValueError((m,hex(t),j,str(ex),c.events[:8]))from ex
                hashes[m].update(repr(got).encode())
                if m=='R':
                    orig=got;stats['role_'+hex(t)]+=1
                    if got[0]==4:stats['blocked']+=1
                else:
                    d=diff(orig,got)
                    for k,v in d.items():
                        label=m+'_'+k
                        stats[label]+=1
                        errors.setdefault(label,dict(j=j,table=hex(t),data=v))
    return dict(summary=dict(cases=n*3,invocations=9*n,counts=stats,paths={m:len(c.cover)for m,c in cs.items()}),
      hashes={m:z.hexdigest()for m,z in hashes.items()},events={m:c.path for m,c in cs.items()},os=cs['R'].os,differences=errors,credit=0)


if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
