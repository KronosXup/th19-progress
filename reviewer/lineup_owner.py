"""Which side receives the final refresh? Include cases where the gate and profile differ."""
import sys
sys.path[:0]=['/judge','/libpy']
from lineup_inputs import *
def observe(seed,n):
    plan,cpus=start()
    for c in cpus.values():initialize(c,plan)
    records=[];bad=0;stats=Counter()
    for j in range(n):
        q=sample(seed,j,PICK);rows={}
        for m,c in cpus.items():
            place(c,q);result=execute(c,q)
            check(result==0,'bad gate status')
            notify=[(e[1]-BOARD-16)//0x6c for e in c.callsites if e[0]=='panel']
            check(all(e[1]in (BOARD+16,BOARD+16+0x6c)for e in c.callsites if e[0]=='panel'),'outside row')
            rows[m]=notify
        desired=([q['side']]if q['existing']else[])+[q['panel_owner']] if q['active']else[]
        check(rows['R']==desired,'wrong predicted original row '+str((j,rows,desired)))
        stats['other' if q['side']!=q['panel_owner'] else'same']+=1
        stats['visible_other']+=q['active']and q['side']!=q['panel_owner']
        bad+=sum(1 for m in 'AB' if rows[m]!=rows['R'])
        records.append([j,q['slot'],q['side'],q['panel_owner'],q['existing'],q['active'],rows])
    return dict(summary=dict(cases=n,invocations=3*n,failures=bad),history=stats,records=records,differences={str(r[0]):r[-1]for r in records if r[-1]['A']!=r[-1]['R']or r[-1]['B']!=r[-1]['R']})
if __name__=='__main__':print(json.dumps(observe(sys.argv[1],int(sys.argv[2]))))
