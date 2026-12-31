"""All four declared native roots, replay prior three intact and new direct routine independently."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ref_laser_slots_probe as prior
import wk_dot_ref_laser_mode_probe as current
import bare,inspect_module,native_identity_v3 as ni
bare.mapped=inspect_module.mapped=ni.mapped
def run(seed,n,old_n):
 a=prior.run(seed,old_n);b=current.run(seed,n)
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))))
