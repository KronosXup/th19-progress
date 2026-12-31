"""Unchanged prior bows Nazrin behavior case generator and comparator in the exact new native object group."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_opposing_births_origin as native
from bare import *
import bows_probe as bo
CAT={'code':False,'entries':[37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,74,75,76,77,78,79,80,110,111,112,113,83,81,84,82,318,109,55,56,57,161,320,321,322,323,324,327,328,329,330],'stride':344,'symbol':'_trajectory_set','value_sha256':'dcd1430b981b4550707e196a4954598d6bd8a4f078fd0ab883eb9e857242811d','width':4}
OLD='b6dbbd1a74a2a4849687e637a6cd4d35'
def start():
 q=native.fixture_plan();q['anchors']['0x5c6650']=CAT;return q,{m:Raw(m,q)for m in 'RAB'}
def run(n):
 bo.TYPES={0x41af40:11};bo.start=start
 z=bo.run(OLD,n);z['historical_seed']=OLD;return z
if __name__=='__main__':print(json.dumps(run(int(sys.argv[2]))))
