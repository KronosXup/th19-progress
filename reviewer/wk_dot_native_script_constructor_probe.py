"""Actual direct script-host constructor with native PDB/type and real factory prefix on all images."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity_v3,inspect_module,bare
inspect_module.mapped=native_identity_v3.mapped;bare.mapped=native_identity_v3.mapped
from ecl_lifetimes import *
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EDI,UC_X86_REG_FPSW,UC_X86_REG_FPTAG,UC_X86_REG_FP7
ROOT=0x411180;VFT=0x5a8510;CHILD=0x411030;FACTORY=0x50d410;OBJ=START+0x200;OBJ_SIZE=0x122c
def init(c):
 init_guest(c);c.frame_calls=[];c.factory_calls=[];c.cover=set();c.vslots=[c.img.ptr(c.addr[VFT]+4*j)for j in range(6)]
 def frame(v,a,n,u):u.frame_calls.append(v.reg_read(CX))
 def coverage(v,a,n,u):u.cover.update(range(a-u.addr[ROOT],a-u.addr[ROOT]+n))
 c.v.hook_add(UC_HOOK_CODE,frame,c,begin=c.addr[CHILD],end=c.addr[CHILD])
 c.v.hook_add(UC_HOOK_CODE,coverage,c,begin=c.addr[ROOT],end=c.addr[ROOT]+91)
 for j,t in enumerate(c.vslots):c.addr[0x17000000+j]=t
 def allocate(v,a,n,u):
  sp=v.reg_read(SP);sz=get(u.read(sp+4,4));check(sz==0x68e4 and u.depth==1,'actual allocator service boundary')
  u.factory_calls.append(sz);v.reg_write(AX,OBJ);v.reg_write(SP,sp+4);v.reg_write(IP,get(u.read(sp,4)))
 c.v.hook_add(UC_HOOK_CODE,allocate,c,begin=c.addr[0x4633bd],end=c.addr[0x4633bd])
def physical(c):
 z=c.read(OBJ,OBJ_SIZE);check(get(z)==c.addr[VFT]and [get(c.read(get(z)+4*j,4))for j in range(6)]==c.vslots,'real constructed vtable and all slots')
 return bytes(4)+z[4:]
def factory_prefix(c,payload,expected):
 v=c.v;sp=STACK-256;v.mem_write(0,word(MASK));v.mem_write(sp,word(STOP)+word(INPUT)+word(START+0x100));v.reg_write(SP,sp);v.reg_write(CX,START+0x2500)
 c.frame_calls.clear();c.factory_calls.clear();c.write(OBJ-16,payload)
 end=0x50d461 if c.mode=='R'else c.img.symbols['??0SpawnContext@@QAE@XZ']+8
 v.emu_start(c.addr[FACTORY],end,count=80000)
 check(v.reg_read(IP)==end and c.factory_calls==[0x68e4]and c.frame_calls==[OBJ+16]and physical(c)==expected and c.depth==0,'actual factory native prefix before derived vptr')
 if c.mode=='R':check(v.reg_read(UC_X86_REG_EDI)==OBJ,'actual original constructor receiver')
 else:check(v.reg_read(AX)==OBJ,'actual compiled constructor return')
 v.mem_write(0,word(MASK))
def direct(seed,count):
 p,cs=start();dig={m:hashlib.sha256()for m in cs};factory=Counter();virtual=Counter()
 for c in cs.values():init(c)
 for j in range(count):
  rnd=keyed(seed,'independent native script lifetime/'+str(j));payload=rnd.randbytes(0x1310);clobber=rnd.getrandbits(32);arg=rnd.getrandbits(32);ref=None
  for m,c in cs.items():
   c.write(OBJ-16,payload);c.frame_calls.clear();c.trace.clear();c.blocks.clear()
   result=c.call(ROOT,OBJ,edx=clobber,clobber=j,limit=65000);ctor=physical(c)
   check(result==OBJ and c.frame_calls==[OBJ+16]and ctor[4:16]==bytes(12)and ctor[0x1218:]==bytes(20),'actual complete constructed fields')
   check(c.read(OBJ-16,16)==payload[:16]and c.read(OBJ+OBJ_SIZE,16)==payload[16+OBJ_SIZE:32+OBJ_SIZE],'actual original guards')
   outputs=[]
   for slot in range(1,6):
    result=c.call(0x17000000+slot,OBJ,args=()if slot==1 else(arg,),clobber=j+slot,limit=256)
    if slot==4:
     fpsw=c.v.reg_read(UC_X86_REG_FPSW);fp=c.v.reg_read(UC_X86_REG_FP7);check((fpsw>>11)&7==7 and tuple(fp)==(0,0),'actual default float x87 zero')
     outputs.append((slot,0,fpsw,c.v.reg_read(UC_X86_REG_FPTAG)))
    else:check(result==0,'actual default integer/pointer zero');outputs.append((slot,result))
    check(physical(c)==ctor,'const virtual did not alter object');virtual[m]+=1
   c.call(0x40f220,OBJ,clobber=j,limit=65000);active=physical(c)
   check(get(active,12)==OBJ+16 and get(active,0x121c)==OBJ+16 and get(active,0x1028)==OBJ,'actual embedded ownership')
   c.call(0x17000000,OBJ,args=(0,),clobber=j,limit=65000);dead=physical(c);check(not c.trace and c.frame_calls==[OBJ+16]and c.depth==0,'actual empty native cleanup')
   check(c.read(OBJ-16,16)==payload[:16]and c.read(OBJ+OBJ_SIZE,16)==payload[16+OBJ_SIZE:32+OBJ_SIZE],'actual final guards')
   state=(ctor,active,dead,outputs)
   if j%4==0:factory_prefix(c,payload,ctor);factory[m]+=1
   dig[m].update(repr(state).encode())
   if m=='R':ref=state
   else:check(ref==state,'actual constructor lifecycle and five virtual states')
 hashes={m:v.hexdigest()for m,v in dig.items()};blocks={m:dict(body=92,coverage=sorted(c.cover),covered=len(c.cover))for m,c in cs.items()}
 check(set(hashes.values())=={hashes['R']}and all(x['coverage']==list(range(92))for x in blocks.values()),'entire actual constructor root')
 return dict(observations={hex(ROOT):dict(cases=count,expected=hashes['R'],hashes=hashes,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=0,models=['actual factory-prefix allocation service','observed operating-system allocator mutex/thread'],factory_prefixes=dict(factory),virtual_calls=dict(virtual),total_calls={m:c.calls for m,c in cs.items()})},summary=dict(roots=1,cases=count,invocations=3*count,failures=0),differences={})
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
