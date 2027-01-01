import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_module,native_identity
inspect_module.mapped=native_identity.mapped
import activation_probe as legacy
import wk_dot_six_bomb_start as current
import wk_dot_bomb_cohort_starts as starts
def test(seed,n):
 current.ROLES=(0x53dc50,);starts.ROLES=(starts.SANAE,)
 legacy.FRESH=[0x53dc50];legacy.METHODS=[]
 legacy.initialize=current.connect
 return legacy.run_cases(seed,n)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
