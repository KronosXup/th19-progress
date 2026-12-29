"""Measure actual cursor lookup and release, independently of parent block caches. No new credit."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_actor_probe import support,json
if __name__=='__main__':print(json.dumps(support(sys.argv[1],int(sys.argv[2]))))
