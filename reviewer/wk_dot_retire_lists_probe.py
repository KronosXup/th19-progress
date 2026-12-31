"""Typed animation list/pool ownership oracle; CPU image execution at bounded services."""
import sys,json,struct,random,hashlib,collections
sys.path[:0]=['/judge','/libpy']
from inspect_module import Image,load,mapped,check
from pathlib import Path
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_BLOCK,UC_PROT_READ,UC_PROT_EXEC
from unicorn.x86_const import *
ROOTS=(0x4d05a0,0x4cbbd0);P=load('plan')
M=(0x12000000,0x24000000);extern=(0x380000,0x382000);G=0x390000;owners=0x391000;S=0x1c0000;SP=S+0xc00;finish=0x1b0000
def word(x):return struct.pack('<I',x&0xffffffff)
def slot(m,k):return m+0x754+k*0x64c
def avail(m):return m+0x64c076c
class Engine:
 def __init__(self,im,native=False):
    self.mode=im.mode;self.m=m=Uc(UC_ARCH_X86,UC_MODE_32);self.pages=set();self.calls=collections.Counter();self.blocks={k:set()for k in ROOTS}
    for s in im.pe.sections:
        n=s.SizeOfRawData;a=im.base+s.VirtualAddress
        if n:m.mem_map(a,(n+4095)&~4095);m.mem_write(a,im.read(a,n))
    orig=im.mode=='R';self.entries={k:k if orig else mapped(im,P)[1][k]for k in ROOTS}
    self.gl=0x5d19bc if orig else im.symbols['_animation'];self.table=0x596498 if orig else im.symbols['_callback_base']
    self.ext=0x4051a0 if orig else im.symbols['_return_external@4'];self.store=0x4068d0 if orig else im.symbols['?release_storage@Object@@QAEXXZ']
    self.lengths={k:P['procedures'][hex(k)]['length']if orig else im.procs[self.entries[k]][0][1]for k in ROOTS}
    for a in [S,finish,self.gl,self.table]:self.page(a)
    if not native:
     for k in range(1,7):self.put(self.table+4*k,finish+32*k)
     for a,n in [(self.ext,('external',0)),(self.store,('storage',0)),*((finish+32*k,('callback',k))for k in range(1,7))]:m.hook_add(UC_HOOK_CODE,self.boundary,n,begin=a,end=a)
    def block(m,pc,n,k):
        if self.active==k:self.blocks[k].add((pc-self.entries[k],n))
    for k in ROOTS:m.hook_add(UC_HOOK_BLOCK,block,k,begin=self.entries[k],end=self.entries[k]+self.lengths[k]-1)
    m.mem_protect(im.code_start,(im.code_end-im.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
 def page(self,a):
    p=a&~4095
    if not any(lo<=p<=hi for lo,hi,_ in self.m.mem_regions()):self.m.mem_map(p,4096)
 def touch(self,a,n):
    for p in range(a&~4095,((a+n-1)&~4095)+4096,4096):self.page(p);self.pages.add(p)
 def get(self,a):return struct.unpack('<I',self.m.mem_read(a,4))[0]
 def put(self,a,x):self.m.mem_write(a,word(x))
 def boundary(self,m,_a,_n,ctx):
    kind,i=ctx;sp=m.reg_read(UC_X86_REG_ESP);obj=m.reg_read(UC_X86_REG_ECX)if kind=='storage'else self.get(sp+4)
    check(obj in self.objs,'service object identity')
    self.events.append((kind,i,obj,self.get(self.gl),self.get(obj+0x4d8),self.get(obj+0x4dc),self.get(G),self.get(G+8)))
    if kind=='callback':
        if self.j%4==1:self.put(self.gl,M[1]if self.get(self.gl)==M[0]else M[0])
        if self.j%7==2:self.put(obj+0x510,0)
        if self.j%11==3:self.put(obj+0x4dc,2)
    if kind=='storage':self.put(obj+0x4d8,0x446677);self.put(obj+0x570,0)
    if kind=='external':self.put(obj+0x4d8,0xee9900);self.put(obj+0x570,0xab1234)
    ret=self.get(sp);m.reg_write(UC_X86_REG_EAX,0x11221122);m.reg_write(UC_X86_REG_ECX,0xeaabc4);m.reg_write(UC_X86_REG_EDX,0x77887788)
    m.reg_write(UC_X86_REG_ESP,sp+(8 if kind=='external'else 4));m.reg_write(UC_X86_REG_EIP,ret)
 def prepare(self,seed,j,k):
    self.j=j;self.active=k;self.pages=set();r=random.Random(seed+'/'+hex(k)+'/'+str(j))
    for m in M:
        for s in (0,1,2,3,4,65535):self.touch(slot(m,s),0x64c)
        self.touch(avail(m),32)
    for a in (*extern,G,owners):self.touch(a,0x900)
    # Guard every touched page; initialize only real pointer fields below.
    for a in sorted(self.pages):self.m.mem_write(a,r.randbytes(4096))
    self.put(self.gl,M[j%2])
    main=M[j%2]
    self.objs=[slot(main,0),slot(main,1),slot(main,65535),slot(M[1-j%2],3),*extern];r.shuffle(self.objs)
    n=(1+j%6)if k==0x4cbbd0 else j%7
    self.objs=self.objs[:n]
    split=(j//7)%(n+1);self.lists=[self.objs[:split],self.objs[split:]]
    for m in M:
        z=avail(m);spare=slot(m,4)+0x634
        for u in [z,spare]:self.put(u+4,0);self.put(u+8,0);self.put(u+12,0)
        if j%3:self.put(z+4,spare);self.put(spare+8,z)
        for s in (0,1,2,3,65535):
            u=slot(m,s);self.m.mem_write(u+0x644,b'\x01')
            self.put(u+0x638,0);self.put(u+0x63c,0);self.put(u+0x640,0)
    for t,o in enumerate(self.objs):
        self.put(o+0x508,G);self.put(o+0x4d8,0x5c0970+t)
        owner=next((m for m in M if slot(m,0)<=o<=slot(m,65535)),None)
        self.put(o+0x4dc,(o-slot(owner,0))//0x64c if owner else t%4)
        self.put(o+0x600,0 if j%5==0 else (j+t)%6+1)
        for a in (0x564,0x568,0x570):self.put(o+a,0x371020+t)
        for b in (0x50c,0x54c):
            a=o+b;v=owners+48*t+(24 if b==0x54c else 0)
            self.put(a,o);self.put(a+4,0);self.put(a+8,0)
            self.put(a+12,0 if(j+t)%3==0 else v)
            self.put(v+16,a if j%2 else owners+0x400)
    for g,values in zip((G,G+8),self.lists):
        v=[o+0x50c for o in values];self.put(g,v[0]if v else 0);self.put(g+4,v[-1]if v else 0)
        for i,a in enumerate(v):
            self.put(a+4,v[i+1]if i+1<len(v)else 0);self.put(a+8,v[i-1]if i else 0)
    # A bounded temporary endpoint alias exercises the two explicit
    # second-list endpoint checks during the first traversal.
    self.alias=(k==0x4d05a0 and n>0 and split==n and j%3==1)
    if self.alias:
        self.put(G+8,self.get(G));self.put(G+12,self.get(G+4))
    second=[o+0x54c for o in self.objs]
    if j%4:
        r.shuffle(second)
        for i,a in enumerate(second):
            self.put(a+4,second[i+1]if i+1<len(second)else 0);self.put(a+8,second[i-1]if i else 0)
 def snapshot(self):
    return (self.get(self.gl),{p:bytes(self.m.mem_read(p,4096))for p in sorted(self.pages)})
 def restore(self,snap,skip=None):
    self.put(self.gl,snap[0])
    for p,b in snap[1].items():
        if p!=skip:self.m.mem_write(p,b)
 def run(self,k):
    self.active=k;self.events=[];m=self.m;self.calls[k]+=1
    self.put(SP,finish);self.put(SP+4,self.objs[0]if self.objs else 0);m.reg_write(UC_X86_REG_ECX,G);m.reg_write(UC_X86_REG_ESP,SP)
    abi={UC_X86_REG_EBX:0x11223344,UC_X86_REG_EBP:0x88776644,UC_X86_REG_ESI:0x11995566,UC_X86_REG_EDI:0x48ffaa00}
    for a,b in abi.items():m.reg_write(a,b)
    m.emu_start(self.entries[k],finish,count=15000)
    check(m.reg_read(UC_X86_REG_EIP)==finish and m.reg_read(UC_X86_REG_ESP)==SP+(8 if k==0x4cbbd0 else 4)and all(m.reg_read(a)==b for a,b in abi.items()),'callee ABI')
    result=m.reg_read(UC_X86_REG_EAX)if k==0x4cbbd0 else 0
    return (result,tuple(self.events),self.snapshot())
 def measured(self,k):
    n=self.lengths[k];b=self.blocks[k]
    return dict(body=n,blocks=sorted(b),covered=len({i for o,l in b for i in range(o,min(n,o+l))}))
def worlds():
    return {m:Engine(i)for m,i in [('R',Image(Path('/reference/original.exe'))),*((s,Image(Path('/artifacts/trial'+s),'battle',s))for s in 'AB')]}
def digest(t):
    result,trace,(g,pages)=t
    h=hashlib.sha256();h.update(repr((result,trace,g,list(pages))).encode())
    for p,v in pages.items():h.update(v)
    return h.digest()
def witnessed(e,t,k):
    # Every requested live object is returned once, through precisely one
    # storage or external route, even if a callback mutated its next pointer.
    obj=e.objs[:1]if k==0x4cbbd0 else e.objs
    seq=[v[2]for v in t[1]if v[0]in ('storage','external')]
    check(seq==obj,'missing, repeated or out-of-order live object')
    vals=t[2][1]
    def field(a,n=4):return int.from_bytes(vals[a&~4095][a%4096:a%4096+n],'little')if a%4096+n<=4096 else int.from_bytes(vals[a&~4095][a%4096:]+vals[(a&~4095)+4096][:a%4096+n-4096],'little')
    for o in obj:
        ev=next(v for v in t[1]if v[2]==o and v[0]in('storage','external'))
        check(field(o+0x4d8)==(0 if ev[0]=='storage'else 0xee9900) and field(o+0x570)==(0 if ev[0]=='storage'else 0xab1234),'release data')
        check(field(o+0x564)==field(o+0x568)==0 and all(field(o+off)==0 for off in (0x510,0x514,0x518,0x550,0x554,0x558)),'detached lifecycle')
def direct(seed,n):
    ens=worlds();obs={};bad={};total=0
    for k in ROOTS:
        h=hex(k);hist=collections.Counter();hashes={m:hashlib.sha256()for m in ens}
        for j in range(n):
            ref=None
            for m,e in ens.items():
                e.prepare(seed,j,k);t=e.run(k);got=digest(t);hashes[m].update(got)
                if m=='R':
                    witnessed(e,t,k);ref=got
                    hist.update(v[0]for v in t[1]);hist['empty_first']+=not e.lists[0];hist['empty_second']+=not e.lists[1];hist['seeded_free_chain']+=bool(j%3);hist['alias_endpoints']+=e.alias
                    for v in t[1]:
                        if v[0]=='callback':hist['hook_'+str(v[1])]+=1
                elif got!=ref:
                    r=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=j));r['n']+=1
        b={m:e.measured(k)for m,e in ens.items()};hh={m:x.hexdigest()for m,x in hashes.items()};cnt={m:e.calls[k]for m,e in ens.items()};total+=sum(cnt.values())
        obs[h]=dict(cases=n,hashes=hh,expected=hh['R'],measured_calls=cnt,paths=dict(hist),blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],failures=len(bad.get(h,{})),models=['six indirect callback slots with explicit mutation, modeled storage/external release; no engine-side allocator or graphics execution'])
    return dict(observations=obs,summary=dict(roots=2,cases=n*2,invocations=total,failures=len(bad)),differences=bad)
def replay(seed,n):
    ens=worlds();counter=collections.Counter();hash0=hashlib.sha256()
    k=0x4d05a0
    for j in range(n):
        control=None
        # A nonempty group: skipped group-owned endpoint page must change
        # subsequent replay when original initial group heads aren't restored.
        idx=7*j+1
        for mode,e in ens.items():
            e.prepare(seed,idx,k);before=e.snapshot();a=e.run(k)
            e.restore(before);b=e.run(k);check(a==b,'restored group, pool and global')
            e.restore(a[2]);e.restore(before,skip=G)
            c=e.run(k);check(c!=a,'missing group endpoint recovery observable')
            counter['restored']+=1;counter['omitted_group']+=1
            x=(digest(a),digest(c))
            if mode=='R':control=x;hash0.update(b''.join(x))
            else:check(x==control,'replay differential')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(e.calls[k]for e in ens.values()),failures=0),differences={},details=dict(counts=dict(counter),calls={m:e.calls[k]for m,e in ens.items()},digest=hash0.hexdigest(),scope='bounded group/pool memory and callback state replay'))
