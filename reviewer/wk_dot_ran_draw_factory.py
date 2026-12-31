"""Independent actual original factory's constructor-only fragment and genuine base begin; whole 1920-byte original object, true owner and vptr normalization only."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from wk_dot_ran_draw_probe import *
def run(seed,n):
 q,cs=start();dig={m:hashlib.sha256()for m in cs};ref={};fails={};phase_names=['constructed','base_begin'];AR=DATA+0x30000
 for m,c in cs.items():
  v=c.v;t=c.addr[TABLE];base=c.addr[BASE_TABLE];mgr=c.addr[0x5d1a60]
  check(ancestry(c.img,t)==['.?AVEXRanExtraInf@@','.?AVExtraAttackBaseInf@@']and ancestry(c.img,base)==['.?AVExtraAttackBaseInf@@']and c.img.ptr(base+4)==c.addr[0x417710],'actual native parent constructor and base begin')
  if m=='R':
   check(0x41a0c4 in c.img.reloc and c.img.ptr(0x41a0c4)==t,'actual original construction stores true table')
   v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(0,word(0xffffffff));v.mem_map(0x10000,4096,UC_PROT_READ|UC_PROT_WRITE)
  else:c.addr[0x7fff2001]=c.img.symbols['_place_ran_extra']
  for j in range(n):
   c.write(CH,bytes(WIDTH));rr=keyed(seed,'factory real zero allocation and begin/'+str(j));args=bytearray(rr.randbytes(0x54));side=j%2;put(args,0x3c,side);c.write(AR,args)
   if m=='R':
    v.reg_write(x.UC_X86_REG_ESI,CH);v.reg_write(SP,STACK-0x400);v.reg_write(x.UC_X86_REG_EBP,STACK-0x100);v.reg_write(x.UC_X86_REG_MXCSR,0x1f80);v.reg_write(x.UC_X86_REG_FPCW,0x037f)
    v.emu_start(0x41a0bb,0x41a0d2,count=100000);check(v.reg_read(IP)==0x41a0d2,'actual original factory constructor fragment reached stop');c.calls+=1
   else:check(c.call(0x7fff2001,args=(CH,),pop=0,limit=200000)==CH,'actual native new object in zero allocation')
   for phase in phase_names:
    if phase=='base_begin':check(c.call(0x417710,ecx=CH,args=(AR,),limit=50000)==0,'actual base begin')
    b=bytearray(c.read(CH,WIDTH));check(get(b)==t,'actual native vptr');put(b,0,0)
    if phase=='base_begin':
     check(b[4:0x58]==args and get(b,0x778)==mgr+60*side and get(b,0x128)==CH,'actual owner, copied arguments, node self assigned by begin only')
     put(b,0x778,side)
    k=(phase,j);dig[m].update(bytes(b))
    if m=='R':ref[k]=bytes(b)
    elif bytes(b)!=ref[k]:
     at=mismatch(ref[k],bytes(b));f=fails.setdefault(m,dict(n=0,phase=phase,case=j,first=at,old=ref[k][at:at+16].hex(),new=bytes(b)[at:at+16].hex()));f['n']+=1
 return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cs.values()),failures=sum(z['n']for z in fails.values())),observations={},differences=fails,digests={m:z.hexdigest()for m,z in dig.items()},body_bytes=WIDTH,actual_phases=phase_names,scope='Actual original factory construction fragment 41A0BB→41A0D2 versus ordinary placement construction; zero allocation, true base begin, normalized only confirmed vptr and owner-side global pointer; not full outer allocator.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
