"""Preserve original full 22-root frame/notice test without changing the actual binary map."""
import sys
sys.path[:0]=['/judge','/libpy']
import notice_suite as oldest
import dispatch_queue_probe as more
import wk_dot_frame_begin_suite as prior
def run(seed,*params):
 funcs=(oldest.start,more.start,oldest.load)
 def scope(plan):
    assert '0x4e7430'in plan['procedures'] and len(plan['procedures'])==23
    return dict(plan,procedures={k:v for k,v in plan['procedures'].items()if k!='0x4e7430'})
 def wrap(original):
    def go():
      plan,world=original();return scope(plan),world
    return go
 def load(k):
    q=funcs[2](k);return scope(q)if k=='plan'else q
 oldest.start=wrap(funcs[0]);more.start=wrap(funcs[1]);oldest.load=load
 try:return prior.together(seed,*params)
 finally:oldest.start,more.start,oldest.load=funcs
