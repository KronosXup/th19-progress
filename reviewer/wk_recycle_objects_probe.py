"""Exercise active/inactive recycling, live/spare lists, five clocks and animation children.
The CPU executes the original and compiled routines independently with no substituted services."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
ROOT=0x4f4ee0;DISPOSE=0x4cb3d0;SEARCH=0x4cb8b0;TREE=0x4cb710;ANIM=0x5d19bc
BASE=DATA+0x1000;OBJ=BASE+0x80;AREA=0x1800
SIDE=BASE+0x1200;OTHER=BASE+0x1280;LEFT=BASE+0x1300;RIGHT=BASE+0x1340
FIRST=BASE+0x1380;LAST=BASE+0x13c0;VIEW=DATA+0x6000
POOL=DATA+0x9000;WIDTH=0x4800;FREE=VIEW+0x8156ac
TIMERS=(0x1048,0x105c,0xfd8,0xfec,0x1000)
def slot(n):return 0x754+0x64c*n
def actor(n):return POOL+slot(n)
def install(c):
    c.v.hook_del(c.hook)
    c.v.mem_map(FREE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(c.addr[ANIM],word(POOL))
    c.regions=[(BASE,AREA),(FREE-32,96),(POOL,WIDTH)]
    c.writes=[];c.callsites=[]
    def store(v,k,p,n,val,x0):
        if STACK-65536<=p and p+n<=STACK:return
        check(any(b<=p and p+n<=b+size for b,size in c.regions),'outside recycling buffers')
        c.writes.append((p,n,val&((1<<(8*n))-1)))
    def event(v,p,n,k):
        cx=v.reg_read(CX);sp=v.reg_read(SP)
        if k==DISPOSE:c.callsites.append(('dispose',cx,get(c.read(cx,4))))
        elif k==TREE:c.callsites.append(('child',get(c.read(sp+4,4))))
        elif k==SEARCH:c.callsites.append(('lookup',cx,get(c.read(sp+4,4))))
    c.v.hook_add(UC_HOOK_MEM_WRITE,store)
    for k in (DISPOSE,TREE,SEARCH):
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,event,k,begin=p,end=p)
    p=c.addr[ROOT];c.n=load('plan')['procedures'][hex(ROOT)]['length'] if c.mode=='R' else c.img.procs[p][0][1]
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
def fixture(seed,j,active=None):
    r=keyed(seed,'recycle/'+str(j));box=bytearray(r.randbytes(AREA));free=bytearray(r.randbytes(96));ob=bytearray(r.randbytes(WIDTH));stats=Counter()
    def write(p,x0):put(box,p-BASE,x0)
    active=(j%9!=0)if active is None else active
    write(OBJ+0x1044,r.choice((1,2,3,MASK))if active else 0)
    write(OBJ+0x1084,SIDE);write(SIDE,VIEW);write(OBJ,OBJ)
    control=OTHER if j%3 else 0;left=LEFT if j//2%2 else OTHER if control else 0;right=RIGHT if j//5%2 else 0
    write(OBJ+4,right);write(OBJ+8,left);write(OBJ+12,control)
    if left:write(left+4,OBJ)
    if right:write(right+8,OBJ)
    if control:write(OTHER+16,right or OBJ)
    occupied=j//3%3
    put(free,36,FIRST if occupied else 0);put(free,40,0);put(free,44,FREE if occupied else 0)
    put(free,48,LAST if occupied==2 else FIRST if occupied else FREE)
    if occupied:
        write(FIRST+8,FREE);write(FIRST+4,LAST if occupied==2 else 0)
        if occupied==2:write(LAST+8,FIRST);write(LAST+4,0)
    for i,t in enumerate(TIMERS):
        valid=(j>>i)&1
        write(OBJ+t+12,r.randrange(1,8));write(OBJ+t+16,(r.getrandbits(32)&~1)|valid)
    ob[0x714:0x754]=bytes(64)
    for k in range(9):
        p=slot(k);put(ob,p+0x4d8,0x720000+k);put(ob,p+0x540,0);put(ob,p+0x578,0);ob[p+0x644]=int(k!=8)
    bucket=(j//7)%4;head=0x714+(bucket//2)*32+8*(bucket%2)
    put(ob,head,actor(6)+0x50c);put(ob,head+4,actor(7)+0x50c)
    for k in [6,7]:
        struct.pack_into('<4I',ob,slot(k)+0x50c,actor(k),actor(7)+0x50c if k==6 else 0,actor(6)+0x50c if k==7 else 0,0)
        put(ob,slot(k)+0x4d8,0x2ffff+(k-6)*65536)
    token=(0,0x720005,0x730005,0x720008,0x2ffff,0x3ffff,0x4ffff)[j%7]
    write(OBJ+0x64c,token)
    root={0x720005:5,0x2ffff:6,0x3ffff:7}.get(token)
    nested=(j//4)%2;count=(j//2)%5
    if root is not None:
        for k in range(count):
            parent=root if not nested or not k else k-1
            child=actor(k)+0x52c;prev=actor(parent)+0x53c if nested or not k else actor(k-1)+0x52c
            put(ob,prev-POOL+4,child)
            struct.pack_into('<4I',ob,slot(k)+0x52c,actor(k),0,prev,0)
    state=bytes(box),bytes(free),bytes(ob)
    calls=[]
    if active:
        stats['active']+=1
        if control:
            stats['owned']+=1
            if get(box,control-BASE+16)==OBJ:write(control+16,left);stats['was_tail']+=1
        else:stats['detached']+=1
        if right:write(right+8,left);stats['successor']+=1
        if left:write(left+4,right);stats['predecessor']+=1
        write(OBJ+4,FIRST if occupied else 0);write(OBJ+8,FREE);write(OBJ+12,0)
        if occupied:write(FIRST+8,OBJ)
        else:put(free,48,OBJ)
        put(free,36,OBJ);put(free,44,FREE);stats['spare_'+str(occupied)]+=1
        write(OBJ+0x1044,0)
        for i,t in enumerate(TIMERS):
            flags=get(box,OBJ-BASE+t+16)
            if not flags&1:
                write(OBJ+t+12,0);write(OBJ+t+16,flags|1);stats['initialize_'+str(i)]+=1
            else:stats['keep_'+str(i)]+=1
            write(OBJ+t,MASK);write(OBJ+t+4,0);write(OBJ+t+8,0)
        write(OBJ+0x10,get(box,OBJ-BASE+0x10)&~0x341)
        for t in (0x1070,0x680,0x64c):write(OBJ+t,0)
        calls.extend([('dispose',OBJ+0x64c,token),('lookup',POOL,token)])
        if root is not None:
            stats['slot'if root==5 else 'linked_'+str(bucket)]+=1;put(ob,slot(root)+0x578,1)
            for k in range(count):
                put(ob,slot(k)+0x578,1);calls.append(('child',actor(k)))
            stats['tree_depth' if nested and count>1 else'flat']+=1
        else:stats['invalid']+=1
    else:stats['inactive']+=1
    return state,((bytes(box),bytes(free),bytes(ob)),tuple(calls)),stats,j
def execute(c,case):
    state,expect,stats,j=case
    for (p,n),buf in zip(c.regions,state):
        check(n==len(buf),'fixture size')
        c.v.mem_write(p,buf)
    c.callsites.clear();c.writes.clear()
    c.call(ROOT,OBJ,clobber=j,limit=60000)
    check(c.read(c.addr[ANIM],4)==word(POOL),'changed animation manager')
    return tuple(c.read(p,n)for p,n in c.regions),tuple(c.callsites),tuple(c.writes)
def digest(v):return hashlib.sha256(b''.join(v[0])+repr(v[1:]).encode()).digest()
def direct(seed,n):
    plan,cpu=start();h=hex(ROOT);paths=Counter();bad=0;diffs={};dig={m:hashlib.sha256()for m in cpu}
    for c in cpu.values():install(c)
    for j in range(n):
        case=fixture(seed,j)
        for m,c in cpu.items():
            v=execute(c,case)
            if m=='R':
                check(v[:2]==case[1],'retail mismatch '+str((j,[mismatch(x,y)for x,y in zip(case[1][0],v[0])],case[1][1],v[1])))
                if not case[2]['active']:check(not v[2],'inactive wrote state')
                ref=v;paths.update(case[2])
            if v!=ref:
                issue=diffs.setdefault(h,{}).setdefault(m,dict(n=0,first=j,location=[mismatch(q,t)for q,t in zip(ref[0],v[0])]))
                issue['n']+=1;bad+=1
            dig[m].update(digest(v))
    hashes={m:q.hexdigest()for m,q in dig.items()};blocks={m:c.seen(ROOT,c.n)for m,c in cpu.items()}
    obs=dict(cases=n,failures=bad,paths=paths,models=[],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],hashes=hashes,expected=hashes['R'])
    return dict(summary=dict(roots=1,cases=n,invocations=3*n,failures=bad),observations={h:obs},differences=diffs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
