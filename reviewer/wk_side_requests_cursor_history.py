"""A two-tick sequence with wrong occupancy and stale generation controls.
Each image predicts, restores and re-executes its own buffers and queues."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_side_requests_cursor import *
def replay(seed,n):
    plan,cpus=start();dig={m:hashlib.sha256()for m in cpus};events=Counter()
    for c in cpus.values():
        setup_task(c)
        def entry(v,p,size,client):client.frame_entry=v.reg_read(SP)
        for a in (CALLBACK,TICK):
            p=c.addr[a];c.v.hook_add(UC_HOOK_CODE,entry,c,begin=p,end=p)
    for j in range(n):
        frame=task_input(seed,j,True);state,gl,key=frame
        stale_panel=paint(state[9],0x197c0,0x87650005)
        alt=(*state[:9],stale_panel,*state[10:]),gl,key
        for m,c in cpus.items():
            def step(which,args):
                value=run_task(c,which,args)
                validate(value,args[0]);dig[m].update(proof(value))
                for call in value[0][1]:
                    if call[0]=='create'and call[2]==17:
                        check(call[3]==c.frame_entry-(20 if which==CALLBACK else 24),'wrong frame')
                return value
            first,second=[(CALLBACK,TICK),(TICK,CALLBACK)][j%2]
            predict0=step(first,alt)
            observed=step(first,frame)
            carried=step(second,(observed[0][0],gl,key+1))
            omitted=(*state[:2],observed[0][0][2],*state[3:])
            failed=step(first,(omitted,gl,key))
            again=step(first,frame)
            next_frame=step(second,(again[0][0],gl,key+1))
            check(len(predict0[1])==1 and len(observed[1])==2 and not carried[1],'cursor prediction')
            check(get(failed[0][0][12],0x654)!=get(observed[0][0][12],0x654),'unrestored epoch undetected')
            check(again[0][0]==observed[0][0] and again[0][2]==observed[0][2] and again[1]==observed[1] and next_frame==carried,'rollback failure')
            check(get(carried[0][0][12],0x664)==get(state[12],0x664)+2,'time')
            sequence=(predict0,observed,carried,failed,again,next_frame)
            if m=='R':reference_run=sequence
            check(reference_run==sequence,'ABI-specific trace mismatch')
            events['stale_cursor']+=1;events['omitted_generation']+=1;events['restored']+=1;events['second_tick_no_duplicate']+=1
    hashes={m:v.hexdigest()for m,v in dig.items()}
    check(len(set(hashes.values()))==1,'different raw call history')
    return dict(summary=dict(roots=2,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0),
        history=events,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
