"""Run an actual step to its finish code, then invoke its registered cleanup against live local state.
Also reverse the order of the two side cleanups, rewind and verify both pointers and allocation identities."""
import sys
sys.path[:0]=['/judge','/libpy']
from teardown_probe import *
UPDATE=0x4ba6d0
SPEED=0x5c6418
SLOTS=0x596da0
TICK=0x4026c0
def setup_clock(c):
    setup(c)
    check(get(c.read(c.addr[SLOTS],4))==c.addr[SPEED],'invalid speed binding')
    img=c.img
    if c.mode=='R':check(img.read(0x4b9e2f,5)==b'\x68'+word(UPDATE) and img.read(0x4b9e70,7)==b'\xc7\x40\x10'+word(EXIT),'reference registration')
def load_state(c,state,answer,rate):
    c.done.clear();restore(c,state,answer)
    c.v.mem_write(c.addr[SPEED],word(fbits(rate)))
    check(snapshot(c)==state and c.read(c.addr[GUARD],48)==INIT,'restored state differs')
def finish(c,fn,current,args,k):
    if fn in SIDES:
        # The stand-alone oracle owns one target. Preserve all other allocations explicitly.
        b,g,all_owners=current;position=SIDES[fn]-BASE+60*args['ecx']
        target=get(g[BASE],position)
        check(not target or all_owners.count(target)==1,'target not owned')
        (b2,g2,cleared),ret,events,_=predict(fn,(b,g,[target]if target else []),args)
        check(not any(cleared),'still owned')
        expected=(b2,g2,[0 if p==target else p for p in all_owners])
    else:expected,ret,events,_=predict(fn,current,args)
    out=call(c,fn,args,k)
    check(out==(expected,ret,events)and not c.bad,'unexpected cleanup')
    return out[0],hashlib.sha256(bundle(*out)).digest()
def sequence(c,initial,rate,first_only=False):
    current=initial;checks=[]
    for step in range(10):
        data,glob,own=current
        duration=get(data,ITEM-DATA+0x1c);tick=get(data,ITEM-DATA+0x34)
        expected=bytearray(data);put(expected,ITEM-DATA+0x18,255)
        code=7 if tick>=duration else 1
        if code==1:
            put(expected,ITEM-DATA+0x30,tick);put(expected,ITEM-DATA+0x34,tick+rate);put(expected,ITEM-DATA+0x38,fbits(tick+rate))
        c.trace.clear()
        result=c.call(UPDATE,args=(ITEM,),pop=0,clobber=step)
        current=snapshot(c)
        check(not c.bad and result==code and current==(bytes(expected),glob,own),'wrong tick before cleanup')
        checks.append(hashlib.sha256(bundle(current,result,c.trace)).digest())
        if first_only:return current,checks
        if code==7:
            out,digest=finish(c,EXIT,current,dict(args=(ITEM,),pop=0),step)
            check(out[2]==[0]and c.done==[ITEM],'failed release')
            return out,checks+[digest]
    raise ValueError('missing end code')
def timer_test(c,st,reply,history):
    load_state(c,st,reply,1);before=snapshot(c)
    direct,truth=sequence(c,before,1)
    load_state(c,before,reply,1)
    mid,first=sequence(c,before,1,True)
    evidence=[]
    for start,cut in [(before,0),(mid,1)]:
        load_state(c,start,reply,2)
        wrong,forecast=sequence(c,start,2)
        check(forecast!=truth[cut:] and len(forecast)<len(truth)-cut,'unchanged finish step')
        old=ITEM-DATA+0x30
        stale=start[0][:old]+wrong[0][old:old+20]+start[0][old+20:],start[1],start[2]
        load_state(c,stale,reply,1)
        stale_end,stale_timeline=sequence(c,stale,1)
        check(stale_timeline!=truth[cut:] and len(stale_timeline)==2,'stale clock not detected')
        history['omitted_clock']+=1
        load_state(c,start,reply,1);corrected,h=sequence(c,start,1)
        check(corrected==direct and h==truth[cut:],'restored release not identical')
        if cut:check(first+h==truth,'midpoint history')
        history['midpoint'if cut else 'restored']+=1
        evidence.extend(truth+forecast+stale_timeline+h)
    return hashlib.sha256(b''.join(evidence)).digest()
