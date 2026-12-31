"""Six already sealed native entries plus actual Saki update; primary counts each entry once."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ref_secondary_suite as previous
import wk_dot_saki_decay_probe_v2 as saki
def run(seed,close,persist,nazrin,reimu,retire,default,frames):
 a=previous.run(seed,close,persist,nazrin,reimu,retire,default);b=saki.run(seed,frames)
 z=dict(summary={k:a['summary'][k]+b['summary'][k]for k in a['summary']},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],constructor=a['constructor'],constructors=a['constructors'],actual_native_constructors=a['actual_native_constructors'],actual_tables=a['actual_tables'],uncredited_alias=False,saki_constructors=b['constructors'],saki_scope=b['scope'])
 return z
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
