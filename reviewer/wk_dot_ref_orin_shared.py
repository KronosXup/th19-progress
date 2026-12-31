"""Independently replay actual same original 416FC0 from distinct AuraOrinInf slot6 copy, uncredited."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_ref_orin_probe import run
if __name__=='__main__':
 z=run(sys.argv[1],int(sys.argv[2]),0,single=True);z['hashes']=z['observations']['0x416fc0']['hashes'];z['expected']=z['hashes']['R'];print(json.dumps(z))
