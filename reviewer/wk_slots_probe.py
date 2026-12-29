"""IEEE payload transfers, inactive timer guards and the actual two 19-handle traversals."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import resolver_probe as graph
from collections import Counter
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
FIRST,SECOND=0x41e550,0x42e630
SPRITES,PANEL=0x513e10,0x4128a0
FIND,MARK,ANIM=0x4cb8b0,0x4cb710,0x5d19bc
P=graph.P;OWNER=P+graph.GROUP
ORDER={SPRITES:[*range(14),17,18,14,15,16],PANEL:[0,4,1,5,2,6,3,7,8,9,13,10,14,11,15,12,16,17,18]}
def prepare(c):
    c.allowed=[];c.bad=[];c.reads=set();c.log=[];c.input=0
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK))
    c.v.mem_write(c.addr[ANIM],word(P))
    def read(vm,kind,loc,size,value,_):
        if c.input and c.input<=loc and loc+size<=c.input+12:c.reads.update(range(loc-c.input,loc-c.input+size))
    def write(vm,kind,loc,size,value,_):
        if STACK-65536<=loc and loc+size<=STACK:return
        if loc==0 and size==4:
            c.log.append(('restore',)if value&MASK==MASK else('register',)if STACK-65536<=value<STACK else ('bad',))
            return
        if any(l<=loc and loc+size<=r for l,r in c.allowed):return
        if len(c.bad)<5:c.bad.append((loc,size))
    def enter(vm,ip,n,fn):
        sp=vm.reg_read(SP)
        c.log.append((fn,vm.reg_read(CX),get(c.read(sp+4,4)),get(c.read(0,4))!=MASK))
    for h in (FIND,MARK):
        p=c.addr[h];c.v.hook_add(UC_HOOK_CODE,enter,h,begin=p,end=p)
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
    c.v.hook_add(UC_HOOK_MEM_READ,read,begin=DATA,end=DATA+4095)
def trigger(r,j,a,readable=False):
    off=(0x10c if a==FIRST else 0x118);buf=bytearray(r.randbytes(4096));i=0x80+4*(j%8)
    active=(j//4)%3==2;time=(-2147483648,-1,0,1,2147483647)[(j//3)%5]
    flags=(r.getrandbits(32)&~1)|(j&1)
    put(buf,i+off+4,(r.getrandbits(31)+1)if active else 0);put(buf,i+0x8c,time);put(buf,i+0x98,flags)
    run=not active and (a==FIRST or time<0)
    source=i+0x9c if j%11==0 else 0x800+4*(j%8)
    if j%19==0:buf[source:source+12]=word(0x7fc01234)+word(0xff800000)+word(1)
    out=buf.copy();ranges=[]
    if run:
        for p,v in [(0x88,-1),(0x8c,0),(0x90,0),(off,10)]:put(out,i+p,v)
        if not flags&1:put(out,i+0x94,0);put(out,i+0x98,flags|1)
        out[i+0x9c:i+0xa8]=buf[source:source+12]
        ranges=[(DATA+i+0x88,DATA+i+(0x94 if flags&1 else 0x9c)),(DATA+i+0x9c,DATA+i+0xa8),(DATA+i+off,DATA+i+off+4)]
    ptr=DATA+source if readable or run or j%4 else 0x27000000
    paths=['write' if run else 'no_change','positive'if time>0 else'zero'if time==0 else'negative']
    if run:paths+=['earlier' if flags&1 else 'first']
    if run and source==i+0x9c:paths+=['alias']
    if ptr==0x27000000:paths+=['inaccessible']
    return (DATA,bytes(buf),DATA+i,(ptr,),ranges),(bytes(out),0,[],list(range(12))if run else [],True),paths
def sprites(r,j,a):
    b=bytearray(r.randbytes(graph.SIZE))
    ids,active,kids,_=graph.graph(j,b,r)
    if j%4==0:
        k=(j//4)%8
        put(b,0x59c0,0);put(b,0x59c4,get(b,graph.slot(k)+0x540));put(b,graph.slot(k)+0x540,P+0x59c0)
        kids[k].insert(0,None)
    handles=[0,*ids,0xbeeFFFF,0x100003]
    values=[handles[(j+k)%len(handles)]if j%2 else r.choice(handles)for k in range(19)]
    if j%17==0:values=[0]*19
    if j%17==1:values=[ids[(j//17)%8]]*19
    off=graph.GROUP+(64 if a==PANEL else 0)
    for i,v in enumerate(values):put(b,off+4*i,v)
    altered=b.copy()
    events=[];paths=[]
    if a==PANEL:events.append(('register',))
    def mark(child):
        events.append((MARK,P,0 if child is None else P+graph.slot(child),a==PANEL))
        if child is None:paths.append('null');return
        paths.append('recursive')
        put(altered,graph.slot(child)+0x578,1)
        for sub in kids[child]:mark(sub)
    for i in ORDER[a]:
        handle=values[i];events.append((FIND,P,handle,a==PANEL))
        if handle in active:
            slot=active[handle];put(altered,graph.slot(slot)+0x578,1)
            paths.append('list' if handle&65535==65535 else 'live')
            for sub in kids[slot]:mark(sub)
        else:paths.append('expired' if handle else 'none')
        put(altered,off+4*i,0)
    if a==PANEL:events.append(('restore',))
    guard=r.randbytes(16)
    ranges=[(P+off,P+off+76)]+[(P+graph.slot(i)+0x578,P+graph.slot(i)+0x57c)for i in range(9)]
    return (P-16,guard+bytes(b)+guard,OWNER,(),ranges),(guard+bytes(altered)+guard,None,events,[],True),paths
def invoke(c,a,case,j):
    pos,buf,obj,args,ranges=case
    c.allowed=ranges;c.bad.clear();c.reads.clear();c.log.clear();c.input=args[0] if args else 0
    c.write(pos,buf)
    result=c.call(a,ecx=obj,args=args,limit=300000,clobber=j)
    return c.read(pos,len(buf)),result if args else None,c.log[:],sorted(c.reads),not c.bad and c.read(0,4)==word(MASK) and c.read(c.addr[ANIM],4)==word(P)
def ident(row):return row[0]+repr(row[1:]).encode()
def direct(seed,n,readable=False):
    plan,cpus=start();obs={};errors={}
    for c in cpus.values():prepare(c)
    for a in (FIRST,SECOND,SPRITES,PANEL):
        h=hex(a)
        if h not in plan['procedures']:continue
        count=n if a in ORDER else n*4
        r=keyed(seed,'slot/'+h);ref=hashlib.sha256();hashes={k:hashlib.sha256()for k in cpus}
        totals=Counter();failed=0
        for j in range(count):
            case,want,paths=sprites(r,j,a) if a in ORDER else trigger(r,j,a,readable)
            totals.update(paths);ref.update(ident(want))
            for k,c in cpus.items():
                got=invoke(c,a,case,j)
                hashes[k].update(ident(got))
                if got!=want:
                    failed+=1
                    e=errors.setdefault(h,{}).setdefault(k,dict(n=0,first=dict(case=j,bytes=mismatch(got[0],want[0]),
                        events=mismatch(got[2],want[2]),ret=got[1],reads=got[3],allowed=got[4],bad=c.bad[:])))
                    e['n']+=1
        blocks={}
        for k,c in cpus.items():
            nbytes=load('retail'if k=='R'else k)['observed'][hex(c.addr[a])]['n']
            blocks[k]=c.seen(a,nbytes,[(FIND,170),(MARK,56)]if a in ORDER else [])
        obs[h]=dict(cases=count,failures=failed,models=[],paths=totals,expected=ref.hexdigest(),
                    hashes={k:g.hexdigest()for k,g in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(observations=obs,differences=errors,summary=dict(roots=len(obs),cases=sum(v['cases']for v in obs.values()),invocations=sum(c.calls for c in cpus.values()),failures=sum(t['failures']for t in obs.values())))
def history(seed,n):
    plan,cpus=start();r=keyed(seed,'slot-undo')
    for c in cpus.values():prepare(c)
    ref=hashlib.sha256();hashes={k:hashlib.sha256()for k in cpus};hist=Counter()
    for j in range(n):
        a=(SPRITES,PANEL)[j%2]
        case,target,_=sprites(r,17*(j+1)+1,a)
        pos,b,obj,args,ranges=case
        ref.update(ident(target))
        off=graph.GROUP+(64 if a==PANEL else 0)+16
        for m,c in cpus.items():
            direct=invoke(c,a,case,j);check(direct==target,'wrong sequence')
            c.write(pos,b)
            snapshot=c.read(pos,len(b))
            speculative=(pos,paint(snapshot,off,0),obj,args,ranges)
            pred=invoke(c,a,speculative,j)
            check(pred[2]!=direct[2],'ineffective prediction')
            fixed=invoke(c,a,(pos,snapshot,obj,args,ranges),j)
            check(fixed==direct,'not restored')
            hist['corrected']+=1
            missing=bytearray(snapshot);missing[off:off+76]=pred[0][off:off+76]
            broken=invoke(c,a,(pos,bytes(missing),obj,args,ranges),j)
            check(broken[2]!=fixed[2],'missed erased handles')
            hist['omitted_handles']+=1;hashes[m].update(ident(fixed))
    return dict(summary=dict(roots=2,cases=n,windows=n,failures=0,invocations=sum(c.calls for c in cpus.values())),
        history=hist,expected=ref.hexdigest(),hashes={m:q.hexdigest()for m,q in hashes.items()},differences={},additional_credit=0)
if __name__=='__main__':
    result=history(sys.argv[1],int(sys.argv[2]))if sys.argv[-1]=='history'else direct(sys.argv[1],int(sys.argv[2]),sys.argv[-1]=='control-readable')
    print(json.dumps(result))
