"""Real removal of sprite and optional actor, with separate owners, queue cursors, heap tickets,
and animation trees. Only OS synchronization and the original CRT free call are supplied."""
import sys
sys.path[:0]=['/judge','/libpy']
from feedback_probe import *
DROP,SPRITE=0x51b3d0,0x51c7f0
LINK,RETIRE,DISPOSE,RECURSE=0x520240,0x520320,0x4cb3d0,0x4cb710
FREE,CRT,ENTER,LEAVE=0x4633ed,0x47a4db,0x46230c,0x46231d
SIDES=0x5d1a60
BASE=DATA+0x9000;SELF=BASE+0x20;OWNER=BASE+0x140;LEFT=BASE+0x180;RIGHT=BASE+0x1c0
POOLS=(DATA+0x10000,DATA+0x20000);ACTORS=DATA+0x30000
def node(s,k):return ACTORS+s*0x800+k*0x100
def setup_retire(c,a):
    setup(c)
    c.mutex[c.addr[ALLOC_LOCK]]=2
    protect(c,c.addr[ALLOC_LOCK],48);protect(c,c.addr[SIDES],120)
    check(c.addr[0x5d1a90]==c.addr[SIDES]+48 and c.addr[0x5d1acc]==c.addr[SIDES]+108,'incorrect pool fields')
    c.regions.extend([(BASE,0x240),(c.addr[SIDES],120),(POOLS[0]+0x6410,0x50),(POOLS[1]+0x6410,0x50),(ACTORS,0x1000),(c.addr[ALLOC_LOCK],48)])
    c.tickets=None if c.mode=='R'else c.img.symbols['_sprite_ownership']
    if c.tickets:protect(c,c.tickets,24);c.regions.append((c.tickets,24))
    c.writes=[];c.freed=[]
    def collect(v,p,n,k):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if k==DISPOSE:c.callsites.append(('dispose',cx,get(c.read(cx,4))))
        if k==RECURSE:c.callsites.append(('child',get(c.read(sp+4,4))))
        if k==LINK:c.callsites.append(('actor_lookup',cx,get(c.read(sp+4,4))))
        if k==RETIRE:c.callsites.append(('release',cx))
        if k in (FREE,CRT):
            record=get(c.read(sp+4,4))
            check(c.read(c.addr[ALLOC_LOCK]+40,8)==word(41)+word(c.depth+1),'free outside guard')
            if k==FREE:
                check(record in (SELF,c.focus)and record not in c.freed,'wrong free identity')
                c.callsites.append(('free',record));c.freed.append(record)
            else:
                check(c.mode=='R'and c.freed[-1]==record,'CRT boundary')
                ret=get(c.read(sp,4));check(c.img.code(ret),'nonlocal return')
                v.reg_write(AX,0);v.reg_write(SP,sp+4);v.reg_write(IP,ret)
    def track(v,op,p,n,value,arg):
        if STACK-65536<=p and p+n<=STACK:return
        if c.addr[ALLOC_LOCK]<=p<c.addr[ALLOC_LOCK]+48:return
        if c.tickets and c.tickets<=p<c.tickets+24:return
        c.writes.append((p,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,track)
    for k in (DISPOSE,RECURSE,LINK,RETIRE,FREE,CRT):
        if k==CRT and c.mode!='R':continue
        p=c.addr[k];c.v.hook_add(UC_HOOK_CODE,collect,k,begin=p,end=p)
    k=a;p=c.addr[k]
    row=load('plan')['procedures'].get(hex(k))or load('plan')['anchors'][hex(k)]
    c.n=(row.get('length')or row['body']) if c.mode=='R' else c.img.procs[p][0][1]
    c.instructions=row.get('length') or row['body']
    span=row.get('span') or row['width']
    check(c.instructions<=c.n<=span and c.n==(c.instructions if c.mode=='R' else row['pdb']),'separate PDB boundaries')
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+span-1)
def make(seed,j,a):
    state,gl,kw,ret,info=seed_state(seed,j,CREATE);q=list(state)
    r=keyed(seed,'retire/'+hex(a)+'/'+str(j))
    side=j%2;style=(j//2)%8;depth=(j//16)%4;busy=(j//64)%2;recursive=j%5==2
    count=0 if style==2 else (1+j//3%4);chosen=(j//7)%max(1,count)
    token=((1<<(16+(j//4)%4)) if side else 0x200000)|(j%0xfff+1)
    if style==1:token=0
    hit=style>=4;dynamic=style>=6
    box=bytearray(r.randbytes(0x240));sides=bytearray(r.randbytes(120))
    pools=[bytearray(r.randbytes(0x50))for _ in POOLS];actors=bytearray(r.randbytes(0x1000))
    for s,base in enumerate(POOLS):
        put(sides,60*s+48,base if s or style!=0 else 0)
        def emit(k,off,val):put(actors,node(s,k)-ACTORS+off,val)
        for i in range(8):
            b=node(s,i);struct.pack_into('<5I',actors,b-ACTORS,0,b,0,0,0)
            emit(i,0xc4,SIDES+60*s);emit(i,0x90,0)
        total=count if s==side else 3
        for origin,active in [(0x6414,list(range(total))),(0x643c,list(range(5,5+(j//3+s)%3)))]:
            head=base+origin;edges=[node(s,k)+4 for k in active]
            struct.pack_into('<5I',pools[s],origin-0x6410,0,edges[0]if edges else 0,0,head if edges or origin==0x6414 else 0,edges[-1] if edges else head)
            for i,k in enumerate(active):
                emit(k,8,edges[i+1]if i+1<len(active)else 0)
                emit(k,12,edges[i-1]if i else head)
                emit(k,16,head if origin==0x6414 else 0)
                emit(k,0x90,0x81000000+k if origin==0x6414 else 0)
        for i in range(4):put(pools[s],24+4*i,node(s,i%max(1,total))+4 if busy or i!=depth else 0)
        put(pools[s],40,depth)
        if s!=side:emit(0,0x90,token)
    focus=node(side,chosen)
    if hit:
        put(actors,focus-ACTORS+0x90,token);put(actors,focus-ACTORS,token if dynamic else 0)
        put(actors,focus-ACTORS+0x14,get(actors,focus-ACTORS+0x14)|1)
    link=SELF+(0x40 if a==DROP else 0x50)
    sprite=SELF+(0x3c if a==DROP else 0x60)
    own=OWNER if j%3!=1 else 0;prev=LEFT if (j//2)%2 else OWNER if own else 0;succ=RIGHT if (j//4)%2 else 0
    struct.pack_into('<4I',box,link-BASE,SELF,succ,prev,own)
    if prev:put(box,prev-BASE+4,link)
    if succ:put(box,succ-BASE+8,link)
    if own:put(box,OWNER-BASE+16,succ or link)
    if a==SPRITE:put(box,SELF-BASE+0x64,token)
    ob=bytearray(state[0]);ob[0x714:0x754]=bytes(64)
    kind=(j//3)%5;handle=[0,0x87650005,0x87660005,0x2ffff,0x3ffff][kind]
    put(box,sprite-BASE,handle)
    group=(j//9)%4;h=0x714+(group//2)*32+8*(group%2)
    put(ob,h,ptr(4)+0x50c);put(ob,h+4,ptr(4)+0x50c)
    struct.pack_into('<4I',ob,mark(4)+0x50c,ptr(4),0,0,0)
    put(ob,mark(4)+0x4d8,0x2ffff)
    for i in range(6):
        put(ob,mark(i)+0x540,0);put(ob,mark(i)+0x578,0)
    target=5 if kind==1 else 4 if kind==3 else None
    children=(j//5)%4
    if target is not None:
        for idx in range(children):
            parent=target if not idx else idx-1
            put(ob,mark(parent)+0x540,ptr(idx)+0x52c)
            struct.pack_into('<4I',ob,mark(idx)+0x52c,ptr(idx),0,ptr(parent)+0x53c,0)
    q[0]=bytes(ob);guard=word(0x101)+word(0)+word(41)+bytes(28)+word(41)+word(1) if recursive else LOCK_INIT
    q.extend([bytes(box),bytes(sides),*map(bytes,pools),bytes(actors),guard])
    detail=dict(a=a,side=side,style=style,token=token,focus=focus,hit=hit,dynamic=dynamic,depth=depth,busy=busy,
                link=link,sprite=sprite,parent=target,children=children,handle=handle,j=j,group=group,recursive=recursive)
    return tuple(q),gl,detail
def adjust(buf,x,y):
    a=bytearray(buf)
    for i in range(16):
        p=i*0x100+0xc4
        check(get(a,p)==x+60*(i//8),'actor side mismatch')
        put(a,p,y+60*(i//8))
    return bytes(a)
def model(case):
    before,gl,z=case;out=list(map(bytearray,before))
    log=[];stats=Counter();frees=[]
    def loc(p):
        for addr,index in ((BASE,9),(POOLS[0]+0x6410,11),(POOLS[1]+0x6410,12),(ACTORS,13),(POOL,0)):
            if addr<=p<=addr+len(out[index])-4:return out[index],p-addr
        raise ValueError('not mutable data '+hex(p))
    def read(p):return get(*loc(p))
    def write(p,v):put(*loc(p),v)
    def unlink(link):
        right,left,owner=read(link+4),read(link+8),read(link+12)
        if owner and read(owner+16)==link:
            write(owner+16,left);stats['tail']+=1
        if right:write(right+8,left);stats['right_link']+=1
        if left:write(left+4,right);stats['left_link']+=1
        for off in (4,8,12):write(link+off,0)
    def free(ptr0):
        log.extend([('enter',2),('free',ptr0),('leave',2)])
        frees.append(ptr0)
    unlink(z['link']);h=z['handle'];log.extend([('dispose',z['sprite'],h),('lookup',POOL,h)])
    write(z['sprite'],0)
    if z['parent']is not None:
        write(ptr(z['parent'])+0x578,1)
        for idx in range(z['children']):
            write(ptr(idx)+0x578,1);log.append(('child',ptr(idx)))
        stats['indexed'if z['parent']==5 else 'linked_'+str(z['group'])]+=1
        stats['child_'+str(z['children'])]+=1
    else:stats['stale_or_empty']+=1
    if z['a']==SPRITE:
        if not z['style']:stats['no_pools']+=1
        else:
            token=z['token'];side=int(bool(token&0xf0000));pool=POOLS[side]
            log.append(('actor_lookup',pool,token))
            if token:
                d=z['depth'];nested=bool(read(pool+0x6428+4*d))
                if nested:d=min(3,d+1);stats['nested_scan']+=1
                stats['depth_'+str(d)]+=1
                write(pool+0x6428+4*d,0);write(pool+0x6438,max(0,d-1))
            else:stats['zero_actor']+=1
            if z['hit']:
                record=z['focus'];hook=record+4;log.append(('release',record));unlink(hook)
                if not z['dynamic']:
                    spare=pool+0x643c;front=read(spare+4)
                    if front:write(hook+4,front);write(front+8,hook)
                    write(spare+4,hook);write(hook+8,spare);write(spare+12,spare)
                    if read(spare+16)==spare:write(spare+16,hook)
                    stats['recycled']+=1
                write(record+0x14,read(record+0x14)&~1);write(record+0x90,0)
                if z['dynamic']:free(record);stats['actor_freed']+=1
            else:stats['missing_actor']+=1
            stats['actor_side_'+str(side)]+=1
    if z['recursive']:stats['recursive_guard']+=1
    free(SELF);stats['frees']+=len(frees)
    return tuple(map(bytes,out)),tuple(log),tuple(frees),stats
def execute(c,case):
    before,gl,z=case;c.depth=int(z['recursive']);c.focus=z['focus']
    q=list(before);q[13]=adjust(q[13],SIDES,c.addr[SIDES])
    extra=(struct.pack('<6I',SELF,1,0,c.focus,int(z['dynamic']),0),)if c.tickets else ()
    start_frame(c,tuple(q)+extra,gl)
    c.freed.clear();c.writes.clear();c.os.clear()
    c.call(z['a'],SELF,clobber=z['j'],limit=150000)
    check(not c.bad and not c.held and c.read(0,4)==word(MASK),'unexpected write or unbalanced lock')
    after=[c.read(p,n)for p,n in c.regions]
    if c.tickets:
        linked=int(c.focus in c.freed)
        check(after.pop()==struct.pack('<6I',SELF,0,1,c.focus,int(z['dynamic'])-linked,linked),'private ownership not balanced')
    else:
        os_calls=0 if c.depth else len(c.freed)
        check(c.os['AcquireSRWLockExclusive']==c.os['ReleaseSRWLockExclusive']==os_calls,'wrong locking')
    after[13]=adjust(after[13],c.addr[SIDES],SIDES)
    return tuple(after),tuple(c.callsites),tuple(c.freed),tuple(c.writes)
def digest(v):
    return hashlib.sha256(b''.join(v[0])+repr(v[1:]).encode()).digest()
def direct(seed,n):
    diffs={};observed={};total=0
    for a in (DROP,SPRITE):
        plan,cpu=start();h=hex(a);stats=Counter();dig={m:hashlib.sha256()for m in cpu};bad=0
        for c in cpu.values():setup_retire(c,a)
        for j in range(n):
            case=make(seed,j,a);want=model(case)
            for m,c in cpu.items():
                try:v=execute(c,case)
                except Exception as exc:raise ValueError((h,j,m,str(exc),c.callsites[-6:]))from exc
                if m=='R':
                    check(v[:3]==want[:3],'retail model '+str((h,j,reason(want[:3],v[:3]),want[1],v[1])))
                    stats.update(want[3]);ref=v
                if v!=ref:
                    bad+=1;d=diffs.setdefault(h,{}).setdefault(m,dict(n=0,case=j,why=reason(ref[:3],v[:3]),ref=ref[1],got=v[1]));d['n']+=1
                dig[m].update(digest(v))
        total+=bad;hashes={m:v.hexdigest()for m,v in dig.items()};blocks={m:c.seen(a,c.instructions)for m,c in cpu.items()}
        observed[h]=dict(cases=n,failures=bad,paths=stats,models=plan['procedures'][h]['details']['models'],hashes=hashes,expected=hashes['R'],blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=2,cases=n*2,invocations=n*6,failures=total),observations=observed,differences=diffs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
