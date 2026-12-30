"""The same 41 distinct card listeners feed the original menu order, backward selection
and virtual amount chain. Each CPU restores its own list and its own table pointers."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_card_chain_probe import *

MENU=DATA+0x12000
FILL=0x4e0ee0
OWNER=0x5d1a80
LENGTH=0x17d0
def window(c,seed,j):
    case=setup(seed,j*10+9,PREVIOUS)
    records=case[1]
    check(len(records)==41 and BOOST_KIND in case[2],'whole card list')
    data=bytearray(bound(c,case))
    for k,ptr in enumerate(records):
        p=ptr-BUFFER+0x54
        put(data,p,(get(data,p)&~8)|(8 if k in (0,40)else 0))
    put(data,ENEMY-BUFFER+0x5170,0x100000)
    panel=bytearray(keyed(seed,'menu/'+str(j)).randbytes(LENGTH));put(panel,0x17b8,j%2)
    c.write(BUFFER,bytes(data));c.write(MENU,bytes(panel))
    own=(c.read(BUFFER,SIZE),c.read(MENU,LENGTH))
    def play(state,selected):
        d,b=state
        c.write(BUFFER,d);c.write(MENU,b);c.writes.clear();c.trace.clear()
        result=c.call(FILL,ecx=MENU,clobber=j)
        check(result==0 and all(MENU<=p and p+n<=MENU+LENGTH for p,n in c.writes),'menu write')
        output=bytearray(b);put(output,0x3a4,41)
        values=records if get(b,0x17b8)else reversed(records)
        for k,ptr in enumerate(values):put(output,0xfb8+4*k,ptr)
        check(c.read(MENU,LENGTH)==output,'collection order')
        c.writes.clear()
        prior=c.call(PREVIOUS,ecx=WATCH,args=(records[1],0),clobber=j)
        event=j+5
        value=c.call(ADJUST,ecx=WATCH,args=(ENEMY,event),clobber=j)
        flags=c.call(COLLECT,ecx=WATCH,args=(event,),clobber=j)
        check(not c.writes and c.read(BUFFER,SIZE)==d,'card state changed')
        check(get(c.read(c.addr[OWNER],4))==WATCH and prior==selected,'wrong selection')
        check(value==event*3//2 and flags==0 and len(c.trace)==82,'virtual chain')
        check(sum(row[0]==BOOST for row in c.trace)==1 and sum(row[0]==NORMAL for row in c.trace)==41,'callback identity')
        return bytes(output)+repr((prior,value,flags,c.trace)).encode()
    direct=play(own,records[0])
    first=records[0]-BUFFER+0x54
    wrong_data=paint(own[0],first,get(own[0],first)&~8)
    wrong_menu=paint(own[1],0x17b8,1-j%2)
    predicted=play((wrong_data,wrong_menu),records[-1])
    stale_selection=play((wrong_data,own[1]),records[-1])
    stale_direction=play((own[0],wrong_menu),records[0])
    check(len({direct,predicted,stale_direction,stale_selection})==4,'omitted list state not detected')
    check(direct==play(own,records[0]),'list replay changed')
    return direct

def direct(seed,n):
    plan,cpu=start();hashes={m:hashlib.sha256()for m in cpu};stats=Counter()
    for c in cpu.values():
        initialise(c,PREVIOUS,plan)
        ptr=c.addr[OWNER];c.v.mem_protect(ptr&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
        c.v.mem_write(ptr,word(WATCH))
    for j in range(n):
        for m,c in cpu.items():
            hashes[m].update(window(c,seed,j))
            stats.update(['restored','stale_selection','stale_direction','boosted'])
    dig={m:v.hexdigest()for m,v in hashes.items()}
    check(len(set(dig.values()))==1,'different card client state')
    return dict(summary=dict(roots=4,cases=n,windows=n,invocations=sum(c.calls for c in cpu.values()),failures=0),
                history=stats,hashes=dig,expected=dig['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
