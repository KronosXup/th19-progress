import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity_v3,inspect_module,bare
inspect_module.mapped=native_identity_v3.mapped;bare.mapped=native_identity_v3.mapped
from wk_dot_strip_grid_probe import direct as previous
from wk_dot_native_mesh_template_probe import direct
if __name__=='__main__':
 seed=sys.argv[1];a=previous(seed,int(sys.argv[2]));b=direct(seed,int(sys.argv[3]));assert not set(a['observations'])&set(b['observations'])
 print(json.dumps(dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],previous=a['summary'])))
