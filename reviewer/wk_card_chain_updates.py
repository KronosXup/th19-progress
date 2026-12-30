"""Animation lifecycle and effect-sequence diagnostics in the same combined build."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_card_chain_panel
import wk_card_chain_scene

def direct(seed,n):
    groups=[wk_card_chain_panel.direct(seed,n),wk_card_chain_scene.direct(seed,n)]
    obs={};diffs={}
    for group in groups:
        check(not set(obs).intersection(group['observations']),'duplicate animation root')
        obs.update(group['observations']);diffs.update(group['differences'])
    check(set(obs)=={'0x40cdb0','0x4db750','0x4eba70','0x4ebe70','0x527e40'},'missing progress root')
    return dict(summary={k:sum(x['summary'][k]for x in groups)for k in ('roots','cases','invocations','failures')},
                observations=obs,differences=diffs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
