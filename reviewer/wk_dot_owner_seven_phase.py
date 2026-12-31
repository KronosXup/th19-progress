import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
INPUT_SEED='independent-owner-default'
O=DATA+0x9000;CH=DATA+0x17000;M=DATA+0x40000;Q=0x417280;H=0x418bb0;G=0x5d19bc;P=0x4c50f0
def native(img,needle):
 return next(a for n,a in img.symbols.items()if needle in n)
class Run(Raw):
 def __init__(self,m):
  self.mode=m;im=self.img=Image(Path('/reference/original.exe'))if m=='R'else Image(Path('/artifacts/trial'+m),'battle',m)
  self.vt=0x5a8d10 if m=='R' else im.symbols['??_7EXRanExtraInf@@6B@']
  self.basevt=0x5a8b70 if m=='R' else im.symbols['??_7ExtraAttackBaseInf@@6B@']
  self.addr={n:n for n in (Q,H,P,G)}if m=='R'else {Q:native(im,'?support_417280@ExtraAttackCharaBaseInf'),H:im.ptr(self.vt+16),P:native(im,'?show@Manager'),G:im.symbols['_animation']}
  self.calls=0;v=self.v=Uc(UC_ARCH_X86,UC_MODE_32);v.mem_map(im.base,(len(im.data)+4095)&~4095,UC_PROT_READ);v.mem_write(im.base,im.data);v.mem_protect(im.code_start,(im.code_end-im.code_start+4095)&~4095,UC_PROT_READ|UC_PROT_EXEC)
  v.mem_map(DATA,LIMIT,UC_PROT_READ|UC_PROT_WRITE);v.mem_map(STACK-65536,65536,UC_PROT_READ|UC_PROT_WRITE);v.mem_protect(self.addr[G]&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);v.mem_write(self.addr[G],word(M));self.write(M,bytes(0x1a00))
  self.blocks=set();self.events=[];v.hook_add(UC_HOOK_BLOCK,self._block)
  def watch(v,pc,size,which):
   cx=v.reg_read(CX);ev=(which,cx)if which!='submit' else (which,cx,get(self.read(v.reg_read(SP)+4,4)));self.events.append(ev)
  for n,tag in ((Q,'parent'),(H,'member'),(P,'submit')):v.hook_add(UC_HOOK_CODE,watch,tag,begin=self.addr[n],end=self.addr[n])

QUEUE_SIZE=0x22f4
def queue(r,j,code):
    orig=bytearray(r.randbytes(QUEUE_SIZE))
    for i in range(12):put(orig,28+520*i,code+100+i);put(orig,32+520*i,0)
    spot=(j//8)%12
    if j%8<7:
        put(orig,28+520*spot,-1 if j%8 in (0,1) else code)
        put(orig,32+520*spot,(0,0,0,1,59,60,65)[j%8])
    return bytes(orig)
def expected_queue(buf,id,pan,times,paths):
    out=bytearray(buf)
    for i in range(12):
        at=28+520*i;code=signed(get(out,at))
        if code<0:
            put(out,at,id);put(out,at+4,1);put(out,at+8,pan);put(out,0x1a88+24*id,times[id])
            paths['new']+=1;break
        if code==id:
            n=get(out,at+4)
            if n>=60:paths['full']+=1;break
            paths['limit'if n==59 else'append']+=1
            put(out,at+8+n*4,pan);put(out,at+4,n+1);break
    else:paths['no_row']+=1
    return bytes(out)

def run():
 cs={m:Run(m)for m in 'RAB'};N=192;history=Counter();dig={m:hashlib.sha256()for m in cs};cov={};static={};coverage={};addr=CH+0x4000
 for m,c in cs.items():
  c.q=0x625440 if m=='R'else c.img.symbols['_notice'];c.v.mem_protect(c.q&~4095,((c.q+QUEUE_SIZE+4095)&~4095)-(c.q&~4095),UC_PROT_READ|UC_PROT_WRITE)
  for h,name in ((0x418c90,'set_target'),(0x41bec0,'begin_spell')):
   c.ownvt=0x5a8fb0 if m=='R'else c.img.symbols['??_7EXSeiranInf@@6B@'];c.addr[h]=c.img.ptr(c.ownvt+(12 if h==0x418c90 else 16));check(c.addr[h]==(h if m=='R'else native(c.img,'?'+name+'@EXSeiranInf')),'native slot 3/4')
  dt=0x5c4e0a if m=='R'else c.img.symbols['_notice_descriptors']+10;c.ticks=struct.unpack('<h',c.read(dt+20*49,2))[0]
 for j in range(N):
  R=keyed(INPUT_SEED+'|genuine-seiran-state-transitions',str(j));phase=(0,0,0,1,17,MASK)[(j//8)%6];side=j%2;ob=bytearray(R.randbytes(0xe0));put(ob,0xdc,phase);put(ob,0xcc,side);put(ob,0x98,j//2%4);where=R.randbytes(12);buf=queue(R,j,49)
  for m,c in cs.items():
   put(ob,0,c.ownvt);c.write(CH,ob);c.write(addr,where);c.v.mem_write(c.q,buf);ref=bytearray(ob);event=Counter();qb=buf
   def timer():
    f=get(ref,0x98)
    if not f&1:put(ref,0x94,0);put(ref,0x98,f|1)
    for a,x0 in [(0x88,MASK),(0x8c,0),(0x90,0)]:put(ref,a,x0)
   for phase_no,h in enumerate((0x418c90,0x41bec0,0x418c90)):
    c.blocks.clear(); clobber=j+phase_no;args=(addr,)if h==0x418c90 else();rc=c.call(h,ecx=CH,args=args,clobber=clobber)
    if h==0x418c90 and get(ref,0xdc)==0:
     timer();ref[0x9c:0xa8]=where;put(ref,0xd8,10)
    if h==0x41bec0:
     timer();put(ref,0xd8,11);put(ref,0xdc,1);qb=expected_queue(qb,49,520 if side else -520,{49:c.ticks},event)
    check(not rc and c.read(CH,0xe0)==bytes(ref) and c.read(c.q,QUEUE_SIZE)==qb and c.read(addr,12)==where,'state queue or input '+str((j,m,h,mismatch(bytes(ref),c.read(CH,0xe0)))))
    size=134 if h==0x418c90 else 165;start=c.addr[h];off=cov.setdefault((h,m),set());off.update(i-start for a,n in c.blocks for i in range(a,a+n)if start<=i<start+size)
    dig[m].update(ref[4:]+qb)
   if m=='R':history.update(event);history['initial phase '+str(phase)]+=1
 for (h,m),v in cov.items():coverage.setdefault(hex(h),{})[m]=sorted(v)
 return dict(cases=N,calls=3*len(cs)*N,steps=['slot3 origin','slot4 enters phase1, queues side notice 49','slot3 must now preserve origin'],counts=history,coverage=coverage,digest={m:p.hexdigest()for m,p in dig.items()},scope='Original entries selected by actual vtable, all three native owner vtables direct; linked sound-request queue and full object verified in memory with no audio device.')
def evaluate(seed):
 global INPUT_SEED
 INPUT_SEED=seed
 return run()
if __name__=='__main__':print(json.dumps(evaluate(sys.argv[1])))
