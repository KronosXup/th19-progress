"""Five previously sealed real native roots and one shared callback, direct counts only."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ref_orin_suite as old
import wk_dot_ref_secondary_probe as new
def run(seed,close,persist,nazrin,reimu,retire,default):
 a=old.run(seed,close,persist,nazrin,reimu,retire);b=new.run(seed,default)
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],constructor=a['constructor'],constructors=a['constructors'],actual_native_constructors=b['actual_native_constructors'],actual_tables=b['actual_tables'],uncredited_alias=False)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
