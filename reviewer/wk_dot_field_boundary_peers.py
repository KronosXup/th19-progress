import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_field_boundary_probe import run
def execute(seed,n):
    t=run(seed+'|uncredited fixed bounds',n,(0x4f6000,0x4f6080))
    return dict(summary=t['summary'],differences=t['differences'],details=t['observations'],scope='Two actual physical 128-byte windows; separate original catalog rejects retained, no score.')
if __name__=='__main__':print(json.dumps(execute(sys.argv[1],int(sys.argv[2]))))
