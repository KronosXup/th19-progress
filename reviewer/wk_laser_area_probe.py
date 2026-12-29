"""Area-list iteration. Exercise the actual compiler ABI, including the two reserved
stack words, caller-clobbered registers, and mutation through the active cursor."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
import laser_probe as L
M,B,HEAD,VT,POS,SLOTS,LEN=L.M,L.B,L.HEAD,L.VT,L.POS,L.SLOTS,L.LEN
DIMS=POS+32;PORT=0x3500000
A,BETA,C,RECT=0x530180,0x530250,0x530320,0x5303f0
INDEX={A:15,BETA:16,C:13,RECT:11}
COUNT={A:6,BETA:7,C:6,RECT:5}
POP={A:4,BETA:5,C:4,RECT:4}
CLIENT={A:'_laser_contact15',BETA:'_laser_contact16',C:'_laser_contact13',RECT:'_laser_rectangle'}
u,put1,cur=L.u,L.put1,L.cursor
def setup(c,plan):
    c.v.hook_del(c.hook);c.sizes={};c.locations={}
    c.addr[RECT]=RECT
    if c.mode!='R':
        label,=[s for s in c.img.symbols if s.startswith('?rectangle@LaserController@@')]
        p=c.addr[RECT]=c.img.symbols[label]
        check(c.img.units[label]=='battle.obj' and c.img.procs[p][0][1]==206,'rectangle identity')
        for h,s in CLIENT.items():
            check(c.img.units[s]=='battle.obj'and c.img.symbols[s]in c.img.procs,'external customer')
    v=c.v;v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC);v.mem_write(PORT,bytes([204])*4096)
    def contact(v,p,n,h):
        sp=v.reg_read(SP);who=v.reg_read(CX)
        check(h==c.kind and who in SLOTS and len(c.events)<16,'unrelated callback')
        args=struct.unpack('<%dI'%COUNT[h],c.read(sp+4,4*COUNT[h]))
        c.events.append((INDEX[h],who,args,c.read(M+0x24,0x34).hex()))
        jump=c.commands['redirect'][who]
        if jump is not None:
            depth=get(c.read(M+0x34,4));check(depth<4,'cursor depth')
            c.write(M+0x24+4*depth,word(jump))
        v.reg_write(CX,0x17327739);v.reg_write(DX,0x26540932);v.reg_write(AX,c.commands['radii'][who]&MASK)
        for k in range(4):v.reg_write(X0+k,(0x7fc06781+k))
        v.reg_write(SP,sp+4+4*COUNT[h]);v.reg_write(IP,get(c.read(sp,4)))
    def guard(v,k,p,n,val,_):
        if STACK-65536<=p and p+n<=STACK:return
        check(M+0x24<=p and p+n<=M+0x38 or M+0x40<=p and p+n<=M+0x58,'unexpected list write '+hex(p))
        c.stores.append((p,n,val&((1<<(n*8))-1)))
    def block(v,p,n,h):
        rel=p-c.addr[h];check(0<=rel and rel+n<=c.sizes[h],'reference boundary')
        c.locations[h].add((rel,n))
    v.hook_add(UC_HOOK_MEM_WRITE,guard)
    for h,i in INDEX.items():
        target=PORT+i*16;p=c.addr[h]
        v.hook_add(UC_HOOK_CODE,contact,h,begin=target,end=target)
        c.sizes[h]=206 if h==RECT else plan['procedures'][hex(h)]['length']
        c.locations[h]=set()
        v.hook_add(UC_HOOK_BLOCK,block,h,begin=p,end=p+c.sizes[h]-1)
def sample(r,j):
    data,_,_,commands,*_=L.fixture(r,L.AREA,j,None)
    for h,i in INDEX.items():put1(data,VT+i*4,PORT+i*16)
    for obj in SLOTS:
        put1(data,obj+0x18,r.getrandbits(32));commands['radii'][obj]=r.choice([0,-7,1,51,r.randrange(-35,45)])
    put1(data,DIMS,fbits(r.uniform(1,192)),fbits(r.uniform(0,448)),fbits(0))
    if j%36==8:
        for obj in SLOTS[:8]:put1(data,obj+0x18,1,0)
        commands['redirect']={k:None for k in SLOTS}
    return bytes(data),commands
def shape(r,h,j):
    a,b,d=(fbits(r.choice([0.,-0.,1.,-2.75,1.5707963267948966,r.uniform(-170,240)]))for _ in range(3))
    z=(6,8,2,0,1,47)[j%6]if h==C else d
    return a,b,z
def params(h,point,size,xyz,canary):
    a,b,d=xyz
    stack=(point,size if h==RECT else d,*([canary]*(POP[h]-2)))
    return dict(ecx=M,fp=(canary,canary^1,a,b),args=stack)
def expect(raw,h,point,size,point_bytes,size_bytes,xyz,commands,tags):
    b=bytearray(raw);events=[];amount=0
    level=u(b,M+0x34)
    if u(b,cur(b)):
        tags['busy']+=1;tags['cap']+=int(level==3)
        level=min(3,level+1);put1(b,M+0x34,level)
    q=u(b,HEAD+4);put1(b,cur(b),u(b,q+4)if q else 0)
    b[M+0x40-B:M+0x4c-B]=point_bytes
    if h==RECT:b[M+0x4c-B:M+0x58-B]=size_bytes
    x,y,z=xyz
    args={A:(point,x,y,z,0,1),BETA:(point,x,y,z,5,0,1),C:(point,x,y,z,0,1),RECT:(point,size,y,0,1)}[h]
    visited=set()
    if not q:tags['empty']+=1
    while q:
        check(q not in visited,'cycle');visited.add(q)
        p=u(b,q)
        if u(b,p+0x1c)==1:tags['inactive']+=1
        elif h==RECT and not u(b,p+0x18)&1:tags['flag_off']+=1
        else:
            tags['called']+=1
            events.append((INDEX[h],p,args,bytes(b[M+0x24-B:M+0x58-B]).hex()))
            amount+=commands['radii'][p]
            jump=commands['redirect'][p]
            if jump is not None:
                put1(b,cur(b),jump);tags['skip'if jump else'stop']+=1
        q=u(b,cur(b))
        if q:put1(b,cur(b),u(b,q+4))
    put1(b,cur(b),0);put1(b,M+0x34,max(0,level-1))
    tags['negative']+=int(amount<0)
    return bytes(b),amount&MASK,tuple(events)
def oracle(b,h,xyz,commands,tags):return expect(b,h,POS,DIMS,b[POS-B:POS-B+12],b[DIMS-B:DIMS-B+12],xyz,commands,tags)
def begin(c,raw,guards):
    c.write(B-16,guards+raw+guards)
def invoke(c,h,xyz,commands,j,guards,outer=False):
    c.kind=h;c.events=[];c.stores=[];c.commands=commands
    if not outer:
        ret=c.call(h,clobber=j,limit=30000,**params(h,POS,DIMS,xyz,0x0bb00000+j))
    else:
        check(c.mode!='R','only compiled interfaces')
        args=(M,POS,DIMS,xyz[1])if h==RECT else(M,POS,*xyz)
        pc=c.img.symbols[CLIENT[h]];c.addr[pc]=pc
        ret=c.call(pc,args=args,pop=0,clobber=j,limit=30000)
    check(c.read(B-16,16)==guards==c.read(B+LEN,16),'canary')
    return c.read(B,LEN),ret,tuple(c.events)
def digest(row):
    return hashlib.sha256(row[0]+word(row[1])+repr(row[2]).encode()).digest()
def direct(seed,n):
    plan,cs=start();obs={};bad={}
    for c in cs.values():setup(c,plan)
    for h in (A,BETA,C):
        key=hex(h);r=keyed(seed,'area/'+key);tags=Counter();ref=hashlib.sha256()
        sums,order=({m:hashlib.sha256()for m in cs}for _ in range(2))
        for j in range(n):
            raw,commands=sample(r,j);xyz=shape(r,h,j);edge=r.randbytes(16)
            wanted=oracle(raw,h,xyz,commands,tags);ref.update(digest(wanted))
            tags['callback_cases']+=int(bool(wanted[2]))
            for m,c in cs.items():
                begin(c,raw,edge)
                actual=invoke(c,h,xyz,commands,j,edge)
                if m=='R':first=list(c.stores)
                if actual!=wanted or c.stores!=first:
                    details=dict(index=j,delta=mismatch(actual[0],wanted[0]),total=[actual[1],wanted[1]],
                        observed=actual[2][:2],expected=wanted[2][:2],writes=c.stores[:9],original=first[:9])
                    check(m!='R','bad laser prediction '+key+str(details))
                    t=bad.setdefault(key,{}).setdefault(m,dict(n=0,first=details));t['n']+=1
                sums[m].update(digest(actual));order[m].update(repr(c.stores).encode())
        blocks={}
        for m,c in cs.items():
            s=sorted(c.locations[h]);blocks[m]=dict(body=c.sizes[h],blocks=s,covered=len({i for k,l in s for i in range(k,k+l)}))
        obs[key]=dict(expected=ref.hexdigest(),cases=n,paths=tags,failures=len(bad.get(key,{})),models=plan['procedures'][key]['details']['models'],
              hashes={m:z.hexdigest()for m,z in sums.items()},writes={m:z.hexdigest()for m,z in order.items()},
              blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(cases=3*n,invocations=sum(c.calls for c in cs.values()),roots=3,failures=len(bad)),observations=obs,differences=bad)
def history(seed,n):
    plan,cs=start();stats=Counter();sums={m:hashlib.sha256()for m in cs}
    for c in cs.values():setup(c,plan)
    r=keyed(seed,'laser area rewind')
    for j in range(n):
        raw,commands=sample(r,8+36*(j%4));data=bytearray(raw)
        put1(data,M+0x24,0,0,0,0,2)
        raw=bytes(data);edge=r.randbytes(16)
        queries=[(h,shape(r,h,j))for h in (RECT,A,BETA,C)]
        queries[0]=(RECT,(0,[0,fbits(1.5707963267948966)][j%2],0))
        def play(c,b,requests,client=False):
            begin(c,b,edge);steps=[]
            for h,xyz in requests:
                predicted=oracle(b,h,xyz,commands,Counter())
                observed=invoke(c,h,xyz,commands,j,edge,client)
                check(observed==predicted,'area replay '+str((j,c.mode,h,client)))
                b=observed[0]
                steps.append((b,digest(observed),tuple(c.stores)))
            return steps
        for m,c in cs.items():
            begin(c,raw,edge);snap=c.read(B,LEN);normal=play(c,snap,queries)
            if m!='R':
                check(play(c,snap,queries,True)==normal,'compiled application interface')
                stats['client']+=1
            changed=paint(snap,DIMS-B,fbits(955.125));wrong=play(c,changed,queries)
            check(wrong!=normal,'inactive alternative')
            previous=normal[0][0];contaminated=paint(previous,M+0x4c-B,u(wrong[-1][0],M+0x4c))
            missed=play(c,contaminated,queries[1:])
            check(missed!=normal[1:],'undetected dimension');stats['omitted_dimensions']+=1
            stale=paint(snap,M+0x34-B,u(wrong[-1][0],M+0x34))
            check(play(c,stale,queries[:1])!=normal[:1],'cursor omission');stats['omitted_cursor']+=1
            check(play(c,previous,queries[1:])==normal[1:],'middle restore');stats['midpoint']+=1
            check(play(c,snap,queries)==normal,'entry restore');stats['corrected']+=1
            for _,d,order in [*normal,*wrong,*missed]:sums[m].update(d+repr(order).encode())
    hashes={m:t.hexdigest()for m,t in sums.items()};check(len(set(hashes.values()))==1,'history divergence')
    locations={}
    for m,c in cs.items():
        loc=c.locations[RECT];locations[m]=sorted(loc)
    check(locations['R']==locations['A']==locations['B'],'rectangle path')
    return dict(summary=dict(roots=4,windows=n,cases=n,invocations=sum(c.calls for c in cs.values()),failures=0),
        differences={},hashes=hashes,expected=hashes['R'],history=stats,rectangle_paths=locations,additional_credit=0)
if __name__=='__main__':
    mode=sys.argv[3];check(mode in ('history','direct'),'unknown mode')
    print(json.dumps((history if mode=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
