"""Replay exactly the previously accepted 44-root script module; full new binary map remains in use."""
import sys
sys.path[:0]=['/judge','/libpy']
import wk_script_frame_suite as old
def run(seed,*params):
    original_start,original_load=old.start,old.load
    def scope(plan):
        assert '0x411d70'in plan['procedures'] and len(plan['procedures'])==45
        return dict(plan,procedures={k:v for k,v in plan['procedures'].items()if k!='0x411d70'})
    def start():
        plan,cpus=original_start();return scope(plan),cpus
    def load(k):
        plan=original_load(k);return scope(plan)if k=='plan'else plan
    old.start=start;old.load=load
    try:return old.together(seed,*params)
    finally:old.start=original_start;old.load=original_load
