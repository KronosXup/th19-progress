"""Verify separate scalar readers and restore independently held lookup tables and typed views."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_name_views_probe import *
def pair(seed,h,j):
    if h in NAMES:
        t=bytearray(table_data(seed,j*12+9))
        put(t,ITEMS+8,P+ARRAY)
        s=bytearray(t);put(s,TABLE,0);write_string(s,KEY,b'never')
        changes=[('miss_table',TABLE,4),('miss_key',KEY,6)]
    else:
        t=bytearray(object_data(seed,j))
        tag,depth=TYPED[h] if h in TYPED else (ord('i' if h==INTEGER else 'o'),0)
        t[OBJ+0x24]=tag;put(t,OBJ+0x28,depth)
        put(t,OBJ+0x18,P+OTHER);put(t,OTHER,0x12340001+2*j)
        s=bytearray(t);s[OBJ+0x24]=ord('*');put(s,OBJ+0x28,1-depth)
        changes=[('miss_kind',OBJ+0x24,1),('miss_depth',OBJ+0x28,4)]
    return bytes(t),bytes(s),changes
def check_windows(seed,n):
    detail=examine(seed,480,CLIENTS)
    check(not detail['differences']and not detail['summary']['failures'],'scalar traces')
    stats=Counter();problems={};counters=detail['summary']['invocations']
    target=hashlib.sha256();hashes={s:hashlib.sha256()for s in 'RAB'}
    for h,d in detail['observations'].items():
        check(d['same_observed_blocks']and d['paths']['hit'] and d['paths']['miss']and
            all(r['covered']==r['body']==56 for r in d['blocks'].values()),'scalar paths')
        target.update(d['expected'].encode())
        for m in hashes:hashes[m].update(d['hashes'][m].encode())
    for h in (*NAMES,*TYPED,*CLIENTS):
        plan,cs=start()
        for c in cs.values():hook(c,plan,h)
        for j in range(n):
            before,wrong,changes=pair(seed,h,j)
            desired=[before,wrong,before]+[before[:pos]+wrong[pos:pos+size]+before[pos+size:]for _,pos,size in changes]
            truth=[expected(h,b,Counter())for b in desired]
            check(truth[0][0] and all(truth[i][0]==0 for i in (1,3,4)),'weak control')
            target.update(repr(truth).encode())
            for m,c in cs.items():
                initial=invoke(c,h,before,j)
                saved=c.read(P,SIZE)
                guess=invoke(c,h,wrong,j)
                late=c.read(P,SIZE)
                corrected=invoke(c,h,saved,j)
                values=[initial,guess,corrected]
                stats['corrected']+=corrected==initial and guess!=initial
                for key,pos,size in changes:
                    partial=saved[:pos]+late[pos:pos+size]+saved[pos+size:]
                    observed=invoke(c,h,partial,j)
                    check(observed!=corrected,'undetected restore '+key)
                    stats[key]+=1
                    values.append(observed)
                hashes[m].update(repr(values).encode())
                if values!=truth:problems.setdefault(hex(h),{})[m]=j
        counters+=sum(c.calls for c in cs.values())
    return dict(summary=dict(roots=8,cases=960+8*n,windows=8*n,invocations=counters,failures=len(problems)),
        differences=problems,history=stats,expected=target.hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
        callers=detail['observations'],additional_credit=0)
if __name__=='__main__':print(json.dumps(check_windows(sys.argv[1],int(sys.argv[2]))))
