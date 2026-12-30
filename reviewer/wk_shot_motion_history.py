"""Roll back the native shot and animation lists from the scheduler and all 18 card callers."""
import sys
sys.path[:0]=['/judge','/libpy']
import launch_history
from bare import *
def verify_history(seed,n):
    x=launch_history.run(seed,n)
    check(not x['differences']and len(set(x['hashes'].values()))==1 and
        len(x['paths'])==20 and set(x['paths'].values())=={n},'missing command rewind')
    return dict(x,expected=x['hashes']['R'],history=x['paths'],additional_credit=0)
if __name__=='__main__':print(json.dumps(verify_history(sys.argv[1],int(sys.argv[2]))))
