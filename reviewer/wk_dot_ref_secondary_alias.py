"""Actual separate compiler default slot5 body, same original address (uncredited)."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_ref_secondary_probe import run
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),True)))
