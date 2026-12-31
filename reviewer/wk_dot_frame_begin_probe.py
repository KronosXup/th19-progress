"""Actual frame begin, real old mode/transform/flush and security cookie code."""
import sys,json,struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from collections import Counter
H=0x532bc0;MODE=0x401ae0;TRANS=0x535a50;FLUSH=0x4ca360;PROJECT=0x535ac0;COOKIE=0x5c3d80;CHECK=0x462f2d;DEVICE=0x62bb48;ANIM=0x5d19bc
M=0x1000000;N=0x1100000;MANAGERS=(M,N);D0=DATA+0x1000;D1=D0+32;VT=D0+256;OWNER=DATA+0x20000;PORT=0x3500000;SURFS=(DATA+0x3000,DATA+0x3040)
G=0xbfc;MG=((0,0xd8),(0x64c0ef0,128),(0x80c0f60,24),(0x8200f78,24));CACHE=0x64c0ef0
FIELDS=((0x64c0f0c,4,0),(0x64c0efc,4,MASK),(0x64c0f00,2,0xff0b),(0x64c0f03,2,0xffff),(0x8200f84,4,0),(0x8200f80,4,0x80808080),(0x64c0f06,1,0xff),(0,1,0xff),(0xc8,4,0),(0xc4,4,0),(0x64c0f02,1,0xff))
def get32(c,a):return get(c.read(a,4))
def put32(c,a,v):c.v.mem_write(a,word(v))
def norm(c,a):return ('g',a-c.g)if c.g<=a<c.g+G else a
def setup(c):
    c.g=c.addr[DEVICE]-8;c.own=c.g;c.events=[];c.writes=[];c.helpers=[];c.cover=set()
    for a,n in ((c.g,G),(c.addr[ANIM],4),(c.addr[COOKIE],4)):
        for p in range(a&~4095,(a+n+4095)&~4095,4096):
            check(not c.img.code(p)and not c.img.code(p+4095),'actual global storage');c.v.mem_protect(p,4096,UC_PROT_READ|UC_PROT_WRITE)
    for m in MANAGERS:
        for off,n in MG:
            for p in range((m+off)&~4095,(m+off+n+4095)&~4095,4096):c.v.mem_map(p,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
    for a in (D0,D1):c.write(a,word(VT))
    def service(vm,pc,n,kind):
        sp=vm.reg_read(SP);r=lambda x:get32(c,x)
        args=tuple(r(sp+4+4*i)for i in range(kind[1]));name,num=kind;ret=r(sp);check(c.img.code(ret),'actual terminal continuation')
        if name=='clear':
            dev,count,rect,flags,col,depth,st=args
            check(dev==r(c.g+8)and count in (0,1)and bool(rect)==bool(count) and flags==3 and depth==0x3f800000 and st==0,'actual clear ABI')
            box=tuple(get(c.read(rect+4*i,4))for i in range(4))if count else None
            rec=(dev,count,box,col)
            current_rect=tuple(r(c.g+0x858+4*i)for i in range(4));x,y,w,h=current_rect
            expect=(dev,1,(x,y,(x+w)&MASK,(y+h)&MASK),r(c.g+0xbf8)) if count else (dev,0,None,MASK if c.primary and not c.events else r(c.g+0xbf8))
            c.local_checks.append(rec==expect)
        elif name=='target':
            check(args[0]==r(c.g+8)and args[1]==0,'target receiver/slot')
            rec=args;c.local_checks.append(args[2]==r(c.g+0x19c))
        elif name=='project':rec=tuple(norm(c,x)for x in args)
        elif name=='transform':
            check(args[0]==r(c.g+8),'current global transform device')
            rec=(args[0],args[1],norm(c,args[2]),c.read(args[2],64))
        elif name=='viewport':rec=(args[0],norm(c,args[1]),c.read(args[1],24))
        else:rec=args
        c.events.append((name,rec))
        if name=='clear'and c.j%5==2:
            put32(c,c.g+8,D1);put32(c,c.g+0x19c,SURFS[1])
        elif name=='target'and c.j%5==1:
            put32(c,c.g+0x858,MASK-6);put32(c,c.g+0x85c,MASK-2);put32(c,c.g+0xbf8,0xd0abcdef)
        elif name=='project'and c.j%5==3:
            put32(c,c.addr[ANIM],N if r(c.addr[ANIM])==M else M)
        vm.reg_write(AX,0x80004005 if c.j%2 else 0);vm.reg_write(CX,0xaabb0011);vm.reg_write(DX,0xdddd3344);vm.reg_write(SP,sp+4*(num+1));vm.reg_write(IP,ret)
    for slot,name,n in ((43,'clear',7),(37,'target',3),(44,'transform',3),(47,'viewport',2),(89,'fvf',2),(83,'draw',5)):
        a=PORT+slot*8;c.write(VT+4*slot,word(a));c.v.hook_add(UC_HOOK_CODE,service,(name,n),begin=a,end=a)
    c.v.hook_add(UC_HOOK_CODE,service,('project',2),begin=c.addr[PROJECT],end=c.addr[PROJECT])
    def child(vm,pc,n,k):
        sp=vm.reg_read(SP);cx=vm.reg_read(CX);r=lambda x:get32(c,x)
        if k=='mode':
            cur=r(c.addr[ANIM]);snapshot=tuple(int.from_bytes(c.read(cur+off,n0),'little')for off,n0,_ in FIELDS)
            c.helpers.append((k,norm(c,cx),r(sp+4),cur,snapshot))
        elif k=='trans':c.helpers.append((k,norm(c,r(sp+4))))
        elif k=='flush':c.helpers.append((k,cx))
        else:c.helpers.append((k,cx,r(c.addr[COOKIE])))
    for a,k in ((MODE,'mode'),(TRANS,'trans'),(FLUSH,'flush'),(CHECK,'cookie')):
        pos=c.addr[a];c.v.hook_add(UC_HOOK_CODE,child,k,begin=pos,end=pos)
    def writes(vm,access,a,n,v,_):
        if STACK-65536<=a and a+n<=STACK:return
        allowed=(c.g<=a and a+n<=c.g+G)or(OWNER<=a and a+n<=OWNER+G)or any(m+off<=a and a+n<=m+off+length for m in MANAGERS for off,length in MG)
        check(allowed,'actual write outside bounded frame state '+hex(a))
        c.writes.append((norm(c,a),n,norm(c,v) if n==4 else v&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    a=c.addr[H];c.length=302 if c.mode=='R'else c.img.procs[a][0][1];c.v.hook_add(UC_HOOK_CODE,lambda v,p,n,u:c.cover.update(range(p-a,p-a+n)),None,begin=a,end=a+c.length-1)
def fixture(seed,j):
    r=keyed(seed,'frame begin/'+str(j));blobs=[r.randbytes(G),r.randbytes(G)];man=[tuple(r.randbytes(n)for _,n in MG) for m in MANAGERS]
    return blobs,man,r.getrandbits(32)|1,(M if j%4<2 else N),bool(j%2),bool(j%3==1),r.randrange(2**32)
def init(c,f,j):
    blobs,man,cookie,m,primary,separate,color=f;g=c.g;c.own=OWNER if separate else g
    for a,blob in ((g,blobs[0]),(OWNER,blobs[1])):
        c.v.mem_write(a,blob);put32(c,a+8,D0);put32(c,a+0x904,a+0x2d4)
        for k in range(4):
            p=a+0x2d4+k*0x18c;put32(c,p+0xfc,-12+k);put32(c,p+0x100,15+k)
    put32(c,g+0x19c,SURFS[0] if primary else 0);put32(c,g+0xbf8,color);put32(c,c.addr[ANIM],m);put32(c,c.addr[COOKIE],cookie)
    for m,views in zip(MANAGERS,man):
        for (off,n),blob in zip(MG,views):c.v.mem_write(m+off,blob)
        put32(c,m+0x64c0f64,j%4);put32(c,m+0x80c0f68,DATA+0x4300);put32(c,m+0x80c0f6c,DATA+0x4400)
def run_one(c,f,j,initialize=True):
    if initialize:init(c,f,j)
    c.j=j;c.events.clear();c.writes.clear();c.helpers.clear();c.blocks.clear();c.local_checks=[]
    c.primary=bool(get32(c,c.g+0x19c));owner=c.own;before=get32(c,c.addr[ANIM]);cookie=get32(c,c.addr[COOKIE]);old=c.calls
    value=c.call(H,args=(owner,),pop=0,clobber=j,limit=20000)
    check(c.calls==old+1,'actual frame entry')
    def graphics(a):
        b=bytearray(c.read(a,G));v=get(b,0x904);put(b,0x904,v-a);return bytes(b)
    z=(graphics(c.g),graphics(OWNER),tuple(tuple(c.read(m+off,n)for off,n in MG)for m in MANAGERS),get32(c,c.addr[ANIM]),value)
    ret=dict(initial_owner=norm(c,owner),manager_before=before,primary=c.primary,cookie=cookie,events=tuple(c.events),helpers=tuple(c.helpers),writes=tuple(c.writes),local=tuple(c.local_checks),state=z)
    a=c.addr[H];blocks={(p-a,n)for p,n in c.blocks if a<=p<a+c.length}
    return ret,blocks
def oracle(v):
    e=v['events'];names=[x[0]for x in e]
    check(v['state'][-1]==1 and all(v['local']),'actual return and live clear geometry')
    n=3 if v['primary'] else 1
    check(names[:n]==(['clear','target','clear']if v['primary']else['clear']) and names[n]=='project','actual frame order')
    check(names.count('project')==1 and names.count('transform')==2 and names.count('viewport')==1,'actual old projection chain')
    helpers=v['helpers'];d=[x for x in helpers if x[0]=='mode'];check(len(d)==1 and d[0][1:4]==(v['initial_owner'],2,v['manager_before']) and d[0][4]==tuple(x[2]for x in FIELDS),'actual cache reset before true mode')
    check(sum(x[0]=='trans'for x in helpers)==1 and sum(x[0]=='flush'for x in helpers)==1,'actual transform and pending batch flush')
    check(helpers[-1]==('cookie',v['cookie'],v['cookie']),'actual compiler security check received cookie')
def direct(seed,n,control=False):
    _,w=start()
    for c in w.values():setup(c)
    dig={m:hashlib.sha256()for m in w};cov={m:set()for m in w};bad={};hist=Counter();counts={m:Counter()for m in w}
    for j in range(n):
        f=fixture(seed,j);ref=None
        for m,c in w.items():
            v,b=run_one(c,f,j);cov[m].update(b);dig[m].update(repr(v).encode());d=counts[m]
            d.update(k for k,_ in v['events']);d.update('helper_'+x[0]for x in v['helpers']);d['actual_writes']+=len(v['writes']);d['owner_changes']+=int(v['state'][-2]!=v['manager_before'])
            if m=='R':
                oracle(v);ref=v;hist['offscreen' if v['primary']else'normal']+=1;hist['separate_owner']+=int(f[5]);hist['failed_HRESULT']+=int(bool(j%2))
            elif v!=ref:
                z=bad.setdefault(m,dict(first=j,failures=0));z['failures']+=1
    b={m:dict(body=c.length,covered=len({i for a,n in cov[m]for i in range(a,a+n)}),blocks=sorted(cov[m]))for m,c in w.items()}
    z={m:v.hexdigest()for m,v in dig.items()}
    obs=dict(cases=n,actual_calls={m:c.calls for m,c in w.items()},hashes=z,expected=z['R'],blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],actual_coverage={m:len(c.cover)for m,c in w.items()},paths=dict(hist),actual_events={m:dict(v)for m,v in counts.items()},failures=len(bad),models=['Actual frame begin and native mode/transform/flush and stack-cookie check; dynamic device/target/rectangle/manager at external projection and terminal COM boundaries. Whole guarded globals, both actual owners and exact writes.'])
    return dict(observations={hex(H):obs},summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in w.values()),failures=len(bad)),differences={hex(H):bad}if bad else {})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
