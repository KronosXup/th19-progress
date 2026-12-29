"""Compare repeated fan and strip submissions with a live cache, then undo a wrong order.
The first-use bit and already-translated positions must be restored together."""
import sys
sys.path[:0]=['/judge','/libpy']
from materials_probe import *
def pair(r,j):
    original,q=new(r,j,FAN)
    buf=bytearray(original[0]);ref=ITEM-DATA
    for k in [0x4af,0x4b4,0x4b5]:buf[ref+k]=1
    put(buf,ref+0x4bc,get(buf,ref+0x4bc)&~0x20000)
    put(buf,ANM-DATA+0xcc,fbits(4.));put(buf,ANM-DATA+0xd0,fbits(-2.))
    cache=paint(original[2],0,MASK)
    return (bytes(buf),original[1],cache,word(1+j%9),*original[4:]),q
def once(c,a,q,j):
    start=current(c)
    pred,ret,log,tags=simulate(a,start,q)
    actual=run_once(c,a,q,j)
    check(not c.bad and actual[:3]==(pred,ret,log),'bad numeric transition')
    return hashlib.sha256(encode(*actual)).digest(),tags
def scenario(c,state,q,j,count):
    first=FAN if j%2 else STRIP
    other=STRIP if j%2 else FAN
    def restore(data):
        load_state(c,data);check(current(c)==data,'bad cache restore')
    restore(state);entry=current(c)
    first_result,paths=once(c,first,q,j)
    check('translate'in paths and 'set_texture'in paths and 'flushed'in paths,'unexercised initial state')
    mid=current(c);second_result,paths=once(c,other,q,j+1)
    check('already_translated'in paths and 'cached_texture'in paths,'second offset applied')
    third_result,_=once(c,first,q,j+2);tail=current(c)
    restore(entry);wrong,_=once(c,other,q,j)
    check(wrong!=first_result,'ineffective order change')
    wrong_state=current(c);evidence=[first_result,second_result,third_result,wrong]
    for start,size,label in [(VERTEX-DATA,28*q['count'],'vertices'),(ITEM-DATA+0x4bc,4,'flag')]:
        buf=entry[0][:start]+wrong_state[0][start:start+size]+entry[0][start+size:]
        check(buf!=entry[0],'no state loss')
        restore((buf,*entry[1:]))
        d,_=once(c,first,q,j);check(d!=first_result,'not detected '+label)
        count['omitted_'+label]+=1;evidence.append(d)
    stale=entry[0],entry[1],wrong_state[2][:4]+entry[2][4:],*entry[3:]
    restore(stale)
    failed,tags=once(c,first,q,j)
    check(failed!=first_result and 'cached_texture'in tags,'texture omission invisible')
    count['omitted_texture']+=1;evidence.append(failed)
    restore(entry)
    check(once(c,first,q,j)[0]==first_result and current(c)==mid,'cannot restore initial state')
    count['restored']+=1
    wrong,_=once(c,RESET,q,j+1);evidence.append(wrong)
    check(current(c)!=mid,'reset had no effect')
    restore(mid)
    corrected=once(c,other,q,j+1)[0],once(c,first,q,j+2)[0]
    check(corrected==(second_result,third_result) and current(c)==tail,'cannot restore midpoint')
    count['midpoint']+=1
    return hashlib.sha256(b''.join([*evidence,*corrected])).digest()
def replay(seed,n):
    plan,cpus=start();stats=Counter();hs={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():setup(c)
    r=keyed(seed,'offset-replay')
    for j in range(n):
        state,q=pair(r,j)
        stats['fan_first'if j%2 else'strip_first']+=1
        for m,c in cpus.items():
            try:a=scenario(c,state,q,j,stats)
            except Exception as exc:raise ValueError((j,m,str(exc),c.bad[:2],c.events[:1]))from exc
            if m=='R':original=a
            check(a==original,'different history');hs[m].update(a)
    check(all(stats[z]==n*3 for z in ('omitted_flag','omitted_texture','omitted_vertices','restored','midpoint')),'incomplete recovery')
    out={m:v.hexdigest()for m,v in hs.items()}
    return dict(summary=dict(roots=3,cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
                history=stats,expected=out['R'],hashes=out,differences={},domain='Valid banks and finite vertices. Device endpoints observed without hardware. Two submit orders and a buffer reset.')
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
