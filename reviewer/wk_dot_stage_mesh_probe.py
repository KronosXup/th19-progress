"""Independently execute the real mesh traversal and its actual animation VM."""
import sys,json,struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from collections import Counter
ROOT=0x4ebe70;LOAD=0x4ebf10;VM=0x4bd660;INSTALL=0x403d90;FRAME=0x4ec920
S=DATA;H=S+0x4000;TAB=S+0x4300;BL=S+0x5000;BANK=S+0x8000;T=S+0x9000;POOL=S+0x16000;JM=S+0x23000
M=0x1000000;DM=M+0x64c0780;N=0x24000;STRIDE=0x634
GLOBAL=0x5d19bc;SPEED=0x5c6418;VIEW=0x62c2b8
def wi(b,a,v):put(b,a-S,v)
def hs(b,a,v):struct.pack_into('<h',b,a-S,v)
def ss(b,a):return struct.unpack_from('<h',b,a-S)[0]
def getaddr(b,a):return get(b,a-S)
def protect(c,p,n):
    for a in range(p&~4095,(p+n+4095)&~4095,4096):
        check(not c.img.code(a)and not c.img.code(a+4095),'only actual global data');c.v.mem_protect(a,4096,UC_PROT_READ|UC_PROT_WRITE)
def init(c):
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(-1))
    c.v.mem_map(DM&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    for a,n in ((GLOBAL,4),(SPEED,4),(VIEW,396)):protect(c,c.addr[a],n)
    c.root=c.addr[ROOT];c.root_size=154 if c.mode=='R'else c.img.procs[c.root][0][1]
    c.frame_size=639 if c.mode=='R'else c.img.procs[c.addr[FRAME]][0][1]
    c.events=[];c.writes=[];c.cover=set();c.frames=set();c.root_calls=0; c.case=0
    def seh(v,typ,p,n,val,_):
        check(p==0 and n==4 and c.read(v.reg_read(IP),1)==b'\x64','actual exception chain read/write')
    c.v.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,seh,None,begin=0,end=4095)
    def click(v,pc,n,key):
        ecx=v.reg_read(CX);sp=v.reg_read(SP)
        if key=='vm':
            c.events.append((key,ecx));check(S<=ecx<S+N,'actual vm receiver')
        elif key=='install':
            c.events.append((key,ecx,get(c.read(sp+4,4)),signed(get(c.read(sp+8,4)))))
        elif key=='root':
            c.root_calls+=1
        else:
            # True script and tracks interfaces, intentionally distinct state-writing boundaries.
            check(ecx==S+0x10,'actual scene motion boundary')
            c.events.append((key,ecx))
            if key=='script':
                c.write(S+0x240,word(fbits(2.5+c.case%19)));c.write(S+0x3a0,word(0x3f124000+(c.case&4095)))
            else:c.write(S+0x3a0,word(0x3f765000+(c.case&4095)))
            v.reg_write(IP,get(c.read(sp,4)));v.reg_write(SP,sp+4)
    for k,name in ((VM,'vm'),(INSTALL,'install'),(ROOT,'root'),(0x4ea770,'script'),(0x4e9a20,'track')):
        c.v.hook_add(UC_HOOK_CODE,click,name,begin=c.addr[k],end=c.addr[k])
    def write(v,typ,p,n,val,_):
        ip=v.reg_read(IP)
        if c.root<=ip<c.root+c.root_size and S<=p<S+N:c.writes.append((p,n,val&((1<<(8*n))-1)))
    c.v.hook_add(UC_HOOK_MEM_WRITE,write)
