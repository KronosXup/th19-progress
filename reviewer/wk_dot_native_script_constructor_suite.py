import sys,json
sys.path[:0]=['/judge','/libpy']
import native_identity,native_identity_v3,bare,inspect_module
native_identity.mapped=native_identity_v3.mapped;bare.mapped=native_identity_v3.mapped;inspect_module.mapped=native_identity_v3.mapped
import wk_script_frame_suite as oldest
import wk_dot_native_actor_retirement_suite as prior
from wk_dot_native_script_constructor_probe import direct
from bare import check,load
def together(seed,*params):
 a='0x411180';ss,ll=oldest.start,oldest.load;rr=prior.load
 def scope(q):
  check(a in q['procedures']and len(q['procedures'])==53,'whole actual register before old scope')
  return dict(q,procedures={h:v for h,v in q['procedures'].items()if h!=a})
 def start():q,w=ss();return scope(q),w
 def read(k):q=ll(k);return scope(q)if k=='plan'else q
 def prior_read(k):q=rr(k);return scope(q)if k=='plan'else q
 oldest.start=start;oldest.load=read;prior.load=prior_read
 try:x=prior.together(seed,*params[:-1])
 finally:oldest.start=ss;oldest.load=ll;prior.load=rr
 y=direct(seed,params[-1])
 check(set(y['observations'])=={a}and not set(x['observations'])&set(y['observations'])and set(x['observations'])|set(y['observations'])==set(load('plan')['procedures']),'whole actual old plus new constructor')
 return dict(prior={k:v for k,v in x.items()if k not in ('observations','differences')},observations=x['observations']|y['observations'],differences=x['differences']|y['differences'],summary={k:x['summary'][k]+y['summary'][k]for k in ('roots','cases','invocations','failures')})
if __name__=='__main__':print(json.dumps(together(sys.argv[1],*map(int,sys.argv[2:]))))
