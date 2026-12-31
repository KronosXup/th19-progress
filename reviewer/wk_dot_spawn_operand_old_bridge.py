"""Keep the exact previous 45-root observation scope while actual map includes the new pair."""
import sys
sys.path[:0]=['/judge','/libpy']
import wk_script_frame_suite as oldest
import wk_dot_drop_reset_suite as previous
def run(seed,*params):
    ss,ll=oldest.start,oldest.load
    def scope(q):
        assert {'0x50d140','0x50d230'}<=set(q['procedures'])and len(q['procedures'])==47
        return dict(q,procedures={k:v for k,v in q['procedures'].items()if k not in ('0x50d140','0x50d230')})
    def start():
        q,world=ss();return scope(q),world
    def load(k):
        q=ll(k);return scope(q)if k=='plan'else q
    oldest.start=start;oldest.load=load
    try:return previous.together(seed,*params)
    finally:oldest.start,oldest.load=ss,ll
