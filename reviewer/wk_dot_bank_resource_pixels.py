"""Independent packed-pixel oracle with guarded arenas and actual caller-cleaned ABI."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
ROOTS=(0x4cfcd0,0x4cfd10,0x4cfd50)
BITS=((2,3,3,8),(4,4,4,4),(5,5,5,1))
def direct(seed,n):
    spec,world=start();data=DATA+0x600;dst=data+20;pix=data+57;counter=data+75;size=112
    for c in world.values():
        c.writes=[]
        def mark(v,op,p,s,value,c):c.writes.append((p-data,s,value&MASK))
        c.v.hook_add(UC_HOOK_MEM_WRITE,mark,c,begin=DATA,end=DATA+LIMIT-1)
    observations={};issues={};invocations=0
    for h,bs in zip(ROOTS,BITS):
        key=hex(h);length=spec['procedures'][key]['length'];r=keyed(seed,key+'/pixel')
        hist=dict(skipped_null=0,skipped_transparent=0,accumulated=0,count_wrap=0,component_wrap=0)
        seen_px=set();seen_alpha=set();start_calls={m:c.calls for m,c in world.items()};hashes={m:hashlib.sha256()for m in world}
        # Boundary values, all individual bit transitions and seeded extended input.
        fixed=[0,65535,1,32768,65534,32767]+[1<<i for i in range(16)]+[65535^(1<<i) for i in range(16)]
        alpha_shift=sum(bs[:3]);alpha_mask=(1<<bs[3])-1
        fixed += [(a<<alpha_shift)|rgb for a in (0,1,alpha_mask) for rgb in (0,1,(1<<alpha_shift)-1)]
        for j in range(n):
            p=fixed[j//3] if j<3*len(fixed) else r.randrange(65536);seen_px.add(p)
            null=(j%3==0) if j<3*len(fixed) else j%19==0
            vals=[MASK-r.randrange(1<<b) if j%4==1 else r.getrandbits(32) for b in bs[2::-1]]
            count=MASK if j%4==1 else r.getrandbits(32)
            a=(p>>alpha_shift)&alpha_mask;seen_alpha.add(a)
            blue=p&((1<<bs[0])-1);green=(p>>bs[0])&((1<<bs[1])-1);red=(p>>(bs[0]+bs[1]))&((1<<bs[2])-1)
            v=(red,green,blue);initial=bytearray(r.randbytes(size))
            initial[20:32]=struct.pack('<III',*vals);initial[57:59]=struct.pack('<H',p);initial[75:79]=word(count)
            expected=bytearray(initial);writes=[]
            if null:hist['skipped_null']+=1
            elif not a:hist['skipped_transparent']+=1
            else:
                hist['accumulated']+=1;hist['count_wrap']+=count==MASK
                hist['component_wrap']+=any(x+y>MASK for x,y in zip(vals,v))
                sums=[(x+y)&MASK for x,y in zip(vals,v)]
                expected[20:32]=struct.pack('<III',*sums);expected[75:79]=word(count+1)
                writes=sorted([(20+4*i,4,s)for i,s in enumerate(sums)]+[(75,4,(count+1)&MASK)])
            old=None
            for m,c in world.items():
                c.write(data,initial);c.writes.clear();c.call(h,ecx=0 if null else dst,edx=pix,args=(counter,),pop=0,clobber=j,limit=100)
                actual=c.read(data,size);writes_actual=sorted(c.writes);result=(actual,writes_actual)
                if m=='R':
                    check(actual==expected and writes_actual==writes, f'original independently computed value/write set {key} case {j}: {writes_actual} expected {writes}')
                    old=result
                if result!=old:
                    q=issues.setdefault(key,{}).setdefault(m,dict(first=j,failures=0));q['failures']+=1
                hashes[m].update(actual+repr(writes_actual).encode())
        counts={m:c.calls-start_calls[m]for m,c in world.items()};blocks={m:c.seen(h,length) for m,c in world.items()}
        dig={m:x.hexdigest()for m,x in hashes.items()};invocations+=sum(counts.values())
        observations[key]=dict(cases=n,paths=hist,unique_pixels=len(seen_px),unique_alpha=len(seen_alpha),hashes=dig,expected=dig['R'],blocks=blocks,measured_calls=counts,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=len(issues.get(key,{})),models=['integer channel sums and count, zero alpha and null accumulator, no service substitution'])
    return dict(observations=observations,summary=dict(roots=3,cases=n*3,invocations=invocations,failures=len(issues)),differences=issues)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
