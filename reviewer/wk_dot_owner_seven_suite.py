"""Historical original eleven roots and actual owner eight roots."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_opposing_births_suite as previous
import wk_dot_owner_seven_runtime as extra
def run(seed,*args):
 a=previous.run(seed,*args);b=extra.run(seed)
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],previous=a,owner=b)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
