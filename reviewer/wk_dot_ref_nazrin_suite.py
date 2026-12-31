"""All three declared native roots; independent actual new Nazrin activation and unchanged previous Reimu driver."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ref_nazrin_activation as new
import wk_dot_ref_aura_probe as old
def run(seed,n,geometry,close):
 a=new.run(seed,n);b=old.run(seed,geometry,close)
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],constructor=b['constructor'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))))
