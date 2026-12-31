import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity,inspect_module,bare
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
from wk_dot_stage_mesh_probe import replay
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
