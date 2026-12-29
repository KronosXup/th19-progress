"""The consumption API has seven words. The fifth word never affects the numerical task.
Run the caller ABI on the same inputs as the direct machine-code test, including varied absent fields."""
import sys
sys.path[:0]=['/judge','/libpy']
from screen_tasks_probe import *
PARAM=DATA+0x2500
def through(c,values,state,request,j):
    install(c,state)
    c.trace.clear();c.private.clear();c.os.clear();c.task_mode=True
    if request:
        p=c.img.symbols['_request_effect']
        c.addr[p]=p
        words=b''.join(word(v)for v in [values['ecx'],values['edx'],*values['args']])
        c.write(PARAM,words)
        result=c.call(p,args=(PARAM,),pop=0,clobber=j)
        check(c.read(PARAM,len(words))==words,'request mutated')
    else:result=c.call(CREATE,**values,clobber=j)
    c.typed=True;validate(c)
    return readstate(c),result,list(c.trace)
def test(seed,n):
    plan,cpus=start()
    for c in cpus.values():init(c,plan)
    r=keyed(seed,'request');history=Counter();errors={};hs={m:hashlib.sha256()for m in cpus}
    for j in range(n):
        st,u,tags=fixture_owner(r,j,CREATE)
        args=list(u['args']);args[2]^=MASK;altered=u|dict(args=tuple(args))
        history['kind_'+str(u['ecx'])]+=1
        for m,c in cpus.items():
            primary=through(c,u,st,False,j)
            second=through(c,altered,st,m!='R',j+1)
            if m=='R':ref=primary
            check(primary==ref==second,'changed request or unconsumed parameter')
            hs[m].update(pack_state(*primary));history['spare_unobserved']+=1
    out={m:v.hexdigest()for m,v in hs.items()}
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
              history=history,hashes=out,expected=out['R'],differences=errors,
              domain='Direct register and stack ABI for original and candidates. Both candidate C entry points also dispatch to that function. Change only the fifth word.')
if __name__=='__main__':print(json.dumps(test(sys.argv[1],int(sys.argv[2]))))
