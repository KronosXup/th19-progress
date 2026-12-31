import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_writable_bank_probe import virtual
if __name__=='__main__':print(json.dumps(virtual(sys.argv[1],int(sys.argv[2]))))
