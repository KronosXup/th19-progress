"""Assignment then scalar conversion, nested snapshots and negative restore controls."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_value_assign_probe import *
def program(c,h,s,j):
    x=execute(c,h,s,SRC,j)
    y=execute(c,READ[1]if h==0x448300 else READ[0],x[0],OBJ,j)
    return x,y
def answer(h,s):
    a=predicted(h,s,SRC,Counter());b=predicted(READ[1]if h==0x448300 else READ[0],a[0],OBJ,Counter())
    return a,b
def rewind(seed,n):
    diagnostic=examine(seed,160,(RESTRICTED,))
    check(not diagnostic['differences']and not diagnostic['summary']['failures'],'integer assignment control')
    info=diagnostic['observations'][hex(RESTRICTED)]
    hashes={m:hashlib.sha256()for m in 'RAB'};reference=hashlib.sha256();bad={};stats=Counter()
    for m,d in hashes.items():d.update(info['hashes'][m].encode())
    reference.update(info['expected'].encode())
    calls=diagnostic['summary']['invocations']
    for h,tag in GUARDS.items():
        plan,cs=start()
        for c in cs.values():attach(c,h,plan)
        for j in range(n):
            r=keyed(seed,'assign'+str(h)+'-'+str(j))
            buf=bytearray(r.randbytes(MINI))
            buf[SRC-DATA+36]=tag
            w32(buf,SRC+24,PAY);w32(buf,SRC+40,0);w32(buf,SRC+28,1);w32(buf,SRC+32,0)
            w32(buf,PAY,0x1301+j*2)
            before=snapshot(buf)
            buf[SRC-DATA+36]=42
            w32(buf,SRC+40,1)
            wrong=snapshot(buf)
            shifts=[('miss_tag',SRC-DATA+36,1),('miss_rank',SRC-DATA+40,4)]
            targets=[answer(h,s)for s in (before,wrong,before)]
            check(targets[0]!=targets[1],'assignment did not respond')
            for label,pos,w in shifts:
                b=before[0]
                target=answer(h,(b[:pos]+wrong[0][pos:pos+w]+b[pos+w:],*before[1:]))
                check(target!=targets[0]and target[0][3]!=targets[0][0][3],'weak counterexample')
                targets.append(target)
            reference.update(b''.join(pack(u)+pack(v)for u,v in targets))
            for m,c in cs.items():
                restore(c,before);saved=save_slot(c)
                x=program(c,h,saved,j)
                y=program(c,h,wrong,j);late=save_slot(c)
                z=program(c,h,saved,j)
                outputs=[x,y,z]
                stats['corrected']+=x==z and x!=y
                if h in (0x448300,RESTRICTED):stats['read_back']+=x[1][1]!=0
                for label,pos,w in shifts:
                    b=saved[0];partial=(b[:pos]+late[0][pos:pos+w]+b[pos+w:],*saved[1:])
                    v=program(c,h,partial,j);outputs.append(v)
                    check(v!=x and v[0][3]!=x[0][3],'missed partial restore')
                    stats[label]+=1
                if outputs!=targets:bad.setdefault(hex(h),{})[m]=j
                hashes[m].update(b''.join(pack(u)+pack(v)for u,v in outputs))
        calls+=sum(c.calls for c in cs.values())
    return dict(summary=dict(roots=len(GUARDS),cases=160+len(GUARDS)*n,windows=len(GUARDS)*n,
              invocations=calls,failures=len(bad)),differences=bad,hashes={m:d.hexdigest()for m,d in hashes.items()},
              expected=reference.hexdigest(),history=stats,uncounted={hex(RESTRICTED):info},additional_credit=0)
if __name__=='__main__':print(json.dumps(rewind(sys.argv[1],int(sys.argv[2]))))
