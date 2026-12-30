"""Generation and group corrections against the original two-page operation."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_side_requests_page import *
def replay(seed,n):
    plan,cpus=start();dig={m:hashlib.sha256()for m in cpus};events=Counter()
    for c in cpus.values():open_menu(c)
    for j in range(n):
        correct=sample(seed,j);state,gl,j=correct
        wrong_group=paint(state[0],0x710,1-get(state[0],0x710))
        predicted=(wrong_group,*state[1:]),gl,j
        for m,c in cpus.items():
            def step(case):
                value=invoke_page(c,case);verify_page(case,value)
                dig[m].update(marker(value));return value
            guess=step(predicted);real=step(correct)
            check(get(guess[0][0][0],mark(4)+0x508)!=get(real[0][0][0],mark(4)+0x508),'wrong group not observable')
            stale=step(((*state[:2],guess[0][0][2],*state[3:]),gl,j))
            check(stale[0][0][12]!=real[0][0][12],'stale generation undetected')
            rerun=step(correct);check(rerun==real,'restore failed')
            if m=='R':expected=(guess,real,stale,rerun)
            check((guess,real,stale,rerun)==expected,'different sequence')
            events.update(['wrong_group','stale_generation','restored'])
    hashes={m:v.hexdigest()for m,v in dig.items()}
    check(len(set(hashes.values()))==1,'different checksums')
    return dict(summary=dict(roots=1,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),history=events,
        hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
