"""Actual parent control flow, actual settings and task cleanup. Display, mixer, bindings and Windows services are modeled."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_options_runtime import *
def run(seed,n):
    es=[OptionClient('client',m)for m in 'RAB']
    result=menu_tests(es,seed,n)
    assert not result['failures'] and result['coverage']==[130]*3
    count=result['scenes']+result['direct']
    return dict(summary=dict(roots=2,cases=count,invocations=3*count,failures=0),details=result,differences={})
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
