"""Exact prior official six-root seed."""
import sys,json
sys.path[:0]=["/judge","/libpy"]
import wk_dot_ref_secondary_suite as previous
if __name__=="__main__":
 z=previous.run('836113bb7c1b4a8e11f9ae5124eb4261',*map(int,sys.argv[2:]));z["historical_seed"]='836113bb7c1b4a8e11f9ae5124eb4261';print(json.dumps(z))
