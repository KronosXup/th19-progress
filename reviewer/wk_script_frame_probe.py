"""Exercise child creation with user-supplied C++ compiled in both layouts.
The provider supplies only the bottom heap and OS services. The release log call executes.
"""
import sys
sys.path[:0]=['/judge','/libpy']
from ecl_lifetimes import *
CREATE=0x5682d0
BIND=0x56b140
CTOR=0x411030
NEW=0x4633bd
ALLOC=0x4d6b50
MISSING=0x568260
CLEAR=0x465370
VTABLE=0x5a7220
CHILD=START+BASE
OLD=START+0x3800
NODE=START+LINKS
OLDER=NODE+32
SOURCE=START+0x1800
TARGET=SOURCE+32
TOP=START+16
def more(*a):return b''.join(word(x)for x in a)
def new_case(seed,j,kind='direct'):
    r=keyed(seed,'child-'+kind+'-'+str(j))
    op=(15,16)[j%2] if kind=='direct' else (11,15,16)[j%3]
    mode=j//(2 if kind=='direct'else 3)
    first=int(op==16);nested=kind=='nested';miss=(mode%13==12)and not nested
    old=mode%4!=0 or nested
    existing=mode%2==1 and not nested
    name=b'bad\0'if miss else b'sub\0'
    number=r.randrange(1,5000) if first else -1
    local_id=first and old and mode%2 and not nested
    argc=(mode//5)%4
    data=bytearray(SIZE);bank=bytearray(BANK_SIZE)
    put(data,12,TOP);put(data,0x1218,START+ARCHIVE)
    put(data,ARCHIVE+8,2);put(data,ARCHIVE+0x20c,START+ENTRIES)
    data[ENTRIES:ENTRIES+16]=more(SOURCE,INPUT,TARGET,INPUT+0x1000)
    data[SOURCE-START:SOURCE-START+5]=b'main\0';data[TARGET-START:TARGET-START+4]=b'sub\0'
    put(data,16,fbits(2.));put(data,0x1028,START);put(data,0x1024,9)
    put(data,0x1030,[1,3,7,0x21,0x81,0xff][mode%6])
    data[HEAD:HEAD+16]=more(TOP,OLDER if existing else 0,0,START+QUEUE)
    put(data,QUEUE+16,OLDER if existing else START+HEAD)
    data[LINKS+32:LINKS+48]=more(OLD,0,START+HEAD,START+QUEUE)
    put(data,OLD-START+4,1);put(data,OLD-START+0x1018,START)
    data[BASE:BASE+0x1208]=r.randbytes(0x1208)
    data[LINKS:LINKS+16]=r.randbytes(16)
    if old:
        put(data,0x101c,128);put(data,0x1020,64)
        for k in range(7):put(data,28+64+4*k,fbits(2.25+k)if k%2 else number+k)
        for k in range(4):data[124+8*k:132+8*k]=(b'f'if k%2 else b'i')+bytes(3)+word(fbits(k+.25)if k%2 else k+20)
        if local_id:number+=4
    arg=bytearray(word(4)+name);mask=0
    if first:
        if local_id:mask|=2
        arg+=word(16 if local_id else number)
    for k in range(argc):
        index=k+first+1;src=b'ifg'[(mode+k)%3];dst=b'fi'[(mode+k)%2]
        source=(mode+k)%5
        if old and not nested and source in (1,2,3):
            mask|=1<<index
            v=-1 if source==3 else 16 if src==105 else 12
            value=v if src==105 else fbits(v)
        else:value=mode+3*k if src==105 else fbits(1.25*k-mode)
        arg+=bytes([src,dst,0,0])+word(value)
    inst=bytearray(instruction(0,op,mask=mask,drop=4));inst[11]=1+argc+first
    struct.pack_into('<H',inst,6,len(inst)+len(arg))
    code=inst+arg+instruction(0,0)+instruction(1000,0)
    bank[16:16+len(code)]=code
    if nested:
        op1=42 if mode%2 else 44;op2=43 if mode%2 else 45
        sub=instruction(0,40,32,0)+instruction(0,op1,55 if mode%2 else fbits(3.75),0)
        sub+=instruction(0,op2,0,0,mask=1)+instruction(0,10)+instruction(1000,0)
    else:sub=instruction(0,0)+instruction(1000,0)
    bank[0x1010:0x1010+len(sub)]=sub
    return (bytes(data),bytes(bank),op,number,first,miss,existing)
def begin(plan,c):
    init_guest(c)
    c.permitted.add(INPUT+28)
    reference_log=Image(Path('/reference/original.exe')).read(MISSING,16)
    check(c.read(c.addr[MISSING],16)==reference_log and c.img.code(c.addr[MISSING]),'release logger entry')
    def getmem(p):return get(c.read(p,4))
    def service(v,p,n,key):
        sp=v.reg_read(SP);cx=v.reg_read(CX)
        if key==NEW:
            size=getmem(sp+4)
            check(getmem(c.addr[LOCK]+44)==1 and c.depth==1 and (c.held or c.mode!='R'),'allocation outside lock')
            ptr={0x1208:CHILD,16:NODE}[size]
            check(ptr not in c.live,'overlapping allocation')
            c.live.add(ptr);c.events.append(('allocate',size,ptr,getmem(START+12)))
            v.reg_write(AX,ptr);v.reg_write(SP,sp+4);v.reg_write(IP,getmem(sp))
        elif key==MISSING:
            fmt=getmem(sp+4)
            encoding='cp932' if c.mode=='R' else 'utf8'
            message=c.read(fmt,64).split(b'\0')[0].decode(encoding)
            check(message==' error : 未定義の関数名 %s\n','incorrect format')
            name=getmem(sp+8)
            check(name==INPUT+36,'missing name position')
            c.events.append(('log',c.read(name,4).hex(),getmem(START+12)))
            check(c.read(p,16)==reference_log,'unexpected release logger')
        elif key==ALLOC:
            check(getmem(cx)==c.addr[VTABLE],'wrong allocation dispatch')
            c.events.append(('resource',getmem(sp+4),getmem(sp+8)))
        elif key==BIND:
            args=[getmem(sp+4*k)for k in (1,2,3)]
            c.events.append(('bind',cx,*args))
        elif key==CLEAR:
            c.events.append(('clear',getmem(sp+4),getmem(sp+8),getmem(sp+12)))
        elif key==CREATE:
            c.events.append(('create',cx,getmem(sp+4),getmem(sp+8)))
        else:c.events.append((hex(key),cx))
    for key in (NEW,ALLOC,MISSING,BIND,CLEAR,CTOR,CREATE,EXECUTE,SCHEDULE,0x436a40):
        p=c.addr[key];c.v.hook_add(UC_HOOK_CODE,service,key,begin=p,end=p)
    # The older lifetime observer already records native deallocation and retains the original order.
    def writes(v,k,p,n,value,_):
        if p==0:
            check(n==4,'exception link width');c.seh.append(value&MASK);return
        if not(START<=p<START+SIZE or INPUT<=p<INPUT+BANK_SIZE):return
        c.stores.append((p,n,value&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,writes)
    a=c.addr[CREATE];c.width=plan['procedures'][hex(CREATE)]['length']if c.mode=='R'else c.img.procs[a][0][1]
    check(c.img.ptr(c.addr[VTABLE]+4)==c.addr[ALLOC],'PMR allocation slot')
def prepare(c,s):
    data,bank=s[:2]
    c.write(START,data);c.write(INPUT,bank)
    c.v.mem_write(c.addr[LOCK],CLEAN)
    c.live=set();c.stores=[];c.events=[];c.seh=[];c.depth=0;c.held=False
    c.trace.clear();c.escape.clear();c.writes.clear()
def invoke(c,h,j,s):
    c.stores=[];c.events=[];c.seh=[];c.trace.clear();c.escape.clear();c.writes.clear()
    if h==CREATE:v=c.call(h,START,edx=j,args=(s[3],s[4]),clobber=j,limit=200000)
    elif h==EXECUTE:v=c.call(h,TOP,edx=j,fp=(fbits(-2.),fbits(.5)),clobber=j,limit=300000)
    elif h==SCHEDULE:v=c.call(h,START,edx=j,fp=(fbits(-2.),fbits(.5)),clobber=j,limit=500000)
    else:raise ValueError(h)
    check(all(off=='0x0'and n==4 for off,n in c.escape)and len(c.seh)==len(c.escape),'escaped '+str(c.escape[:4]))
    check(not c.depth and not c.held and c.read(c.addr[LOCK],48)==CLEAN,'unbalanced lock')
    check(get(c.read(0,4))==MASK and len(c.seh)%2==0,'exception chain not restored')
    for action in c.trace:
        if action[0]=='release':
            check(action[1]in c.live,'release outside heap')
            c.live.remove(action[1]);c.events.append(tuple(action[:2]))
    return (v,c.read(START,SIZE),c.read(INPUT,BANK_SIZE),tuple(c.events),tuple(c.trace),tuple(c.stores),tuple(sorted(c.live)))
def compact(q):
    return word(q[0])+q[1]+q[2]+repr(q[3:]).encode()
def difference(a,b):
    for index,(u,v)in enumerate(zip(a,b)):
        if u==v:continue
        if index==0:return ['return',u,v]
        if index in (1,2):
            k=mismatch(u,v)
            return ['object'if index==1 else 'program',hex(k),u[k:k+8].hex(),v[k:k+8].hex()]
        k=next((i for i,(p,q)in enumerate(zip(u,v))if p!=q),min(len(u),len(v)))
        return [['events','vm','stores','live'][index-3],k,u[k:k+4],v[k:k+4]]
def coverage(c):
    a=c.addr[CREATE];blocks=sorted((p-a,n)for p,n in c.blocks if a<=p<a+c.width)
    check(all(p+n<=c.width for p,n in blocks),'outside constructor caller')
    return dict(blocks=blocks,covered=len({i for p,n in blocks for i in range(p,p+n)}),body=c.width)

def validate(s,q,stats):
    ret,data,code,events,trace,stores,live=q
    original=s[0];first=s[4];exists=s[6];missing=s[5]
    check(ret==(MASK if missing else 0)and code==s[1],'direct return')
    check(live==(NODE,CHILD) and get(data,HEAD+4)==NODE and
          data[LINKS:LINKS+16]==more(CHILD,OLDER if exists else 0,START+HEAD,0),'child link')
    if exists:check(get(data,LINKS+40)==NODE,'previous child back link')
    check(get(data,12)==(CHILD if missing else TOP)and get(data,BASE+0x1018)==START and
          data[BASE+0x1020]==original[0x1030] and get(data,BASE+0x1014)==s[3]&MASK,'bound metadata')
    check(data[BASE+0x1021:BASE+0x1024]==original[BASE+0x1021:BASE+0x1024],'rank overwrote adjacent bytes')
    check(data[BASE+0x1024:BASE+0x1208]==bytes(0x1e4),'incomplete line or site initialization')
    check([e[1]for e in events if e[0]=='allocate']==[0x1208,16]and
          [e for e in events if e[0]=='bind']==[('bind',TOP,CHILD,first,NODE)],'constructor calls')
    check([v[0]for v in trace]==['enter','leave','enter','leave'],'allocation locking')
    check(1==sum(a[0]=='clear'and a[1:]==(CHILD+12,0,4096) for a in events),'stack clear')
    stats['rank_byte_only']+=1
    stats['locked_pairs']+=2
    stats['writes']+=len(stores)

def measure(seed,n,kind='direct'):
    plan,cs=start();bad={};stats=Counter()
    for c in cs.values():begin(plan,c)
    hashes={m:hashlib.sha256()for m in cs}
    for j in range(n):
        s=new_case(seed,j,kind);num=3 if kind=='nested'else 1
        h=CREATE if kind=='direct'else SCHEDULE if kind=='nested'else EXECUTE
        for m,c in cs.items():
            prepare(c,s);values=[]
            for t in range(num):
                q=invoke(c,h,j+t,s);values.append(q);hashes[m].update(compact(q))
            if m=='R':
                base=values
                if kind=='direct':validate(s,base[0],stats)
                stats['op'+str(s[2])]+=1;stats['existing']+=s[6];stats['missing']+=s[5]
                for q in base:
                    stats.update(str(a[0])for a in q[3])
            else:
                for t,(u,v)in enumerate(zip(base,values)):
                    if u!=v:
                        d=bad.setdefault(hex(CREATE),{}).setdefault(m,dict(n=0,first=j,tick=t,what=difference(u,v),parts=Counter()))
                        d['n']+=1
                        if u[5]!=v[5]:d.setdefault('first_store',[j,t,difference(u[:5]+u[5:6],u[:5]+v[5:6])])
                        d['parts'].update(str(i)for i in range(len(u))if u[i]!=v[i])
    errors=sum(r['n']for values in bad.values()for r in values.values())
    blocks={m:coverage(c)for m,c in cs.items()};hs={m:d.hexdigest()for m,d in hashes.items()}
    data=dict(cases=n,failures=errors,hashes=hs,expected=hs['R'],paths=stats,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],
              models=['heap allocation and release','thread identity and OS lock'])
    return dict(observations={hex(CREATE):data},differences=bad,summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=errors))
def direct(seed,n):return measure(seed,n)
if __name__=='__main__':print(json.dumps(measure(sys.argv[1],int(sys.argv[2]),sys.argv[3]if len(sys.argv)>3 else 'direct')))
