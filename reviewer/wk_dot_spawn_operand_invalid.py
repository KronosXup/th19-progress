import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_spawn_operand_probe import invalid
if __name__=='__main__':print(json.dumps(invalid(sys.argv[1],int(sys.argv[2]))))