def side_test(c,st,reply,a,side,history):
    def two(begin,start):
        logs=[];now=begin
        for n,k in enumerate((start,1-start,start)):
            prior=now
            now,h=finish(c,a,now,dict(ecx=k),n);logs.append(h)
            if n<2:check(now[2].count(0)==n+1,'incorrect side ownership')
            else:check(not c.done and prior==now,'already empty side')
            if n==0:checkpoint=now
            if n!=2:
                c.original=now[2]
                c.done.clear()
                check(snapshot(c)==now,'state changed between calls')
        return now,checkpoint,b''.join(logs)
    load_state(c,st,reply,1);before=snapshot(c)
    end,mid,gold=two(before,side)
    load_state(c,before,reply,1);finish_state,bad,h=two(before,1-side)
    check(h!=gold and finish_state==end and bad!=mid,'side prediction did not isolate ordering')
    # Omitting the side pointer leaves a consistent empty branch at the virtual caller,
    # while the independent ownership table still has both objects.
    offset=SIDES[a]+60*side-BASE
    g=before[1].copy();g[BASE]=paint(g[BASE],offset,get(end[1][BASE],offset))
    partial=before[0],g,before[2]
    load_state(c,partial,reply,1)
    out=call(c,a,dict(ecx=side),901)
    check(out[0]==partial and out[0]!=mid and not c.done and not c.bad,'side omission invisible')
    history['omitted_side']+=1
    load_state(c,before,reply,1);after,mid2,replay=two(before,side)
    check((end,mid,gold)==(after,mid2,replay),'correction not identical')
    history['restored']+=1
    return hashlib.sha256(gold+h+bundle(*out)+replay).digest()
def history(seed,n):
    plan,cpus=start();totals=Counter();hs={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():setup_clock(c)
    for a in (EXIT,*SIDES):
        r=keyed(seed,hex(a)+'-rollback')
        for j in range(n):
            (b,g,own),params,_,reply=fixture(r,1,EXIT)
            if a==EXIT:
                buf=bytearray(b)
                for off,v in [(0x1c,3+j%3),(0x30,-1),(0x34,0),(0x38,0),(0x3c,0),(0x40,1)]:put(buf,ITEM-DATA+off,v)
                state=bytes(buf),g,[ITEM];totals['timed']+=1
            else:
                cells=[ITEM,ITEM+BLOCK];r.shuffle(cells)
                b=paint(b,ITEM+BLOCK-DATA,TABLE);offset=SIDES[a]-BASE
                g[BASE]=paint(paint(g[BASE],offset,cells[0]),offset+60,cells[1])
                state=b,g,[ITEM,ITEM+BLOCK];totals['sides']+=1
            for m,c in cpus.items():
                try:d=timer_test(c,state,reply,totals)if a==EXIT else side_test(c,state,reply,a,j%2,totals)
                except Exception as e:raise ValueError((m,j,hex(a),c.bad[:2],c.trace[:3],str(e)))from e
                if m=='R':ref=d
                check(d==ref,'cross-image rollback result');hs[m].update(d)
    check(totals['omitted_clock']==6*n and totals['omitted_side']==24*n and totals['restored']==27*n and totals['midpoint']==3*n,'missing control')
    out={m:v.hexdigest()for m,v in hs.items()}
    return dict(summary=dict(roots=10,cases=n*9,windows=n*9,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
           history=totals,hashes=out,expected=out['R'],differences={},
           domain='Advance the duration-limited update to return 7, then invoke the registered cleanup directly. Reverse two live side releases. External virtual method, original lock and heap simulated. Not the whole task scheduler.')
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
