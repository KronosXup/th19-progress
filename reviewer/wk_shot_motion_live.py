"""Compare the path from each card through the true scheduler and launch, using the pinned listener tables."""
import sys
sys.path[:0]=['/judge','/libpy']
from launch_listener_probe import live,check,json
def run(seed,count):
    v=live.exercise(seed,count,'all')
    check(not v['differences']and not v['summary']['failures']and len(set(v['hashes'].values()))==1,'shot sequence')
    group=v['extent']['0x4de910']
    check(group['R']==group['A']==group['B']and group['R']['covered']==337 and v['paths']['listener']>0,'scheduler or listeners')
    return dict(v,expected=v['hashes']['R'],additional_credit=0)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
