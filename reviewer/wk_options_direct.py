"""Settings save, directory write, volume state, and both genuine TaskInf slots."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_options_runtime import *
from wk_options_prior_tasks import direct as old_slots

def run(seed,n):
    earlier=old_slots(seed,196)
    check(earlier['summary']==dict(roots=2,cases=392,invocations=1176,failures=0) and not earlier['differences'],'old task slots')
    inputs=random.Random(seed+'|options')
    es=[OptionClient('independent',x)for x in 'RAB']
    observations=dict(earlier['observations'])
    for h,k,span in [(0x534650,'save',85),(0x401ba0,'path',104),(0x536cd0,'volume',130)]:
        counters=collections.Counter();sums={m:hashlib.sha256()for m in 'RAB'}
        if k=='volume':
            tests=[(lev,fx)for lev in range(101)for fx in (0,1,80,100)]
            tests+=[(inputs.randrange(101),inputs.randrange(101))for _ in range(96)]
            for e in es:e.prepare(0,'ok',bytes([0xac])*256)
        else:
            tests=[(('ok','partial','open-fail','false-full','false-short','cwd-fail')[j%6],inputs.randbytes(256))for j in range(n)]
        for i,pair in enumerate(tests):
            results=[]
            for e in es:
                if k=='volume':
                    e.service_order.clear()
                    value=e.test_volume(*pair)
                    check(not e.service_order,'unexpected Windows call')
                else:
                    x=e.file_case(i,pair[0],pair[1],k)
                    check(bytes(e.m.mem_read(DATA-32,32))==bytes(32)and bytes(e.m.mem_read(DATA+256,32))==bytes(32),'configuration guards')
                    value=(x,list(e.service_order),e.error)
                results.append(value)
                sums[e.mode].update(repr(value).encode())
            check(results[0]==results[1]==results[2],'write order, output, state or services differed '+str((h,i)))
            counters[(('audible'if pair[1] else 'muted')if k=='volume'else pair[0])]+=1
        dig={m:r.hexdigest()for m,r in sums.items()}
        coverage={}
        for e in es:
            seen=e.volume_coverage if k=='volume'else e.covers_extra['savecfg'if k=='save'else 'pathcfg']
            coverage[e.mode]=dict(body=span,covered=len(seen),offsets=sorted(seen))
        check(len(set(dig.values()))==1 and all(x['offsets']==list(range(span))for x in coverage.values()),'complete executed instruction coverage')
        observations[hex(h)]=dict(cases=len(tests),failures=0,same_observed_blocks=True,hashes=dig,expected=dig['R'],blocks=coverage,
             models=['Device volume notification']if k=='volume'else['Synthetic Windows file, heap, lock, and directory services'],paths=dict(counters))
    count=sum(x['cases']for x in observations.values())
    return dict(summary=dict(roots=5,cases=count,invocations=3*count,failures=0),observations=observations,differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
