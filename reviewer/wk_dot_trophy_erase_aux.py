"""Independent real unscored erase-helper range operation checks."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
import bare
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from vendor_map_image_v1 import VendorMapImage
from native_identity_v3 import mapped as native_mapped
from gate133 import Image,scan,sha
from collections import Counter
bare.Image=VendorMapImage;bare.mapped=native_mapped
ERASE=0x40a960;Q=DATA+0x600;PROXY=DATA+0x800;MAP=DATA+0x1000;BLOCKS=DATA+0x2000;OUT=DATA+0x3900;N=0x4000
def run(seed,count):
    plan,cpu=bare.start();orig=Image(Path('/reference/original.exe'));anchor=plan['anchors'][hex(ERASE)]
    for m,c in cpu.items():
        a=c.addr[ERASE]
        check(c.img.read(a,496)==orig.read(ERASE,496)and sha(c.img.read(a,496))==anchor['required_digest'],
            'unscored actual complete raw helper')
        if m!='R':
            binding=load('vendor-map-link-v1')['helper_observations'][m];obs=binding['observation'];z=obs['observed'][hex(a)]
            check(obs['artifact']==sha(Path('/artifacts/trial'+m+'/group.dll').read_bytes())and z['contiguous']and z['n']==484 and z['ranges']==1
               and c.img.procs[a]==[('std::deque<int,std::pmr::polymorphic_allocator<int> >::erase',484)]
               and min(t-a for t in c.img.starts if t>a)==496,'actual independent complete helper extent')
        check(scan(c.img,a,dict(length=484,span=496,fields=[],indirect=[]))==[],'actual root helper without hidden references')
        c.writes=[]
        def hook(v,k,a,size,val,ctx):
            if STACK-65536<=a and a+size<=STACK:return
            ctx.writes.append((a-DATA,size,val&((1<<(8*size))-1)))
        c.v.hook_add(UC_HOOK_MEM_WRITE,hook,c)
    hashes={m:hashlib.sha256()for m in cpu};paths=Counter()
    for j in range(count):
        rng=keyed(seed+'|independent-helper-range','valid-pmr-erase-'+str(j));data=bytearray(rng.randbytes(N))
        cap=(8,16,32,64)[j%4];size=min((0,1,2,3,4,7,8,15,17,31,32,33,63,64,65,97)[(j//4)%16],cap*4)
        off=rng.randrange(cap*4);mask=cap*4-1
        put(data,Q-DATA,DATA+0x400);put(data,Q-DATA+4,PROXY);put(data,Q-DATA+8,MAP);put(data,Q-DATA+12,cap)
        put(data,Q-DATA+16,off);put(data,Q-DATA+20,size);put(data,PROXY-DATA,Q+4);put(data,PROXY-DATA+4,0)
        for i in range(cap):put(data,MAP-DATA+4*i,BLOCKS+16*i)
        values=[rng.getrandbits(32)for i in range(size)]
        for i,n in enumerate(values):put(data,BLOCKS-DATA+4*((off+i)&mask),n)
        typ=j%7
        if typ==0:start=end=rng.randrange(size+1)
        elif typ==1:start=0;end=min(size,1+j%7)
        elif typ==2:start=max(0,size-1-j%7);end=size
        elif typ==3:start=0;end=size
        elif typ==4:start=size//3;end=size*2//3
        elif typ==5:start=rng.randrange(size+1);end=rng.randrange(start,size+1)
        else:start=size//2;end=min(size,start+1)
        want=values[:start]+values[end:]
        cases={}
        for m,c in cpu.items():
            c.write(DATA,bytes(data));c.writes.clear()
            res=c.call(ERASE,Q,args=(OUT,PROXY,0,off+start,PROXY,0,off+end),pop=7,clobber=j)
            actual=c.read(DATA,N);new_off=get(actual,Q-DATA+16);new_size=get(actual,Q-DATA+20)
            check(new_size==len(want) and res==OUT and tuple(get(actual,OUT-DATA+4*i)for i in range(3))==(PROXY,0,new_off+start),
                 'actual real range return iterator')
            logical=[get(actual,BLOCKS-DATA+4*((new_off+i)&mask))for i in range(new_size)]
            check(logical==want,'actual real range logical queue result')
            cases[m]=(actual,list(c.writes))
            hashes[m].update(actual+repr(c.writes).encode())
        check(cases['R']==cases['A']==cases['B'],'actual complete original range state/ordered memory writes')
        paths['empty_range']+=int(start==end);paths['front']+=int(start==0 and end>start);paths['back']+=int(end==size and end>start)
        paths['middle']+=int(0<start<end<size);paths['wrap']+=int(off+size>cap*4);paths['removed']+=end-start
    blocks={m:c.seen(ERASE,484)for m,c in cpu.items()};dig={m:h.hexdigest()for m,h in hashes.items()}
    check(blocks['R']==blocks['A']==blocks['B']and len(set(dig.values()))==1 and all(paths.values()),'actual old helper path states')
    check(450<=blocks['R']['covered']<=484,'actual legal range helper coverage')
    return dict(summary=dict(roots=1,cases=count,invocations=3*count,failures=0),observations={hex(ERASE):dict(cases=count,models=[],paths=dict(paths),failures=0,hashes=dig,expected=dig['R'],blocks=blocks,same_observed_blocks=True)},differences={},unscored_helper_sha=anchor['required_digest'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))

