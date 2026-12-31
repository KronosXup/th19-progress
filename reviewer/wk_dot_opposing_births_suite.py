"""Independent exact native four-role births plus existing 7-root native group."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ran_draw_suite as previous
import wk_dot_opposing_births_origin as birth
def run(seed,close,persist,nazrin,reimu,retire,default,frames,starts):
 a=previous.run(seed,close,persist,nazrin,reimu,retire,default,frames);b=birth.run(seed,starts)
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],previous=a,birth=b)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
