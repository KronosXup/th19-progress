import sys
sys.path[:0]=["/judge","/libpy"]
"""Each processor predicts a stale icon and then restores its own owner, actor and live queues."""
from wk_recycle_objects_retire import *
def direct(seed,n):
    paths=Counter();counts=0;dig={m:hashlib.sha256()for m in 'RAB'}
    for a in (DROP,SPRITE):
        plan,cpu=start()
        for c in cpu.values():setup_retire(c,a)
        ix=0
        for _ in range(n):
            while (ix//3)%5 not in (1,3)or (ix//2)%8<4:ix+=1
            case=make(seed,ix,a);ix+=1
            q,gl,info=case
            stale=list(q);stale[9]=paint(q[9],info['sprite']-BASE,0)
            alternate=tuple(stale),gl,dict(info,handle=0,parent=None)
            for m,c in cpu.items():
                actual=execute(c,case)
                guess=execute(c,alternate)
                check(actual[:3]==model(case)[:3]and guess[:3]==model(alternate)[:3]and actual!=guess,'ineffective prediction')
                wrong=list(q);wrong[9]=guess[0][9]
                check(execute(c,(tuple(wrong),gl,info))!=actual,'unrestored owner')
                paths['owner_omitted']+=1
                if a==SPRITE:
                    wrong=list(q);wrong[13]=guess[0][13]
                    check(execute(c,(tuple(wrong),gl,info))!=actual,'unrestored actor')
                    paths['actor_omitted']+=1
                check(execute(c,case)==actual,'detach replay drift')
                paths['restored']+=1
                dig[m].update(digest(actual)+digest(guess))
        counts+=sum(c.calls for c in cpu.values())
    hashes={m:v.hexdigest()for m,v in dig.items()}
    check(len(set(hashes.values()))==1,'different predictions')
    return dict(summary=dict(roots=2,cases=n*2,windows=n*2,invocations=counts,failures=0),history=paths,hashes=hashes,expected=hashes['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
