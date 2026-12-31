import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_stage_mesh_probe import direct as previous
from wk_dot_card_visual_slot_probe import direct
def together(seed,*params):
 a=previous(seed,params[0]);b=direct(seed,params[1]);assert not set(a['observations'])&set(b['observations'])
 return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
