"""Collect complete states and reject differences before attributing field semantics."""
import sys
sys.path[:0]=['/judge','/libpy']
from lineup_inputs import *
def normalize(c,rows,q):
    data=list(rows)
    def normal(segment,offset,real):
        check(get(data[segment],offset)==c.addr[real],'pointer '+str((segment,offset,hex(real))))
        data[segment]=paint(data[segment],offset,real)
    normal(OWNER,16,TABLE)
    check(get(data[OWNER],16+0xc4)==c.addr[SIDES]+60*q['side'],'old side')
    data[OWNER]=paint(data[OWNER],16+0xc4,SIDES+60*q['side'])
    for i in (0,1):
        for root,x in [(CONTROLS,256*i+0x3c),(ROWS,16+0x6c*i+0x68)]:
            check(get(data[root],x)==c.addr[SIDES]+60*i,'panel or gate')
            data[root]=paint(data[root],x,SIDES+60*i)
    normal(-1,16,q['new_table'])
    check(get(data[-1],16+0xc4)==c.addr[SIDES]+60*q['side'],'fresh side')
    data[-1]=paint(data[-1],16+0xc4,SIDES+60*q['side'])
    return tuple(data)
def capture(c,q):
    records=[c.read(p,n)for p,n in c.regions]+[c.read(OUTER,344)]
    return normalize(c,records,q)
def raw(c,q,fn=None,arranged=None):
    before,old=place(c,q)if arranged is None else arranged
    value=execute(c,q)
    records=[c.read(p,n)for p,n in c.regions]+[c.read(OUTER,344)]
    if fn:fn(c,q,before,old,records,value)
    return (normalize(c,records,q),tuple(c.callsites),value,tuple(c.visits),tuple(c.effects))
def compare(x,y):
    if x[:3]!=y[:3]:return reason(x[:3],y[:3])
    if x[3]!=y[3]:return ['visits',x[3],y[3]]
    if x[4]!=y[4]:
        return ['writes',len(x[4]),len(y[4]),[(i,u,v)for i,(u,v)in enumerate(zip(x[4],y[4]))if u!=v][:8]]
def run(seed,count):
    plan,cpus=start()
    for c in cpus.values():initialize(c,plan)
    errors={};n=0;bad=0
    for key in [*sorted(ALT),*FAC,PICK]:
        for j in range(count*(19 if key==PICK else 1)):
            q=sample(seed,j,key);n+=1
            for m,c in cpus.items():
                try:x=raw(c,q)
                except Exception as e:raise ValueError((hex(key),j,m,str(e),c.visits,c.callsites[-3:]))from e
                if m=='R':ref=x
                if x!=ref:
                    bad+=1
                    errors.setdefault(hex(key),{}).setdefault(m,[j,compare(ref,x)])
    return dict(summary=dict(cases=n,invocations=3*n,failures=bad),differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
