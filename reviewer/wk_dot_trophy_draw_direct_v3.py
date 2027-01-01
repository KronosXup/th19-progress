"""Independent true registered raw draw callback, actual newly registered."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import bare
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from vendor_map_image_v1 import VendorMapImage
from native_identity_v3 import mapped as native_mapped
bare.Image=VendorMapImage;bare.mapped=native_mapped
def run(seed,count):
    plan,cpus=bare.start();root=0x55bf30
    for m,c in cpus.items():
        a=c.addr[root];check(c.img.read(a,16)==cpus['R'].img.read(root,16),'actual full registered draw callback')
        if m!='R':check(c.img.procs[a]==[('f_55bf30',6)]and min(x-a for x in c.img.starts if x>a)==16,'actual native draw callback body')
        c.writes=[]
        def watch(v,k,a,n,x,c):
            if STACK-65536<=a and a+n<=STACK:return
            c.writes.append((a,n,x))
        c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
    h={m:hashlib.sha256()for m in cpus}
    for j in range(count):
        rr=keyed(seed,'draw-real-'+str(j));data=rr.randbytes(1024)
        for m,c in cpus.items():
            c.write(DATA,data);c.writes.clear()
            q=c.call(root,rr.getrandbits(32) if False else DATA,args=(DATA+j%100,),pop=0,clobber=j)
            check(q==1 and c.read(DATA,len(data))==data and not c.writes,'actual draw callback no write and return1')
            h[m].update(data+word(q))
    blocks={m:c.seen(root,6)for m,c in cpus.items()};dig={m:x.hexdigest()for m,x in h.items()}
    check(blocks['R']==blocks['A']==blocks['B']and blocks['R']['covered']==6 and len(set(dig.values()))==1,'actual full callback coverage')
    return dict(summary=dict(roots=1,cases=count,invocations=3*count,failures=0),observations={hex(root):dict(cases=count,models=[],failures=0,hashes=dig,blocks=blocks,same_observed_blocks=True)},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
