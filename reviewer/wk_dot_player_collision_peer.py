"""Direct full-byte coverage of the uncredited shield and true circle parent with independent inputs."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_player_collision_probe import direct,GOALS
def run(seed,n):
    r=direct(seed+'|uncredited shield and parent',n,selection={GOALS[0],GOALS[2]})
    return dict(summary=r['summary'],differences=r['differences'],details=r['observations'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
