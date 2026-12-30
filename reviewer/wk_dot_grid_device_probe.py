"""Independent limited D3D9 COM boundary and guarded memory oracle for 4CFDD0."""
import sys,struct,random,hashlib,collections,json
sys.path[:0]=['/judge','/libpy']
from inspect_module import Image,load,mapped,check
from pathlib import Path
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE,UC_HOOK_BLOCK,UC_PROT_READ,UC_PROT_EXEC
from unicorn.x86_const import *
root=0x4cfdd0;h=hex(root);PLAN=load('plan')
H=0x190000;stack=0x210000;sp0=stack+0x900;manager=0x23000000;T=manager+0x64c0f10
devs=[0x390000,0x391000];buffers=[0x392000,0x393000]
vt=[0x394000,0x395000,0x396000,0x397000]
arena=0x398000;dest=arena+37;size=824;scratch=T-32;ns=144;nc=112
BASE=[(-128.,-128.,0.,0.,0.),(128.,-128.,0.,1.,0.),(-128.,128.,0.,0.,1.),(128.,128.,0.,1.,1.)]
def pk(x):return struct.pack('<I',x&0xffffffff)
def u(b):return struct.unpack('<I',b)[0]
def fl(xs):return struct.pack('<'+'f'*len(xs),*xs)
def points(v):return b''.join(fl(x)for x in v)
def colored(c,seed):
    b=bytearray(seed)
    for i,p in enumerate(BASE):
        off=8+24*i
        b[off:off+12]=fl(p[:3]);b[off+16:off+24]=fl(p[3:])
    return bytes(b)
def mesh(v):
    # Tile positions are the Cartesian product of the three offsets.
    xy=(0.,128.,-128.)
    return b''.join(points([(x+dx,y+dy,z,u,vv)for x,y,z,u,vv in v])for dy in xy for dx in xy)
