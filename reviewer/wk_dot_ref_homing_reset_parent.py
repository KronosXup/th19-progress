import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_ref_homing_reset_probe import parent
if __name__=='__main__':print(json.dumps(parent(sys.argv[1],int(sys.argv[2]))))
