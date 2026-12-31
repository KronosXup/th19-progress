"""Exact sealed 1199 behavior retained independently."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_opposing_births_suite as previous
OLD='f5c2e457f2b05be34c124a9c1919e6c5'
if __name__=='__main__':
 z=previous.run(OLD,*map(int,sys.argv[2:]));z['historical_seed']=OLD;print(json.dumps(z))
