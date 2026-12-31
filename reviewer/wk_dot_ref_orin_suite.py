"""Five registered native roots. Replay complete previous Reimu/Nazrin drivers and new Orin roots."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ref_orin_probe as current
import wk_dot_ref_nazrin_suite as previous
def run(seed,close,persist,nazrin,reimu,retire):
 a=current.run(seed,close,persist);b=previous.run(seed,nazrin,reimu,retire)
 return dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],constructor=b['constructor'],constructors=a['constructors'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*[int(v)for v in sys.argv[2:]])))
