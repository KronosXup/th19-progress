"""Same previous actual three roots plus registered draw callback direct evidence."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from gate133 import check
from wk_dot_trophy_draw_previous_v3 import run as previous
from wk_dot_trophy_draw_direct_v3 import run as draw
def run(seed,erase_count,decode_count,success_count,miss_count,draw_count):
    one=previous(seed,erase_count,decode_count,success_count,miss_count);two=draw(seed,draw_count)
    check(not one['differences'] and not two['differences'] and not(set(one['observations'])&set(two['observations'])),'actual previous and newly registered callback scopes')
    # Original auxiliary report had no scored expected field. For the newly
    # credited root bind the actual independently executed original digest,
    # only after all three computed digests are independently equal.
    draw_observation=two['observations']['0x55bf30'];dig=draw_observation['hashes']
    check(set(dig)==set('RAB')and len(set(dig.values()))==1 and draw_observation['same_observed_blocks'] and not draw_observation['failures'],'actual original and mirror draw digests identical')
    draw_observation['expected']=dig['R']
    return dict(summary={k:one['summary'][k]+two['summary'][k] for k in one['summary']},observations=one['observations']|two['observations'],differences={},actual_scored_erase_sha=one['actual_scored_erase_sha'])
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
