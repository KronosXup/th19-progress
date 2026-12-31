import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity_v3,inspect_module,bare
inspect_module.mapped=native_identity_v3.mapped;bare.mapped=native_identity_v3.mapped
from wk_dot_strip_grid_replay import run
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