def fixture(seed,j,loaded):
    rng=keyed(seed,'new-mesh-'+str(j));b=bytearray(N)
    wi(b,S+8,JM);wi(b,S+12,JM+16);wi(b,S+0x3634,JM+32)
    for q in (JM,JM+16,JM+32):wi(b,q+4,rng.getrandbits(32))
    wi(b,S+0x24,0x7320);wi(b,S+0x35e8,POOL);wi(b,S+0x35ec,H);wi(b,S+0x35f0,TAB);wi(b,S+0x35fc,BANK)
    wi(b,BANK+0x210,T);wi(b,BANK+0x224,BANK+0x320);wi(b,BANK+0x320,BANK+0x500)
    struct.pack_into('<hHhH',b,BANK+0x500-S,2,8,0,0)
    num=(-1,0,1,2,3,4,5,6)[j%8];hs(b,H,num)
    for k in range(10):
        o=T+k*STRIDE;wi(b,o+0x2c,MASK if (j+k)%3==0 else 0);wi(b,o+0x4bc,0x200000 if (j+k)%3==1 else 0);wi(b,o+0x530,rng.getrandbits(32));wi(b,o+0x468,rng.getrandbits(32));wi(b,o+0x18,rng.getrandbits(32));wi(b,o+0x1c,0);wi(b,o+0x20,0);wi(b,o+0x28,0)
    meshes=[];idx=0
    for k in range(max(0,num)):
        block=BL+0x300*k;wi(b,TAB+4*k,block);flag=rng.randrange(256)
        if j%11==0:flag|=1
        elif j%13==0:flag&=~1
        b[block+3-S]=flag;ptr=block+28;slots=[]
        for z in range((j//8+3*k)%5):
            stride=rng.choice((8,12,16,20,28));script=rng.randrange(10);tag=rng.choice((0,1,7,32767))
            struct.pack_into('<hhhh',b,ptr-S,tag,stride,script,idx if loaded else -1);slots.append(idx);ptr+=stride
            o=POOL+idx*STRIDE
            if loaded:
                src=T+script*STRIDE;b[o-S:o+STRIDE-S]=b[src-S:src+STRIDE-S]
            else:
                wi(b,o+0x564,0x88882222);wi(b,o+0x568,0x77773333);wi(b,o+0x56c,0)
            idx+=1
        hs(b,ptr,rng.choice((-1,-7,-32768)))
        meshes.append((block,flag,tuple(slots)))
    check(POOL+idx*STRIDE<JM,'actual allocated slots')
    for k in range(8):
        o=S+0x3c4+k*STRIDE;wi(b,o+0x2c,MASK);wi(b,o+0x4bc,0)
    vals=((0,0,0),(.009,0,0),(.01,0,0),(3,4,0),(-800,36,2),(1e-30,-1e-30,0),(-1,0,0),(12345,-67891,47))
    struct.pack_into('<fff',b,0x240,*vals[j%8]);struct.pack_into('<fff',b,0x27c,*((0.,0.,0.)if j%3 else (.3,-.7,1.)))
    wi(b,S+0x360c,(0,4,8,12,1,5)[j%6]);wi(b,S+0x3614,(-1,0,29,30,31,59,60,61)[j//2%8]);wi(b,S+0x3628,rng.randrange(1,9000))
    b[N-128:]=rng.randbytes(128)
    return bytes(b),meshes
def reset(c,data,j):
    c.case=j;c.events.clear();c.writes.clear();c.blocks.clear();c.root_calls=0
    c.write(S,data);c.v.mem_write(c.addr[GLOBAL],word(M));c.v.mem_write(DM,word(BANK));c.v.mem_write(c.addr[SPEED],word(fbits(1.)));c.v.mem_write(c.addr[VIEW],b'\xa7'*396)
def call(c,k,j):
    c.blocks.clear();v=c.call(k,ecx=S,limit=230000,clobber=j)
    check(c.read(0,4)==word(-1),'actual SEH unchanged')
    if k==ROOT:
        c.cover.update((a-c.root,n)for a,n in c.blocks if c.root<=a<c.root+c.root_size)
    elif k==FRAME:
        p=c.addr[FRAME];c.frames.update((a-p,n)for a,n in c.blocks if p<=a<p+c.frame_size)
    check(c.read(c.addr[SPEED],4)==word(fbits(1.)),'actual animation rate restored')
    return v
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():init(c)
    d={m:hashlib.sha256()for m in cs};counts={m:Counter()for m in cs};cases=Counter();bad={}
    for j in range(n):
        data,meshes=fixture(seed,j,True);ref=None
        expected_calls=[('vm',POOL+slot*STRIDE)for _,flag,slots in meshes if flag&1 for slot in slots]
        cases['no_mesh' if not meshes else 'mesh']+=1
        for m,c in cs.items():
            reset(c,data,j);ret=call(c,ROOT,j);actual=c.read(S,N);events=tuple(c.events);writes=tuple(c.writes);result=actual,events,writes,ret
            check(c.root_calls==1 and ret==0 and actual[-128:]==data[-128:],'actual root return and guards')
            if m=='R':
                check(list(events)==expected_calls,'actual traverses every active primitive in order')
                expected_writes=[]
                for block,flag,slots in meshes:
                    any_live=any(signed(getaddr(actual,POOL+k*STRIDE+0x2c))>=0 for k in slots)
                    got=actual[block+3-S];exp=flag
                    if flag&1 and not any_live:
                        exp&=~1;expected_writes.append((block+3,1,exp))
                    check(got==exp,'actual active bit and other metadata')
                    cases['inactive' if not flag&1 else 'active_live' if any_live else 'active_retire']+=1
                check(list(writes)==expected_writes,'actual mesh flag stores')
                ref=result
            elif result!=ref:
                z=bad.setdefault(m,dict(first=j,n=0));z['n']+=1
            counts[m]['vm_calls']+=len(events);counts[m]['flag_writes']+=len(writes);counts[m]['roots']+=1
            d[m].update(repr(result).encode())
    facts={m:g.hexdigest()for m,g in d.items()}
    blocks={m:dict(body=c.root_size,blocks=sorted(c.cover),covered=len({i for a,n in c.cover for i in range(a,a+n)}))for m,c in cs.items()}
    if not control:check(all(x['covered']==x['body']==154 for x in blocks.values())and not bad and len(set(facts.values()))==1,'actual 154 full coverage')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(t['n']for t in bad.values())),
      observations={hex(ROOT):dict(cases=n,expected=facts['R'],hashes=facts,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],actual_events={m:dict(z)for m,z in counts.items()},paths=dict(cases),failures=sum(t['n']for t in bad.values()),models=['Actual full native mesh traversal and real underlying animation VM, legal initialized primitive stream and templates; no device or unsupported runtime event.'])},differences={hex(ROOT):bad}if bad else {})
def replay(seed,n):
    _,cs=start()
    for c in cs.values():init(c)
    dig={m:hashlib.sha256()for m in cs};events={m:Counter()for m in cs};rootcalls=Counter();phases=Counter()
    for j in range(n):
        data,meshes=fixture(seed+'-loader',j,False);ref=None
        for m,c in cs.items():
            reset(c,data,j);snaps=[]
            for k in (LOAD,ROOT,ROOT):
                v=call(c,k,j);snaps.append(c.read(S,N))
                if k==ROOT:check(v==0,'actual direct tick return')
            value=tuple(snaps),tuple(c.events),tuple(c.writes)
            if m=='R':ref=value
            else:check(value==ref,'true mesh installation and two consecutive ticks')
            events[m].update(q[0]for q in c.events);rootcalls[m]+=c.root_calls;dig[m].update(repr(value).encode())
        phases['load_two_ticks']+=1
        data,meshes=fixture(seed+'-frame',j,True);ref=None
        for m,c in cs.items():
            reset(c,data,j);snaps=[]
            for k in range(2):
                check(call(c,FRAME,j)==1,'actual scene frame return');snaps.append((c.read(S,N),c.read(c.addr[VIEW],396)))
            value=tuple(snaps),tuple(c.events)
            if m=='R':ref=value
            else:check(value==ref,'actual two consecutive full scene frames')
            events[m].update(q[0]for q in c.events);rootcalls[m]+=c.root_calls;dig[m].update(repr(value).encode())
        phases['two_frames']+=1
    hashes={m:d.hexdigest()for m,d in dig.items()};check(len(set(hashes.values()))==1 and events['R']==events['A']==events['B'],'actual repeated parent and root chains')
    return dict(summary=dict(roots=1,cases=2*n,invocations=sum(c.calls for c in cs.values()),failures=0),differences={},details=dict(hashes=hashes,events={m:dict(c)for m,c in events.items()},actual_root_calls=dict(rootcalls),frame_coverage={m:len({i for a,n in c.frames for i in range(a,a+n)})for m,c in cs.items()},phases=dict(phases)))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
