"""Run three scheduler ticks, then branch from each image's own live-child snapshot."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_script_frame_probe import *
def snap(c):
    return c.read(START,SIZE),c.read(INPUT,BANK_SIZE),tuple(sorted(c.live)),c.read(c.addr[LOCK],48)
def resume(c,old):
    data,code,live,lock=old
    c.write(START,data);c.write(INPUT,code);c.live=set(live)
    c.v.mem_write(c.addr[LOCK],lock)
def exercise_history(seed,n):
    problems={};stats=Counter();calls=0
    sums={k:hashlib.sha256()for k in 'RAB'}
    for kind in ('caller','nested'):
        d=measure(seed,n*5,kind)
        if d['differences']:problems[kind]=d['differences']
        calls+=d['summary']['invocations']
        o=d['observations'][hex(CREATE)]
        for m,v in o['hashes'].items():sums[m].update(v.encode())
        for k,v in o['paths'].items():stats[kind+'_'+k]+=v
    plan,cs=start()
    for c in cs.values():begin(plan,c)
    for h in range(n):
        j=3*h+1+h%2
        sample=new_case(seed,j,'nested')
        for m,c in cs.items():
            prepare(c,sample);entry=invoke(c,SCHEDULE,j,sample)
            saved=snap(c)
            check(saved[2]==(NODE,CHILD)and get(saved[0],HEAD+4)==NODE,'no live child')
            clean=invoke(c,SCHEDULE,j+1,sample);end=snap(c)
            check(not c.live and get(end[0],HEAD+4)==0 and [v[1]for v in clean[4]if v[0]=='release']==[CHILD,NODE],'reclamation')
            resume(c,saved)
            c.write(INPUT+0x1010+72,word(1000))
            predicted=invoke(c,SCHEDULE,j+1,sample);late=snap(c)
            check(late[2]==saved[2]and late[0]!=saved[0],'prediction effect')
            resume(c,saved);corrected=invoke(c,SCHEDULE,j+1,sample)
            check(corrected==clean and predicted!=clean and snap(c)==end,'failed restore')
            stats['corrected']+=1
            path=[entry,clean,predicted,corrected]
            for name,addr,value in [
                  ('miss_child_ip',CHILD+8,late[0][BASE+8:BASE+12]),
                  ('miss_schedule_link',START+HEAD+4,sample[0][HEAD+4:HEAD+8]),
                  ('miss_instruction_time',INPUT+0x1010+72,late[1][0x1010+72:0x1010+76]),
                  ('miss_parent_clock',TOP,late[0][16:20])]:
                resume(c,saved);c.write(addr,value)
                wrong=invoke(c,SCHEDULE,j+1,sample)
                check(wrong!=clean and (wrong[3:6]!=clean[3:6]),'unnoticed corrupt restore '+name)
                path.append(wrong);stats[name]+=1
            if m=='R':reference_path=path
            elif path!=reference_path:
                k=next(i for i,(a,b)in enumerate(zip(reference_path,path))if a!=b)
                problems.setdefault(m,[j,k,difference(reference_path[k],path[k])])
            for r in path:sums[m].update(compact(r))
    calls+=sum(c.calls for c in cs.values())
    return dict(summary=dict(roots=1,cases=n*11,windows=n,invocations=calls,failures=len(problems)),history=stats,
        differences=problems,hashes={k:v.hexdigest()for k,v in sums.items()},expected=sums['R'].hexdigest())
if __name__=='__main__':print(json.dumps(exercise_history(sys.argv[1],int(sys.argv[2]))))