class Engine:
 def __init__(self,img):
    self.mode=img.mode;self.m=m=Uc(UC_ARCH_X86,UC_MODE_32)
    for s in img.pe.sections:
        n=s.SizeOfRawData;a=img.base+s.VirtualAddress
        if n:
            m.mem_map(a,(n+4095)&~4095);m.mem_write(a,img.read(a,n))
    def pg(a):
        p=a&~4095
        if not any(x<=p<=y for x,y,_ in m.mem_regions()):m.mem_map(p,4096)
    self.entry=root if img.mode=='R'else mapped(img,PLAN)[1][root]
    self.dva=0x62bb48 if img.mode=='R'else img.symbols['_graphics']+8
    self.cva=(0x5c5580 if img.mode=='R'else img.symbols['_grid_colors'])-8
    self.mva=0x5d19bc if img.mode=='R'else img.symbols['_animation']
    for p in (H,stack,scratch,scratch+ns,self.dva,self.cva,self.cva+nc,self.mva,*devs,*buffers,*vt,arena):pg(p)
    self.put=lambda a,v:m.mem_write(a,pk(v))
    for d,t in zip(devs+buffers,vt):self.put(d,t)
    for t,slots in zip(vt,[(26,100),(26,100),(11,12),(11,12)]):
        for i in slots:self.put(t+4*i,H+4*i)
    self.blocks=set();self.count=0;self.digest=hashlib.sha256()
    self.body=2000
    def block(_m,a,n,_):self.blocks.add((a-self.entry,n))
    m.hook_add(UC_HOOK_BLOCK,block,begin=self.entry,end=self.entry+self.body-1)
    for k in (26,11,12,100):m.hook_add(UC_HOOK_CODE,self.service,k,begin=H+4*k,end=H+4*k)
    m.mem_protect(img.code_start,(img.code_end-img.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
 def read(self,a,n):return bytes(self.m.mem_read(a,n))
 def state(self):
    return (self.read(scratch,ns),self.read(self.cva,nc),self.read(arena,size),self.read(self.dva,4),self.read(self.mva,4))
 def restore(self,state,skip=None):
    for key,a,b in zip(('owner','tint','mapped','device','manager'),(scratch,self.cva,arena,self.dva,self.mva),state):
        if key!=skip:self.m.mem_write(a,b)
 def prepare(self,state):self.restore(state)
 def service(self,m,_pc,_length,k):
    sp=m.reg_read(UC_X86_REG_ESP);n={26:7,11:5,12:1,100:5}[k]
    ret,*args=struct.unpack('<'+'I'*(n+1),self.read(sp,4*(n+1)))
    opt=self.opt;a,ok,post,flip,rc=opt;d=devs[a];b=buffers[a]
    if k==26:
        check(args==[d,720,0,0x102,1,T,0],'CreateVertexBuffer signature')
        check(self.read(T+4,80)==points(BASE) and self.read(self.cva,nc)==self.tint,'initial corners or diffuse preservation')
        self.put(T,b)
    elif k==11:
        check(args[:3]==[b,0,0]and args[-1]==0 and stack<=args[3]<stack+4096 and u(self.read(args[3],4))==0,'Lock signature or null local')
        if ok:self.put(args[3],dest)
        if post:m.mem_write(T+4,points(self.newpoints))
        if flip:self.put(T,buffers[1-a])
        args[3]='mapped-out'
    elif k==12:
        check(args==[buffers[1-a] if flip else b],'Unlock receiver re-load')
        if flip:self.put(self.dva,devs[1-a]);self.put(T,b)
    else:check(args==[devs[1-a] if flip else d,0,b,0,20],'SetStreamSource signature or re-load')
    self.trace.append((k,tuple(args)))
    m.reg_write(UC_X86_REG_EAX,rc);m.reg_write(UC_X86_REG_ECX,0xda11ac25);m.reg_write(UC_X86_REG_EDX,0xc458a935)
    m.reg_write(UC_X86_REG_ESP,sp+4*(1+n));m.reg_write(UC_X86_REG_EIP,ret)
 def invoke(self,opt,v):
    self.opt=opt;self.newpoints=v;self.trace=[];m=self.m;b=self.state();self.tint=colored(None,b[1]);self.count+=1
    self.put(sp0,H);preserve={UC_X86_REG_EBX:0x1122874a,UC_X86_REG_EBP:0x33777770,UC_X86_REG_EDI:0x44552f60,UC_X86_REG_ESI:0x8899ab30}
    for r,x in preserve.items():m.reg_write(r,x)
    m.reg_write(UC_X86_REG_ESP,sp0)
    m.emu_start(self.entry,H,count=5000)
    check(m.reg_read(UC_X86_REG_EIP)==H and m.reg_read(UC_X86_REG_ESP)==sp0+4 and all(m.reg_read(r)==x for r,x in preserve.items()),'callee preserves stack')
    return self.state(),tuple(self.trace)
 def measured(self):
    return dict(body=self.body,covered=len({i for off,n in self.blocks for i in range(off,min(self.body,off+n))}),blocks=sorted(self.blocks))
def oracle(pre,opt,v):
    a,ok,post,flip,_=opt;s,t,b,d,m=map(bytearray,pre)
    q=v if post else BASE
    s[32:36]=pk(buffers[1-a] if flip and not ok else buffers[a])
    if ok:
        alltiles=mesh(q);b[37:757]=alltiles;s[36:116]=alltiles[-80:]
        if flip:d[:]=pk(devs[1-a])
    else:s[36:116]=points(q)
    return tuple(map(bytes,(s,colored(None,t),b,d,m)))
def cases(seed,num):
    rnd=random.Random(seed+'/mesh')
    for i in range(num):
        a=(i//2)%2;ok=i%3!=0;post=(i//3)%2==0;flip=(i//5)%2==0;rc=(0,1,0x80004005)[(i//7)%3]
        v=[tuple(rnd.randrange(-32000,32001)/16 for k in range(5))for j in range(4)]
        st=(rnd.randbytes(ns),rnd.randbytes(nc),rnd.randbytes(size),pk(devs[a]),pk(manager))
        yield (a,ok,post,flip,rc),v,st
def worlds():return {m:Engine(im)for m,im in [('R',Image(Path('/reference/original.exe'))),*((s,Image(Path('/artifacts/trial'+s),'battle',s))for s in 'AB')]}
def token(result):
    state,history=result
    return b''.join(state)+repr(history).encode()
def direct(seed,n):
    q=worlds();bad={};hist=collections.Counter()
    for i,(opt,v,st) in enumerate(cases(seed,n)):
        expect=oracle(st,opt,v);first=None
        for m,e in q.items():
            e.prepare(st);result=e.invoke(opt,v);e.digest.update(token(result))
            good=result[0]==expect and [x[0]for x in result[1]]==([26,11,12,100]if opt[1]else[26,11])
            if m=='R':check(good,'original guarded mesh '+str(i));first=result
            elif not good or first!=result:
                row=bad.setdefault(h,{}).setdefault(m,dict(n=0,first=i))
                row['n']+=1
        hist['mapped' if opt[1]else'null']+=1;hist['post_write' if opt[2]else'initial']+=1
        hist['swap_buffers' if opt[3]else'same_buffer']+=1;hist['HRESULT_'+str(opt[4])]+=1
    blocks={m:e.measured()for m,e in q.items()};hashes={m:e.digest.hexdigest()for m,e in q.items()};counts={m:e.count for m,e in q.items()}
    return dict(observations={h:dict(cases=n,hashes=hashes,expected=hashes['R'],same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],blocks=blocks,actual_calls=counts,paths=dict(hist),failures=len(bad.get(h,{})),models=['D3D9 COM receiver, creation, lock output, unlock, stream selection; valid buffer interface only; no hardware execution'])},summary=dict(roots=1,cases=n,invocations=sum(counts.values()),failures=len(bad)),differences=bad)
def replay(seed,n):
    q=worlds();seen=collections.Counter();d=hashlib.sha256()
    for i,(base,v,st)in enumerate(cases(seed,n)):
        i0,_,p,f,rc=base
        success=(i0,True,p,f,rc);null=(i0,False,False,False,rc)
        for m,e in q.items():
            e.prepare(st);first=e.invoke(success,v)
            e.restore(st);second=e.invoke(success,v)
            check(first==second and first[0]==oracle(st,success,v),'restored creation and mapped contents')
            e.restore(st);baseline=e.invoke(null,v)
            check(baseline[0]==oracle(st,null,v),'null preserves mapped memory')
            e.restore(first[0]);e.restore(st,skip='mapped')
            omitted=e.invoke(null,v)
            check(omitted!=baseline and omitted[0][2]!=baseline[0][2]and omitted[0][:2]==baseline[0][:2]and omitted[0][3:]==baseline[0][3:],'omitted mapped buffer state')
            seen['restored']+=1;seen['detected_omitted_buffer']+=1
            if m=='R':ref=(first,baseline,omitted);d.update(token(first)+token(baseline)+token(omitted))
            else:check((first,baseline,omitted)==ref,'bounded replay comparison')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(e.count for e in q.values()),failures=0),differences={},details=dict(counters=dict(seen),calls={m:e.count for m,e in q.items()},digest=d.hexdigest(),scope='modeled CPU-side device and vertex snapshot; not an actual GPU rollback'))
