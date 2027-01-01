"""Genuine TaskInf native pause/resume slots, two independent task pointers."""
import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module,bare,native_identity_v3
from vendor_map_settings_image_v6 import SettingsVendorMapImage
inspect_module.mapped=native_identity_v3.mapped
bare.mapped=native_identity_v3.mapped
bare.Image=SettingsVendorMapImage
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
OWNER=DATA+0x1000;T1=DATA+0x1100;T2=DATA+0x1140;R=0x5a7290;D=0x402410
H={0x402440:(1,True),0x402460:(2,False)}
def direct(seed,n):
 p,cs=start();obs={};diff={};allcalls=0
 for h,(slot,disable)in H.items():
  digest={m:hashlib.sha256()for m in cs};writes={m:hashlib.sha256()for m in cs};cover={m:set()for m in cs};bad=[];paths=Counter();hooks={}
  for m,c in cs.items():
   a=c.addr[h];t=c.addr[R]
   check(c.img.ptr(t+4*slot)==a and t+4*slot in c.img.reloc and c.img.ptr(t)==c.addr[D],'actual native base task table')
   def hit(v,pc,k,ctx):
    mode,start=ctx;cover[mode].update(range(pc-start,pc-start+k))
   hooks[m]=c.v.hook_add(UC_HOOK_CODE,hit,(m,a),begin=a,end=a+22)
  for j in range(n):
   rng=keyed(seed,'task-direct/'+hex(h)+'/'+str(j));raw=rng.randbytes(0x20);a=rng.randbytes(0x40);b=rng.randbytes(0x40)
   ptr=[(0,0),(T1,0),(0,T2),(T1,T2),(T2,T1),(T1,T1),(T2,T2)][j%7];f=[0,1,2,MASK,0x80000000,0x7fffffff,rng.randrange(2**32)]
   a=paint(a,4,f[(j//7)%len(f)]);b=paint(b,4,f[(j//13)%len(f)])
   for m,c in cs.items():
    c.write(OWNER,raw);c.write(T1,a);c.write(T2,b);r=c.call(D,ecx=OWNER,args=(0,),clobber=j);check(r==OWNER and get(c.read(OWNER,4))==c.addr[R],'actual base destructor establishes genuine vtable')
    c.write(OWNER+8,word(ptr[0])+word(ptr[1]));before=paint(c.read(OWNER,0x20),0,R)
    def observe(v,k,pc,n,value,_):
     if T1<=pc<T2+0x40:trace.append((pc,n,value&((1<<(8*n))-1)))
    from unicorn import UC_HOOK_MEM_WRITE
    trace=[];wh=c.v.hook_add(UC_HOOK_MEM_WRITE,observe,begin=T1,end=T2+0x3f)
    rv=c.call(h,ecx=OWNER,clobber=j);c.v.hook_del(wh);actual=(paint(c.read(OWNER,0x20),0,R),c.read(T1,0x40),c.read(T2,0x40),trace,rv)
    e=[bytearray(a),bytearray(b)];expected=[]
    for x in ptr:
     if x:
      y=e[int(x==T2)];v=get(y,4);v=v|2 if disable else v&~2;put(y,4,v);expected.append((x+4,4,v))
    check(actual[0]==before and actual[1]==bytes(e[0])and actual[2]==bytes(e[1])and actual[3]==expected,'actual two flags written in native slot and exact order')
    sample=b''.join(actual[:3])+word(rv);digest[m].update(sample);writes[m].update(repr(trace).encode())
    if m=='R':ref=(sample,trace);paths[str(j%7)]+=1
    elif ref!=(sample,trace):bad.append([m,j])
  for m,c in cs.items():c.v.hook_del(hooks[m])
  b={m:dict(body=23,covered=len(v),offsets=sorted(v))for m,v in cover.items()};check(all(a==b['R'] and a['covered']==23 for a in b.values()),'actual entire native code')
  v={m:x.hexdigest()for m,x in digest.items()};w={m:x.hexdigest()for m,x in writes.items()};check(len(set(w.values()))==1,'same physical flag writes')
  obs[hex(h)]=dict(cases=n,failures=len(bad),same_observed_blocks=True,hashes=v,expected=v['R'],blocks=b,models=[],paths=dict(paths),writes=w)
  if bad:diff[hex(h)]=bad[0]
 allcalls=sum(c.calls for c in cs.values())
 return dict(summary=dict(roots=2,cases=2*n,invocations=6*n,failures=sum(v['failures']for v in obs.values())),observations=obs,differences=diff,actual_base_destructor_calls=allcalls-6*n)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
