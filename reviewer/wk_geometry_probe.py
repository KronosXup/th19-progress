"""Read-only caller, allocator ledger and rewind checks for the supplied resource module."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_resource_probe import *
if __name__=='__main__':
    check(sys.argv[3]in ('history','direct'),'probe mode')
    print(json.dumps((history if sys.argv[3]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
