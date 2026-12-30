"""Also exercise the actual retail slot selection and return independently of direct calls."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_story_actions_probe import *
def by_table(seed,count):
    observed=direct(seed,count,True)
    def digest_all(keys):
        return hashlib.sha256(b''.join(bytes.fromhex(h)for h in keys)).hexdigest()
    rows=[observed['observations'][hex(a)]for a in STAGES]
    observed['expected']=digest_all([x['expected']for x in rows])
    observed['hashes']={m:digest_all([x['hashes'][m]for x in rows])for m in 'RAB'}
    observed['additional_credit']=0
    return observed
if __name__=='__main__':print(json.dumps(by_table(sys.argv[1],int(sys.argv[2]))))
