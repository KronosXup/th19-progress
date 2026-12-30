"""Original child fixtures, retained PDB metadata, and independent instruction ranges.
Only the thread and lock imports from the existing numeric test harness are supplied."""
import sys
sys.path[:0]=['/judge','/libpy']
from extra_children import *
def execute(c,row):
    state,globals_,params,want=row
    start_frame(c,state,globals_)
    got=perform(c,params,want)
    check(got[2]==want and got[0][6]==state[6],'caller or speed slot changed')
    return got
def body(c,key,row):
    p=c.addr[key];n=row['length'];span=row['span'];pdb=row['pdb']
    extent=n if c.mode=='R' else c.img.procs[p][0][1]
    if c.mode!='R':
        check(extent==pdb and min(x-p for x in c.img.starts if x>p)==span,'child boundary')
    check(n+1==pdb and pdb<=span and c.read(p+n,span-n)==bytes([204])*(span-n),'unexplained fill')
    code=list(dis.disasm(c.read(p,n),p));check(sum(x.size for x in code)==n,'partial instructions')
    tail=code[-5:];stop=tail[0].address-p
    check([x.mnemonic for x in tail]==['push','call','push','mov','call'] and n-stop==24,'terminal layout')
    check(tail[0].operands[0].imm==5 and tail[2].operands[0].imm==6,'error kinds')
    check(tail[3].operands[0].mem.disp==c.addr[0x62aef4] and tail[3].operands[1].imm==0x7ffffffe,'depth')
    check(all(x.operands[0].imm==c.addr[0x4627e2]for x in [tail[1],tail[4]]),'handler')
    check(code[-6].mnemonic=='ret'and code[-6].operands[0].imm==16,'cleanup')
    branches=[(i.address-p,i.mnemonic,i.operands[0].imm-p)for i in code[:-5]if i.mnemonic in ('je','jne')and i.operands[0].imm>=p+stop]
    check(len(branches)==2 and {j[2]for j in branches}=={stop,tail[2].address-p},'missing failure transfer')
    raw=c.seen(key,n);blocks=raw['blocks']
    starts={x.address-p for x in code};ends={x.address+x.size-p for x in code}
    check(all(a in starts and a+b in ends and a+b<=n for a,b in blocks),'bad instruction range')
    reached={i for a,b in blocks for i in range(a,a+b)}
    check(reached==set(range(stop)),'missing successful ranges '+str(sorted(set(range(stop))-reached)[:10]))
    return raw,dict(instruction_blocks=blocks,success=[0,stop],static_exceptions=[stop,n],fill=[n,span],pdb=pdb,
                    branches=branches,tail=[(x.address-p,x.size,x.mnemonic)for x in tail])
def run(seed,n):
    plan,cpus=start();key=DETACHED;h=hex(key);row=plan['procedures'][h]
    dig={m:hashlib.sha256()for m in cpus};paths=Counter();hooks={};events=Counter()
    for m,c in cpus.items():
        setup(c)
        p=c.addr[key];size=row['length'] if m=='R'else c.img.procs[p][0][1]
        hooks[m]=c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+row["span"]-1)
    for j in range(n):
        inp=make(seed,j,key)
        before=inp[0][0];target=get(before,mark(5)+0x508)
        second=bool(before[mark(5)+0x4cf]);pool=bool(get(before,0x710))
        events['group' if target else 'no_group']+=1;events['origin_%d_pool_%d'%(second,pool)]+=1
        for m,c in cpus.items():
            v=execute(c,inp)
            if m=='R':
                expected=v;paths.update(t[0]for t in v[1])
                inserts=[t for t in v[1]if t[0]=='attach']
                check(len(inserts)==int(bool(target))and (not inserts or inserts[0][1:]==('0x4cbf30',target,ptr(4))),'group selection')
                check((get(v[0][3],OUTPUT-ORIGIN)!=0)==bool(target),'returned handle')
            check(v==expected,'state mismatch '+str((j,m)))
            dig[m].update(trace_hash(v))
    raw={};ins={}
    for m,c in cpus.items():
        c.v.hook_del(hooks[m]);raw[m],ins[m]=body(c,key,row)
    hashes={k:z.hexdigest()for k,z in dig.items()}
    check(len(set(hashes.values()))==1 and ins['R']==ins['A']==ins['B'],'child observations changed')
    check(len(events)==6 and min(events.values())>0,'missing initial state')
    info=dict(cases=n,failures=0,models=row['details']['models'],paths=paths,conditions=events,expected=hashes['R'],hashes=hashes,blocks=raw,
              physical_limits={m:(row['length'] if m=='R' else c.img.procs[c.addr[key]][0][1])for m,c in cpus.items()},same_observed_blocks=raw['R']==raw['A']==raw['B'],
              instruction_ranges=ins['R'],restrictions='Fixed pool, numerical commands, finite positions, unrotated parents. No exceptions executed.')
    return dict(summary=dict(roots=1,cases=n,invocations=sum(c.calls for c in cpus.values()),failures=0),observations={h:info},differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
