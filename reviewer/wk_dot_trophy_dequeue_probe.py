"""Actual original deque front consumption, fully legal allocated map and proxy state."""
import sys,json,hashlib,struct
sys.path[:0]=['/judge','/libpy']
import bare
from bare import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from vendor_map_image_v1 import VendorMapImage
from native_identity_v3 import mapped as native_mapped
from gate133 import Image,scan,sha
bare.Image=VendorMapImage
bare.mapped=native_mapped
ROOT=0x40a8e0;ERASE=0x40a960
Q=DATA+0x600;PROXY=DATA+0x800;MAP=DATA+0x1000;BLOCKS=DATA+0x2000;SZ=0x4000
def run(seed,n):
    plan,cpus=bare.start()
    original=Image(Path('/reference/original.exe'))
    expected_helper=plan['anchors'][hex(ERASE)]
    for m,c in cpus.items():
        addr=c.addr[ERASE];check(c.img.read(addr,496)==original.read(ERASE,496)and sha(c.img.read(addr,496))==expected_helper['required_digest'],
              'actual full real erase helper (not separately scored)')
        if m!='R':
            binding=load('vendor-map-link-v1')['helper_observations'][m]
            hobs=binding['observation'];r=hobs['observed'][hex(addr)]
            retail=load('retail')
            check(hobs['artifact']==sha(Path('/artifacts/trial'+m+'/group.dll').read_bytes()) and hobs['observer']==retail['observer']
               and hobs['tool']==retail['tool'] and r['contiguous'] and r['n']==484 and r['ranges']==1,
               'actual independent full unscored helper body')
            check(c.img.procs[addr]==[('std::deque<int,std::pmr::polymorphic_allocator<int> >::erase',484)]
              and min(p-addr for p in c.img.starts if p>addr)==496,'actual complete original helper PDB/span')
        check(scan(c.img,addr,dict(length=484,span=496,fields=[],indirect=[]))==[],'actual real helper no hidden operands')
        c.writes=[];c.calls0=[]
        def watch(v,k,a,size,val,ctx):
            if STACK-65536<=a and a+size<=STACK:return
            ctx.writes.append((a-DATA,size,val&((1<<(8*size))-1)))
        def hit(v,a,n,ctx):ctx.calls0.append(a-ctx.addr[ERASE])
        c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
        c.v.hook_add(UC_HOOK_CODE,hit,c,begin=addr,end=addr)
    hashes={m:hashlib.sha256()for m in cpus};paths=collections.Counter() if 'collections'in globals()else None
    from collections import Counter
    paths=Counter();helper_seen={m:set()for m in cpus}
    for j in range(n):
        rng=keyed(seed,'actual-trophy-queue-dequeue-'+str(j));data=bytearray(rng.randbytes(SZ))
        cap=(8,16,32,64)[j%4];limit=cap*4
        off=rng.randrange(limit)
        sizes=(0,1,2,3,4,7,8,15,17,31,32,33,63,64,65,97)
        size=min(sizes[(j//4)%len(sizes)],limit)
        # The MSVC x86 deque val contains a real proxy pointer and power-of-two
        # block map, with four int elements per block. Valid state only.
        put(data,Q-DATA,DATA+0x400)
        put(data,Q-DATA+4,PROXY);put(data,Q-DATA+8,MAP)
        put(data,Q-DATA+12,cap);put(data,Q-DATA+16,off);put(data,Q-DATA+20,size)
        put(data,PROXY-DATA,Q+4);put(data,PROXY-DATA+4,0)
        for k in range(cap):put(data,MAP-DATA+4*k,BLOCKS+16*k)
        values=[]
        for k in range(size):
            val=(0,1,0x80000000,0xffffffff)[(j+k)%4]if k%3==0 else rng.getrandbits(32)
            values.append(val);idx=(off+k)&(limit-1)
            put(data,BLOCKS-DATA+4*idx,val)
        initial=bytes(data)
        for turns in range(1+(min(size+1,9) if j%4==0 else 0)):
            old_size=get(data,Q-DATA+20);old_offset=get(data,Q-DATA+16)
            observed_value=0 if old_size==0 else get(data,BLOCKS-DATA+4*(old_offset&(limit-1)))
            events=[]
            if old_size:
                put(data,Q-DATA+20,old_size-1);events.append((Q-DATA+20,4,old_size-1))
                new_off=old_offset+1 if old_size>1 else 0
                put(data,Q-DATA+16,new_off);events.append((Q-DATA+16,4,new_off&MASK))
                paths['nonempty']+=1;paths['single']+=int(old_size==1)
                paths['wrap']+=int((old_offset&(limit-1))==limit-1)
                paths['zero_value']+=int(observed_value==0)
            else:paths['empty']+=1
            arg=rng.getrandbits(32)
            for m,c in cpus.items():
                c.write(DATA,initial);c.writes.clear();c.calls0.clear()
                got=c.call(ROOT,Q,args=(arg,),clobber=j+turns)
                result=c.read(DATA,SZ)
                check(got==observed_value and result==bytes(data)and c.writes==events and len(c.calls0)==int(old_size!=0),
                      'actual true queue front return/map/proxy/ordered writes mismatch '+str((m,j,turns,got,observed_value,c.writes,events)))
                hashes[m].update(result+word(got)+repr(events).encode())
            initial=bytes(data);paths['total']+=1
            if turns:paths['repeated']+=1
    blocks={};actual_helper={}
    for m,c in cpus.items():
        start=c.addr[ERASE];local=sorted((a-start,sz)for a,sz in c.blocks if start<=a and a+sz<=start+484)
        actual_helper[m]=dict(blocks=local,covered=len({n for k,sz in local for n in range(k,k+sz)}),body=484)
        blocks[m]=c.seen(ROOT,128,allow=[(ERASE,484)])
    check(blocks['R']==blocks['A']==blocks['B'] and actual_helper['R']==actual_helper['A']==actual_helper['B'],'actual original exact root/helper control blocks')
    check(all(paths[k]>0 for k in ('nonempty','single','wrap','zero_value','empty','repeated')),'actual all relevant legal queue cases')
    digests={m:h.hexdigest()for m,h in hashes.items()};check(len(set(digests.values()))==1,'actual all state hashes')
    # The two-byte null-receiver branch is unreachable with a valid deque.
    check(all(v['covered']==126 for v in blocks.values()),'actual valid receiver coverage')
    obs=dict(cases=paths['total'],models=[],paths=dict(paths),failures=0,hashes=digests,expected=digests['R'],blocks=blocks,same_observed_blocks=True,
             restrictions='Valid x86 PMR deque receiver with consistent map, proxy and block allocation; actual front erase and full memory/write order; original unreachable null-receiver branch not claimed.')
    return dict(summary=dict(roots=1,cases=paths['total'],invocations=3*paths['total'],failures=0),
        observations={hex(ROOT):obs},differences={},helper_full_raw=expected_helper['required_digest'],actual_helper_front_blocks=actual_helper)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))

