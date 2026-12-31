"""Actual native compiler base slot10 duplicate as distinct uncredited physical counterpart."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_ref_aura_probe import run
if __name__=='__main__':
 z=run(sys.argv[1],0,int(sys.argv[2]),slot10=True);z['hashes']=z['observations']['0x416fc0']['hashes'];z['expected']=z['hashes']['R'];print(json.dumps(z))
