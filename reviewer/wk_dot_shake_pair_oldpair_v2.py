"""Repeat the unchanged historical reward inputs on the complete actual pair compilation."""
import sys,json
sys.path[:0]=["/judge","/libpy"]
from wk_dot_shake_pair_suite_v2 import joint
if __name__=="__main__":
 z=joint('51acd9a10c5dc0844d1d6c7198c8cb5f',*map(int,sys.argv[2:]),0);z["historical_seed"]='51acd9a10c5dc0844d1d6c7198c8cb5f';print(json.dumps(z))
