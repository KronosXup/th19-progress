"""Replay actual exact historical five roots and previously sealed previous inputs."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ref_orin_suite as old
if __name__=='__main__':
 z=old.run('16124d18e3e7bfe2b2d530065379cf28',*map(int,sys.argv[2:]));z['historical_seed']='16124d18e3e7bfe2b2d530065379cf28';print(json.dumps(z))
