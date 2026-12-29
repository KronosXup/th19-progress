"""Original enemy_probe fixtures for the three independent Bomb base methods.
The older test also watched global values used only by its viewport/round cases.
Keep them in separate test storage when absent and assert the methods never access them."""
import sys
sys.path[:0]=['/judge','/libpy']
import enemy_probe as E
from bare import *
from collections import Counter
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
BIND,SCALE,CHARGE=0x4ed4a0,0x4ed3d0,0x4ed580
def run(seed,n,subset=(BIND,SCALE,CHARGE)):
    plan,cs=start();obs={};errors={}
    for c in cs.values():
        c.global_at={g:c.addr[g]for g in (E.SCENE,E.SIDES)}
        for i,g in enumerate((E.VIEW,E.VIEW_Y,E.ROUND)):
            addr=g if c.mode=='R'else DATA+0x74000+4*i
            c.global_at[g]=addr
            def unexpected(vm,op,p,n,v,_):raise ValueError('unrelated viewport/round access '+hex(p))
            c.v.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,unexpected,None,begin=addr,end=addr+3)
        c.writes=[]
        def watch(vm,op,p,n,val,c):
            if STACK-65536<=p and p+n<=STACK:return
            check(E.A<=p and p+n<=c.end,'outside owner buffers')
            val&=(1<<(n*8))-1
            if p==E.A+0xc4:
                check(n==4 and val==c.addr[E.SIDES]+c.side*60,'side pointer')
                val=E.SIDES+c.side*60
            c.writes.append((p-E.A,n,val))
        c.v.hook_add(UC_HOOK_MEM_WRITE,watch,c)
    for a in subset:
        h=hex(a);row=plan['procedures'][h];r=keyed(seed,h);stats=Counter()
        hashes,writes=({m:hashlib.sha256()for m in cs}for _ in range(2));exp=hashlib.sha256();fail=0
        for j in range(n):
            args,src,out,ret,mask,side,g,b,table,regions,meta=E.exercise_case(r,row['details']['kind'],j)
            exp.update(out);exp.update(repr((ret,b)).encode());stats.update(meta)
            for m,c in cs.items():
                c.end=E.A+len(src);c.side=side;c.writes.clear()
                c.write(E.A,src)
                for p,buf in regions.items():c.write(p,buf)
                for k,v in g.items():c.v.mem_write(c.global_at[k],word(v))
                c.v.mem_write(c.addr[E.SIDES],bytes(table))
                result=c.call(a,**args,clobber=j)
                got=bytearray(c.read(E.A,len(src)));actual_globals={k:signed(get(c.read(c.global_at[k],4)))if v<0 else get(c.read(c.global_at[k],4))for k,v in b.items()}
                if side is not None:
                    check(get(got,0xc4)==c.addr[E.SIDES]+side*60,'invalid binding')
                    put(got,0xc4,E.SIDES+side*60)
                if m=='R':order=list(c.writes)
                check(c.read(c.addr[E.SIDES],120)==table and actual_globals==b,'global regression')
                if got!=out or ret is not None and result&mask!=ret or order!=c.writes:
                    check(m!='R','baseline state')
                    fail+=1;errors.setdefault(h,{}).setdefault(m,dict(n=0,case=j,first=mismatch(out,got),order=c.writes==order))['n']+=1
                hashes[m].update(got);hashes[m].update(repr((None if ret is None else result&mask,actual_globals)).encode())
                writes[m].update(repr(c.writes).encode())
        blocks={m:c.seen(a,row['length']if m=='R'else c.img.procs[c.addr[a]][0][1])for m,c in cs.items()}
        obs[h]=dict(cases=n,failures=fail,models=[],expected=exp.hexdigest(),hashes={m:q.hexdigest()for m,q in hashes.items()},
               blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=stats,writes={m:q.hexdigest()for m,q in writes.items()},side_pointer_checked=a==BIND)
    return obs,errors
