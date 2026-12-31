"""Original complete trajectory observer, one actual direct transfer invocation."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import bows_probe as b
def direct(seed,n):
    b.TYPES={b.LEAD:None}
    orig=b.start;captures=[]
    def opened():
        p,cpus=orig();captures.append(cpus);return p,cpus
    b.start=opened
    try:r=b.run(seed,n)
    finally:b.start=orig
    assert len(captures)==1
    calls={m:c.calls for m,c in captures[0].items()}
    assert set(calls.values())=={n}
    h=hex(b.LEAD);r['observations'][h]['measured_calls']=calls
    return r
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
