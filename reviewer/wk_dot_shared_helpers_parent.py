import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_shared_helpers_probe import small
if __name__=='__main__':print(json.dumps(small(sys.argv[1],int(sys.argv[2]),True)))
