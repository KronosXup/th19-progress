"""Verify the common screen module plus uninterrupted allocation / callback / destruction sequences."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_ui_owner import *
from wk_screenflow_visual import labels
import wk_ui_owner as owners

def direct(seed,n):
    cases={};bad={}
    for fn,size in [(labels,640),(callbacks.run,n),(owners.run,n)]:
        rows,mismatches=fn(seed,size)
        check(not set(cases)&set(rows),'double counted')
        cases.update(rows);bad.update(mismatches)
    count=sum(t['cases']for t in cases.values())
    return dict(summary=dict(roots=len(cases),cases=count,invocations=count*3,failures=len(bad)),differences=bad,observations=cases)

def history(seed,n):
    plan,cs=start()
    for c in cs.values():setup(c,plan)
    stats=Counter();truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cs}
    r=keyed(seed,'slot-cycle')
    for j in range(n):
        initial,target,calls,stores,kwargs,ret=create(r,j,False,Counter())
        def invoke(c,s):
            physical(c,s,False,False)
            return dispatch(c,SLOT,j,ecx=j&1)
        def call_task(c,k):
            # Use the callback and argument from the task established by this image.
            p=get(c.read(POOL+8+4*k,4))
            check(p==POOL+64+48*k,'task publication')
            f=c.reverse[get(c.read(p+8,4))]
            arg=get(c.read(p+36,4))
            check(f==(STEP_FN,DRAW_FN)[k]and arg==POOL,'callback identity')
            return dispatch(c,f,j,args=(arg,),pop=0)
        def step(c):
            update=call_task(c,0)
            draw=call_task(c,1)
            check(update[1]==draw[1]==1 and update[0]==draw[0] and update[2]==[('clock',)]and not draw[2],'callback chain')
            check(c.read(MEMORY+0x710,4)==word(j&1),'side copy')
            destroy=dispatch(c,BYE,j,ecx=POOL,args=(1,))
            check(destroy[1]==POOL and not any(destroy[0][3][0]),'incomplete teardown')
            return update,draw,destroy
        for m,c in cs.items():
            c.write(MEMORY+0x710,word(0xeeee0000|j))
            physical(c,initial,False,False)
            snap=observe(c,False,False)
            first=dispatch(c,SLOT,j,**kwargs)
            check(first[:4]==(target,ret,calls,stores),'constructor during history')
            mid=observe(c,True,False)
            normal=step(c)
            check(get(normal[0][0][0],32)==1 and get(normal[0][0][0],36)==fbits(1.),'tick')
            physical(c,snap,False,False)
            error=dispatch(c,SLOT,j,ecx=1-(j&1))
            check(error[0][2]!=first[0][2]and get(error[0][0],56)!=j%2,'wrong-side prediction')
            c.write(MEMORY+0x710,word(0xeeee0000|j))
            fixed=invoke(c,snap)
            check(fixed==first and step(c)==normal,'entry rewind')
            stats['corrected']+=1
            c.write(MEMORY+0x710,word(0xeeee0000|j))
            physical(c,mid,True,False);check(step(c)==normal,'middle rewind')
            stats['midpoint']+=1
            stale=list(mid);stale[0]=normal[0][0][0]
            physical(c,tuple(stale),True,False)
            check(get(call_task(c,0)[0][0],32)==2,'omitted timer')
            stats['omitted_timer']+=1
            stale=list(mid);stale[2]=error[0][2]
            physical(c,tuple(stale),True,False)
            check(call_task(c,0)[0][2]!=normal[0][0][2],'omitted side table')
            stats['omitted_side']+=1
            stale=list(mid);stale[0]=paint(mid[0],8,0)
            physical(c,tuple(stale),True,False);partial=dispatch(c,BYE,j,ecx=POOL,args=(1,))
            check(partial[0][3][0]==(0,POOL+64,0)and partial[0][1]!=normal[2][0][1],'lost update task')
            stats['omitted_task']+=1
            for outcome in (first,*normal,error,fixed,partial):
                payload=encode(outcome);hashes[m].update(payload)
                if m=='R':truth.update(payload)
    return dict(summary=dict(windows=n,cases=n,roots=4,invocations=sum(c.calls for c in cs.values()),failures=0),differences={},
               hashes={m:v.hexdigest()for m,v in hashes.items()},expected=truth.hexdigest(),history=stats,additional_credit=0)
if __name__=='__main__':print(json.dumps((history if sys.argv[-1]=='history'else direct)(sys.argv[1],int(sys.argv[2]))))
