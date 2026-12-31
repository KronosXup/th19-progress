"""Bounded motion and color initializer observer. Raw addresses, all stores, original entry
boundaries and per-site identities remain separate. No additional 405100 is scored."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_shared_transfer_fixture import *
def identify(c,plan):
    desc=plan['procedures'][hex(CLEAR)]
    check(desc['length']==156 and desc['span']==160,'wrong reset interval')
    def exact(address):
        raw=sha(c.read(address,160))
        check(raw==desc['reference'],'reset body drift')
        if c.mode!='R':
            check(c.img.procs[address][0][1]==156 and min(a for a in c.img.starts if a>address)-address==160,'reset extent')
        return dict(address=hex(address),body=156,span=160,sha256=raw)
    pair={'vector':exact(c.addr[CLEAR])}
    if c.mode!='R':
        symbol='?reset_channels@ColorLine@@QAEPAU1@XZ'
        pc=c.img.symbols[symbol]
        check(pc!=c.addr[CLEAR]and c.img.units[symbol]=='battle.obj','typed helper attribution')
        pair['color']=exact(pc)
        def hit(v,p,n,unused):
            owner=v.reg_read(CX)
            check(owner in (LAYER+0xe8,LAYER+0x2c4),'unexpected color lifetime')
            c.callsites.append((symbol,owner))
        c.v.hook_add(UC_HOOK_CODE,hit,None,begin=pc,end=pc)
    return pair

def analyze(seed,n):
    plan,cs=start();counts=Counter();bad=Counter();first={};ownership={};split_counts=Counter()
    hashset=lambda:{m:hashlib.sha256()for m in cs}
    states,writes,calls,locations=hashset(),hashset(),hashset(),hashset()
    for m,c in cs.items():
        init(c,plan);ownership[m]=identify(c,plan)
    for j in range(n):
        b,g,d=fixture(cs['R'],seed,j);z={m:run(c,b,g,d)for m,c in cs.items()}
        r=z['R'];validate(b,g,d,r,counts)
        target=projected(r)
        expected=[];case=[]
        for e in r[3]:
            if e[0]==hex(CLEAR)and e[1]in (LAYER+0xe8,LAYER+0x2c4):
                expected.append(('?reset_channels@ColorLine@@QAEPAU1@XZ',e[1]))
            else:expected.append(e)
        check(len(expected)==len(r[3])and sum(a!=b for a,b in zip(r[3],expected))==2,'reset dispatch')
        for m,v in z.items():
            states[m].update(v[0]+b''.join(v[1].values())+v[6]+word(v[2])+repr(v[7]).encode())
            writes[m].update(repr(v[4]).encode());calls[m].update(repr(v[3]).encode())
            physical=[]
            for e in v[3]:
                if e[0]==hex(CLEAR):physical.append((ownership[m]['vector']['address'],e[1]-HEAP))
                elif e[0]=='?reset_channels@ColorLine@@QAEPAU1@XZ':physical.append((ownership[m]['color']['address'],e[1]-HEAP))
            locations[m].update(repr(physical).encode())
            check([u[1]for u in physical]==[0x3c,0x140,0x198,0x220,0x374],'actual five targets')
            if j==0:ownership[m]['actual_first_calls']=physical
            if m=='R':continue
            if v[3]!=r[3]:split_counts[m]+=1
            for key,i in [('state',0),('globals',1),('return',2),('calls_with_owners',3),('order',4),('manager',6),('selected',7)]:
                want=target if i==4 else expected if i==3 else r[i]
                if v[i]!=want:
                    bad[m+key]+=1
                    if m+key not in first:
                        if i==1:first[m+key]=[j,[hex(k)for k in v[i]if v[i][k]!=want[k]]]
                        elif i==2:first[m+key]=[j,want,v[i]]
                        else:first[m+key]=[j,mismatch(want,v[i])]
    blocks={m:c.seen(CREATE,416)for m,c in cs.items()}
    check(blocks['A']==blocks['B']==blocks['R']and blocks['R']['covered']==416,'entry block gap')
    summarize=lambda h:{m:v.hexdigest()for m,v in h.items()}
    return dict(cases=n,counts=counts,wrong=bad,first=first,states=summarize(states),stores=summarize(writes),
                calls=summarize(calls),physical=summarize(locations),separate_color_calls=split_counts,bindings=ownership,blocks=blocks,credit=0)
if __name__=='__main__':print(json.dumps(analyze(sys.argv[1],int(sys.argv[2]))))
