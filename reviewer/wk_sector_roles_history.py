"""Expose the unmodified reference-side replay digest and the four failed-restore controls."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_yachie_wave_history import history,check,json
def compare(seed,n):
    r=history(seed,n)
    check(r['hashes']['R']==r['hashes']['A']==r['hashes']['B']and not r['differences'],'history')
    return dict(r,expected=r['hashes']['R'],additional_credit=0,history=r['controls'])
if __name__=='__main__':print(json.dumps(compare(sys.argv[1],int(sys.argv[2]))))
