import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_contact_prior23 as previous
def test(seed,earlier_seed,*params):
 return previous.test(earlier_seed,*params)
if __name__=='__main__':print(json.dumps(test(sys.argv[1],sys.argv[2],*(int(x)for x in sys.argv[3:]))))
