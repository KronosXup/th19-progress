"""Use the previously reviewed two-slot ABI fixtures together with real 54E960.
Only OS synchronization is supplied. The 41 reference vtables are observed in the
original artifact and the compiled collect function executes on both layouts."""
import sys
sys.path[:0]=['/judge','/libpy']
import launch_direct_probe as live
from launch_direct_probe import *
import wk_card_chain_probe as cards
OLD_CONNECT=live.connect
OLD_PLAY=live.play
OLD_MAKE=live.make
OLD_VERIFY=live.verify
NODES=DATA+0x7000
TABLES=cards.LOCAL_VTABLES
def connected(c,plan,roots):
    OLD_CONNECT(c,plan,roots)
    c.received=[]
    for h in (cards.NORMAL,cards.BOOST):
        row=plan['anchors'][hex(h)]
        check(sha(c.read(c.addr[h],row['width']))==row['required_digest'],'different dispatch')
    if c.mode=='R':
        for i in range(cards.COUNT):
            p=cards.TABLE+cards.STRIDE*i+40
            check(p in c.img.reloc and p+4 in c.img.reloc and get(c.read(p,4))==cards.NORMAL and get(c.read(p+4,4))==(cards.BOOST if i==cards.BOOST_KIND else cards.DEFAULT),'vtable drift')
    def listener(v,p,n,u):
        c.received.append((v.reg_read(CX),get(c.read(v.reg_read(SP)+4,4))))
    at=c.addr[cards.NORMAL]
    c.v.hook_add(UC_HOOK_CODE,listener,begin=at,end=at)
def request(seed,j,h,group):
    state,glob,args,cfg=OLD_MAKE(seed,j,h,group)
    b=bytearray(state[9]);count=(0,1,2,4,11,41)[(j//2)%6]
    root=WATCH+0x1c
    w(b,root,0,NODES+12 if count else 0,0,0,count)
    if j%2:
        b[RULE+0x32-STATE]=1
        b[RULE+0x33-STATE]=0
    cfg.update(listeners=count,alternate=bool(j%2))
    state[9]=bytes(b)
    return state,glob,args,cfg
def play_chain(c,t):
    cfg=t[-1];count=cfg['listeners']
    nodes=[NODES+128*i for i in range(count)]
    kinds=[(11*i+cfg['tick'])%cards.COUNT for i in range(count)]
    data=bytearray(cards.SIZE)
    for i,p in enumerate(nodes):
        put(data,p-cards.BUFFER+4,kinds[i])
        struct.pack_into('<4I',data,p-cards.BUFFER+12,p,nodes[i+1]+12 if i+1<count else 0,nodes[i-1]+12 if i else WATCH+0x1c,WATCH+0x1c)
    bound=cards.bound(c,(bytes(data),nodes,kinds))
    region=bound[NODES-cards.BUFFER:NODES-cards.BUFFER+128*cards.COUNT]
    tables=bound[TABLES-cards.BUFFER:TABLES-cards.BUFFER+cards.STRIDE*cards.COUNT]
    c.write(NODES,region);c.write(TABLES,tables)
    c.received.clear()
    state,ops,ret=OLD_PLAY(c,t)
    check(c.read(NODES,len(region))==region and c.read(TABLES,len(tables))==tables,'list mutation')
    check(c.received==[(n,SLOT)for n in nodes],'listener order or argument changed')
    return state,ops+tuple(('listener',p,slot)for p,slot in c.received),ret
def verify_chain(observed,t):
    OLD_VERIFY(observed,t)
    check(sum(v[0]=='listener'for v in observed[1])==t[-1]['listeners'],'unsupported callback')
live.connect=connected;live.make=request;live.play=play_chain;live.verify=verify_chain
if __name__=='__main__':print(json.dumps(live.exercise(sys.argv[1],int(sys.argv[2]),sys.argv[3])))
