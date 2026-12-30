"""Rollback after live slot publication and after changing the direction of a real menu list."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_deck_queue_probe import *
def save_ring(c):return tuple(c.read(p,n)for p,n in c.regions)
def reset(c,s):
    check(len(c.regions)==len(s)and not c.held and not c.bad,'unsafe reset')
    for (p,n),b in zip(c.regions,s):
        check(len(b)==n,'wrong state image');c.v.mem_write(p,b)
    c.claims=0;c.ready.clear();c.callsites.clear();c.payload.clear();c.draws.clear()
    c.output_at.clear();c.reserve.clear();c.created.clear()

def window(c,before,gl,info,j):
    load_case(c,before,gl,info)
    origin=save_ring(c);payload=QUEUE_BASE+info['at']+16;token=0x90000000|j
    def frame():
        o=c.call(EFFECT,QUEUE_BASE,args=(info['kind'],payload,0),clobber=j,limit=420000)
        a=c.call(HANDLE,QUEUE_BASE,args=(token,),clobber=j+1,limit=64000)
        check(o==(0x80000000|1023) and a==0x80000000,'wrap through the two client methods')
        check(len(c.ready)==1 and c.ready[0][0]==INIT[info['kind']-1] and len(c.created)==1,'real effect and callback')
        check(not c.bad and not c.held and get(c.read(0,4))==MASK,'implementation overrun')
        if c.arena:check(get(c.read(c.arena,12),8)==ALLOC[info['kind']-1],'allocator reset')
        after=save_ring(c)
        check(get(after[9],LIVE)==token and get(after[9],32)==1 and get(after[9],LIVE+4*1023)==get(after[0],mark(4)+0x4d8),'handle publication')
        return b''.join(after[:len(c.compare)])+repr((o,a,c.callsites,c.ready,c.output_at,c.payload)).encode()
    reset(c,origin);reference=frame()
    reset(c,origin);p=c.call(HANDLE,QUEUE_BASE,args=(token,),clobber=j,limit=64000)
    speculative=save_ring(c)
    check(p==0x800003ff and speculative[9]!=origin[9],'unobserved prediction')
    reset(c,origin)
    c.write(QUEUE_BASE+32,speculative[9][32:36])
    wrong=c.call(HANDLE,QUEUE_BASE,args=(token,),clobber=j,limit=64000)
    check(wrong!=p and wrong==0x80000000,'missed cursor omission')
    reset(c,origin);check(save_ring(c)==origin,'partial restoration')
    again=frame();check(reference==again,'corrected effect diverged')
    return reference
def listing(c,buf,j):
    start=MENU-DATA;mode=start+0x17b8
    c.write(DATA,buf);c.bad.clear()
    def run():
        a=c.call(FILL,MENU,clobber=j,limit=10000)
        b=c.call(FIND,MENU,args=(j+4,),clobber=j,limit=10000)
        check(a==0 and b==4 and not c.bad,'menu state')
        return c.read(DATA,NBYTES)
    want=run();c.write(DATA,paint(buf,mode,1-get(buf,mode)))
    predicted=run()
    check(want[start+0xfb8:start+0xfbc]!=predicted[start+0xfb8:start+0xfbc],'opposite order')
    c.write(DATA,buf);c.write(DATA+mode,predicted[mode:mode+4]);check(run()==predicted,'lost direction control')
    c.write(DATA,buf);check(want==run(),'menu replay')
    return want

def replay(seed,n):
    p,queues=start();_,menus=start()
    for c in queues.values():prepare(c,EFFECT)
    for c in menus.values():prepare(c,FILL)
    traces={m:hashlib.sha256()for m in queues};hist=Counter()
    for j in range(n):
        state,g,q=generate(seed,j)
        ring=list(state);queue=bytearray(ring[9]);put(queue,32,1023);queue[LIVE:LIVE+4096]=bytes(4096);ring[9]=bytes(queue)
        b=bytearray(keyed(seed,'menu-window'+str(j)).randbytes(NBYTES))
        put(b,WATCH-DATA+32,LINKS);put(b,WATCH-DATA+44,9)
        put(b,MENU-DATA+0x17b8,j%2);put(b,MENU-DATA+0x304,9)
        for i in range(9):
            put(b,MENU-DATA+0x308+4*i,j+i);put(b,LINKS-DATA+8*i,DATA+0x4000+8*i)
            put(b,LINKS-DATA+8*i+4,LINKS+8*i+8 if i<8 else 0)
        for m,c in queues.items():
            t=window(c,tuple(ring),g,q,j);u=listing(menus[m],b,j)
            traces[m].update(t+u)
            hist.update(['wrapped_client','miss_cursor','miss_order','corrected_menu','corrected_ring'])
            hist['callback_'+str(q['kind'])]+=1
    dig={m:q.hexdigest()for m,q in traces.items()};check(len(set(dig.values()))==1,'different records')
    return dict(summary=dict(roots=4,cases=n*2,windows=n*2,invocations=n*3*14,failures=0),
        history=hist,expected=dig['R'],hashes=dig,differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
