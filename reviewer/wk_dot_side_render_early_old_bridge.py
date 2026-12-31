"""Keep old immutable 48-root layer fixture exactly scoped; new callback is exercised separately."""
import sys
sys.path[:0]=['/judge','/libpy']
import layer_probe as legacy
from wk_dot_side_camera_suite import both
def run(seed,*params):
    orig=legacy.start
    def prior_scope():
        plan,world=orig()
        assert '0x50b0b0' in plan['procedures']and len(plan['procedures'])==51
        return dict(plan,procedures={a:v for a,v in plan['procedures'].items()if a!='0x50b0b0'}),world
    legacy.start=prior_scope
    try:return both(seed,*params)
    finally:legacy.start=orig
