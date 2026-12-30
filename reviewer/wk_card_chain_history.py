"""Recover a panel after a visible signal, then restore a curved beam's time.
Numeric object advances and the panel callback run inside each image."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_card_chain_panel as panel
import wk_card_chain_scene as scene
from collections import Counter

def panel_input(seed,j):
    # Keep the center active for this window. The direct corpus also covers all corners ending.
    data,rate=panel.initial(seed,16*j+(j%15))
    data=bytearray(data)
    data[:panel.WIDTH]=bytes(panel.WIDTH)
    put(data,0x570,panel.PANEL);put(data,0x574,0x1f10)
    put(data,0x604,1);put(data,0x2c,-1);put(data,0x454,0x47+j)
    put(data,0x4bc,0x80000 if j%3==1 else 0)
    return bytes(data),rate

def changed(data,code):
    out=bytearray(data)
    put(out,0x454,code)
    put(out,panel.PANEL-panel.STORE+0x1f04,(0,1,0,3)[code-7])
    put(out,0x18,(35,23,43,35)[code-7])
    out[0x4cd]=2 if code==8 else 0
    if not get(out,0x4bc)&0x80000:out[0x4ce]=1
    for k in range(4):
        p=panel.PANEL-panel.STORE+panel.WIDTH*k+0x614
        struct.pack_into('<3f',out,p,320.,240.,0.)
    return bytes(out)

def panel_window(c,before,rate,j):
    offset=panel.STORE-scene.BASE
    c.size=offset+len(before)
    c.v.mem_write(scene.beam.TABLE,word(panel.BANK))
    c.v.mem_write(c.addr[panel.SLOTS],word(c.addr[panel.SPEED]))
    c.v.mem_write(c.addr[panel.SPEED],word(rate))
    c.write(panel.STORE,before)
    own=c.read(panel.STORE,len(before))
    check(own==before,'panel input drift')
    def execute(data,code):
        c.write(panel.STORE,data)
        c.trace.clear();c.seh.clear();c.stray.clear()
        c.call(scene.INTERRUPT,ecx=panel.OWNER,args=(code,),clobber=j,limit=100000)
        state=changed(data,code)
        check(c.read(panel.STORE,len(data))==state,'action did not position panel')
        check(c.trace==[('action',1,offset,code,get(data,0x454)),('advance',offset),('speed',rate)],'notification order')
        c.trace.clear()
        ret=c.call(panel.PANEL_STEP,args=(panel.OWNER,),pop=0,clobber=j,limit=150000)
        after=c.read(panel.STORE,len(data))
        trace=[(k,w+scene.BASE if k=='advance'else w)for k,w in c.trace]
        check((after,trace,ret)==panel.expected(state,rate),'panel transition')
        check(not c.stray and c.read(0,4)==word(MASK)and c.read(c.addr[panel.SPEED],4)==word(rate),'panel memory or time state')
        check(len(c.seh)%2==0 and all(STACK-65536<=x<STACK and y==MASK for x,y in zip(c.seh[::2],c.seh[1::2])),'unpaired registration')
        return after,trace,ret
    code=7+j%4
    desired=execute(own,code)
    predicted=execute(own,8 if code==7 else 7)
    check(desired!=predicted,'alternative signal invisible')
    stale=paint(own,panel.FRAME,get(predicted[0],panel.FRAME))
    check(execute(stale,code)!=desired,'lost frame undetected')
    check(execute(own,code)==desired,'replayed signal changed')
    return panel.digest(desired)

def beam_window(c,case,j):
    before=case[0]
    c.write(scene.BASE,before)
    own=c.read(scene.BASE,len(before))
    check(before==own,'beam snapshot drift')
    def evaluate(state):
        return scene.invoke(c,scene.CURVE,j,(state,*case[1:]))
    desired=evaluate(own)
    check(desired==(case[1],case[4],case[3]),'beam direct result')
    guessed=paint(own,scene.beam.ACTOR+0x54,fbits(500.5))
    predicted=evaluate(guessed)
    check(predicted!=desired,'alternative time invisible')
    t=scene.beam.ACTOR+0x54
    wrong=paint(own,t,get(predicted[0],t))
    check(evaluate(wrong)!=desired,'lost fraction undetected')
    check(evaluate(own)==desired,'replayed beam changed')
    return panel.digest(desired)

def direct(seed,n):
    _,panels=start();_,beams=start();stats=Counter()
    for c in panels.values():scene.setup(c,scene.INTERRUPT)
    for c in beams.values():scene.setup(c,scene.CURVE)
    hashes={m:hashlib.sha256()for m in panels}
    for j in range(n):
        before,rate=panel_input(seed,j)
        case=scene.curve(seed,j*7+(j%2))
        for m,c in panels.items():
            hashes[m].update(panel_window(c,before,rate,j))
            hashes[m].update(beam_window(beams[m],case,j))
            stats.update(['signal_'+str(7+j%4),'restored_panel','stale_frame','restored_curve','stale_fraction'])
    counts={m:q.hexdigest()for m,q in hashes.items()}
    check(len(set(counts.values()))==1,'combined state divergence')
    return dict(summary=dict(roots=3,cases=2*n,windows=2*n,invocations=sum(c.calls for c in [*panels.values(),*beams.values()]),failures=0),
                hashes=counts,history=stats,expected=counts['R'],differences={},additional_credit=0)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
