"""Execution with no replacement services or self-modifying code. Allocate only the specified test memory.
The processor can run code in the supplied test image, never a host DLL."""
from inspect_module import *
from unicorn import Uc,UcError,UC_ARCH_X86,UC_MODE_32,UC_PROT_READ,UC_PROT_WRITE,UC_PROT_EXEC,UC_HOOK_BLOCK
from unicorn import x86_const as x
import random,hashlib
MASK=0xffffffff
STACK=0x3300000
DATA=0x3100000
LIMIT=0x80000
STOP=0x3400000
AX=x.UC_X86_REG_EAX
DX=x.UC_X86_REG_EDX
CX=x.UC_X86_REG_ECX
X0=x.UC_X86_REG_XMM0
SP=x.UC_X86_REG_ESP
IP=x.UC_X86_REG_EIP
SAVED=(x.UC_X86_REG_ESI,x.UC_X86_REG_EDI,x.UC_X86_REG_EBX,x.UC_X86_REG_EBP)
def word(n):return struct.pack('<I',n&MASK)
def signed(n):return (n+0x80000000 & MASK)-0x80000000
def get(b,i=0):return struct.unpack_from('<I',b,i)[0]
def put(b,i,v):struct.pack_into('<I',b,i,v&MASK)
def fbits(n):return struct.unpack('<I',struct.pack('<f',n))[0]
def single(b):return struct.unpack('<f',word(b))[0]
def paint(b,off,u):
    c=bytearray(b);put(c,off,u);return bytes(c)
def keyed(seed,key):return random.Random(hashlib.sha256((seed+'|'+key).encode()).digest())
class Raw:
    def __init__(self,mode,plan):
        img=Image(Path('/reference/original.exe')) if mode=='R' else Image(Path('/artifacts/trial'+mode),'battle',mode)
        self.addr={int(h,16):int(h,16) for h in plan['procedures']|plan['anchors']} if mode=='R' else mapped(img,plan)[1]
        self.mode=mode;self.img=img
        self.calls=0
        v=self.v=Uc(UC_ARCH_X86,UC_MODE_32)
        extent=(len(img.data)+4095)&~4095
        v.mem_map(img.base,extent,UC_PROT_READ)
        v.mem_write(img.base,img.data)
        v.mem_protect(img.code_start,(img.code_end-img.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
        v.mem_map(DATA,LIMIT,UC_PROT_READ|UC_PROT_WRITE)
        v.mem_map(STACK-65536,65536,UC_PROT_READ|UC_PROT_WRITE)
        self.blocks=set()
        self.hook=v.hook_add(UC_HOOK_BLOCK,self._block)
    def _block(self,v,p,n,unused):
        self.blocks.add((p,n))
    def read(self,p,n):return bytes(self.v.mem_read(p,n))
    def write(self,p,buf):
        check(DATA<=p and p+len(buf)<=DATA+LIMIT,'test object outside data region')
        self.v.mem_write(p,bytes(buf))
    def call(self,a,ecx=0,edx=0,args=(),fp=(),pop=None,limit=20000,clobber=0):
        c=self.v;self.calls+=1;sp=STACK-256-4*(self.calls%27)
        if pop is None:pop=len(args)
        c.mem_write(sp-256,bytes([0x31+(self.calls%119)])*256+word(STOP)+b''.join(word(arg) for arg in args)+word(0x44556677))
        preserved=[0x84ce155b^(self.calls*7919+i)&MASK for i in range(len(SAVED))]
        for q,v in zip(SAVED,preserved):c.reg_write(q,v)
        for q,v in ((AX,0xeebb0000|(clobber&0xffff)),(CX,ecx),(DX,edx),(SP,sp),(x.UC_X86_REG_EFLAGS,2),(x.UC_X86_REG_MXCSR,0x1f80),(x.UC_X86_REG_FPCW,0x037f),(x.UC_X86_REG_FPSW,0),(x.UC_X86_REG_FPTAG,0xffff)):c.reg_write(q,v)
        for i,val in enumerate(fp):c.reg_write(X0+i,val)
        try:c.emu_start(self.addr[a],STOP,count=limit)
        except UcError as exc:raise ValueError(f'{self.mode} {a:x} {c.reg_read(IP):x}: '+str(exc)) from exc
        check(c.reg_read(IP)==STOP and c.reg_read(SP)==sp+4+4*pop and self.read(sp+4+4*len(args),4)==word(0x44556677),'stack or return error '+hex(a))
        check([c.reg_read(t) for t in SAVED]==preserved,'callee-save mismatch')
        return c.reg_read(AX)
    def seen(self,a,n,allow=()):
        p=self.addr[a];allowed=[(self.addr[k],self.addr[k]+length) for k,length in allow]
        bad=[(hex(q),m) for q,m in self.blocks if not (p<=q and q+m<=p+n) and not any(b<=q and q+m<=e for b,e in allowed)]
        check(not bad,'escaped expected code: '+str(bad[:3]))
        offsets=sorted((q-p,m)for q,m in self.blocks if p<=q<p+n)
        self.blocks.clear()
        covered=len({i for k,m in offsets for i in range(k,k+m)})
        return dict(blocks=offsets,covered=covered,body=n)
def start():
    plan=load('plan')
    check(ORIGINAL==sha(Path('/reference/original.exe').read_bytes())==plan['reference'],'retail pin')
    return plan,{m:Raw(m,plan)for m in 'RAB'}
def mismatch(old,new):
    return next((i for i in range(min(len(old),len(new))) if old[i]!=new[i]),None)
