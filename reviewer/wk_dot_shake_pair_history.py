"""Replay exact original official shifts cases without substituting fresh seeds."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_shake_pair_probe import run_shake
if __name__=='__main__':
 z=run_shake('c28a5b122c3e5eb8895c81cb932d792f',int(sys.argv[2]));z['historical_seed']='c28a5b122c3e5eb8895c81cb932d792f';print(json.dumps(z))
