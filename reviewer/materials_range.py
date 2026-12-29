"""Check live 4CA0E0 calls and invalid texture banks without executing a host exception."""
import sys
sys.path[:0]=['/judge','/libpy']
from materials_probe import *
class RangeReached(Exception):pass
def run(seed,count):
    stage=exercise(seed,count,(STAGE,))
    check(not stage['differences'],'uncredited stage mismatch')
    plan,cpus=start();r=keyed(seed,'bad-bank');stats=Counter()
    hs={m:hashlib.sha256()for m in cpus}
    def reject(v,p,n,c):
        check(v.reg_read(IP)==c.addr[0x4027a0],'wrong destination')
        v.emu_stop()
        raise RangeReached()
    for c in cpus.values():
        setup(c);c.allowed=[]
        p=c.addr[0x4027a0];c.v.hook_add(UC_HOOK_CODE,reject,c,begin=p,end=p)
    for j in range(count):
        st,q=new(r,j,LOOKUP)
        group=r.choice([64,65,128,255,0x7fffff,0x800000,0xffffff])
        id=(group<<8)|r.randrange(256)
        stats['negative' if signed(id)<0 else'past_end']+=1
        for m,c in cpus.items():
            load_state(c,st)
            try:c.call(LOOKUP,ecx=ANM,args=(id,),clobber=j)
            except RangeReached:
                check(c.v.reg_read(IP)==c.addr[0x4027a0]and not c.bad and current(c)==st and not c.events,'error changed data')
                hs[m].update(word(id))
            else:raise ValueError('out-of-range identifier accepted')
    item=stage['observations'][hex(STAGE)]
    check(set(item['hashes'].values())=={item['expected']},'lost stage output')
    for m,v in hs.items():v.update(item['hashes'][m].encode())
    out={m:v.hexdigest()for m,v in hs.items()}
    return dict(summary=dict(roots=2,cases=2*count,invocations=6*count,failures=0,additional_credit=0),
             history=stats|Counter(item['paths']),hashes=out,expected=out['R'],differences={},
             domain='Out-of-range stops at the declared failure boundary. No native error handler runs. 4CA0E0 is uncredited due to a mixed original interval.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
