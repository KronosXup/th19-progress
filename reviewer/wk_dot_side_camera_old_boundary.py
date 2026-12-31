"""Run the historical layer fixture with the same explicitly modeled callee boundary.
Old implementations had empty prepare and submit methods. In the new real
context, trap those same two terminals on also A/B solely for the historical
scope. The new direct/chain probes separately run their actual implementations.
The old fixture and expected values are unchanged."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import layer_probe as legacy
def run(seed,a,b):
    base_start=legacy.start;base_setup=legacy.setup
    def begin():
        plan,world=base_start();q=dict(plan,procedures={h:v for h,v in plan['procedures'].items()if h not in ('0x405690','0x4cc030')})
        check(len(q['procedures'])==48,'historical scope')
        return q,world
    def setup(c):
        base_setup(c)
        if c.mode=='R':return
        def boundary(v,p,n,key):
            sp=v.reg_read(SP);c.v.reg_write(AX,0);c.v.reg_write(SP,sp+4+(8 if key==legacy.PREPARE else 4));c.v.reg_write(IP,get(c.read(sp,4)))
        for key in (legacy.PREPARE,legacy.SUBMIT):
            at=c.addr[key];c.v.hook_add(legacy.UC_HOOK_CODE,boundary,key,begin=at,end=at)
    legacy.start=begin;legacy.setup=setup
    try:return legacy.test(seed,a,b)
    finally:legacy.start=base_start;legacy.setup=base_setup
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
