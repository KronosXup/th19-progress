import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_card_visual_slot_suite import together as olddraw
from wk_dot_card_draw_chain_probe import direct
from bare import check,load
def complete(seed,*params):
 a=olddraw(seed,*params[:-1]);b=direct(seed,params[-1])
 check(set(b['observations'])=={'0x4dd680'}and not set(a['observations'])&set(b['observations']) and set(a['observations'])|set(b['observations'])==set(load('plan')['procedures']),'all roots retained')
 return dict(prior={k:v for k,v in a.items()if k not in ('observations','differences')},observations=a['observations']|b['observations'],differences=a['differences']|b['differences'],summary={k:a['summary'][k]+b['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(complete(sys.argv[1],*map(int,sys.argv[2:]))))
