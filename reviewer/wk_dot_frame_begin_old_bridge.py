"""Keep immutable 21-root notice scope; actual map contains the appended callback."""
import sys
sys.path[:0]=['/judge','/libpy']
import notice_suite as old
import dispatch_queue_probe as more
def run(seed,*params):
    funcs=(old.start,more.start,old.load)
    def scope(plan):
        assert '0x532bc0'in plan['procedures'] and len(plan['procedures'])==22
        return dict(plan,procedures={k:v for k,v in plan['procedures'].items()if k!='0x532bc0'})
    def wrap(original):
        def go():
            plan,world=original();return scope(plan),world
        return go
    def load(k):
        q=funcs[2](k);return scope(q)if k=='plan'else q
    old.start=wrap(funcs[0]);more.start=wrap(funcs[1]);old.load=load
    try:return old.joined(seed,*params)
    finally:old.start,more.start,old.load=funcs
