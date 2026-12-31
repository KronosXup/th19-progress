import sys,runpy
sys.path[:0]=['/judge','/libpy']
import native_identity,native_identity_v3,bare,inspect_module
native_identity.mapped=native_identity_v3.mapped;bare.mapped=native_identity_v3.mapped;inspect_module.mapped=native_identity_v3.mapped
if __name__=='__main__':runpy.run_module('wk_dot_native_actor_v2_parent_fixed',run_name='__main__')
