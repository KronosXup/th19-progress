"""Replay all fixed configuration cases and earlier TaskInf slots on the current client."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_options_runtime import *
from wk_options_prior_tasks import direct as tasks
def run(seed,task_seed,n):
    old=tasks(task_seed,n)
    check(not old['differences'] and not old['summary']['failures'],'legacy tasks')
    result=[];calls=[];visits=collections.Counter()
    es=[Config('old',m)for m in 'RAB'];rr=random.Random(0x4d6df0)
    def compare(label,i,fn):
        out=[fn(e)for e in es]
        check(out[0]==out[1]==out[2] and es[0].service_order==es[1].service_order==es[2].service_order,'old configuration, services, or ownership differ')
        result.append(dict(kind=label,i=i,observation=out[0]));calls.append(es[0].service_order.copy());visits[label]+=1
    for name,length in [('fixed',48),('save',32),('path',32)]:
        for i in range(length):
            kind=('ok','partial','open-fail','false-full','false-short','cwd-fail')[i%6]
            data=rr.randbytes(256)
            compare(name,i,lambda e:e.file_case(i,kind,data,name))
    for i in range(32):
        count=(0,1,15,16,63,127,511,2047)[i%8]
        char=('A','ソ','表','X')[i%4].encode('cp932')
        text=char*(count//len(char))
        compare('dialog',i,lambda e:e.dialog_case(i,text,i%3!=0))
    for i in range(24):
        kind=('ok','open-fail','partial','false-full')[i%4];data=rr.randbytes(256)
        compare('menu',i,lambda e:e.menu_case(i,data,kind))
    count=old['summary']['cases']+len(result)
    return dict(summary=dict(roots=7,cases=count,invocations=3*count,failures=0),rows=result,counts=visits,sequence=calls,
                prior=old,differences={},coverage={e.mode:{k:len(v)for k,v in e.covers_extra.items()}for e in es})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],sys.argv[2],int(sys.argv[3]))))
