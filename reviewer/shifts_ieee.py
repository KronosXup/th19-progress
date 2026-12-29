"""Pure state rules for updates plus endpoint observations. No PE reads and no delegation to another CPU."""
import sys
sys.path[:0]=['/judge','/libpy']
from shifts_probe import *
P=OBJ-DATA
def quotient(n,d):
    if d: return rnd(n/d)
    # DIVSS with masked exceptions retains signed infinity or the negative indefinite quiet NaN.
    if n==0.:return single(0xffc00000)
    return single(0xff800000 if (fbits(n)^fbits(d))&0x80000000 else 0x7f800000)
def simulate(a,source,cfg):
    data,view,stream,env=map(bytearray,source);log=[];tags=[]
    cur=i(data,P+0x34);elapsed=f(data,P+0x38);dur=i(data,P+0x1c)
    v0=i(data,P+0x20);v1=i(data,P+0x24);v2=i(data,P+0x28);phase=i(data,P+0x2c);side=i(data,P+0x44)
    end=cfg['end'];flags=get(data,0x940)if cfg['paused']else 0
    def finish(ret):
        tags.append('void'if ret is None else 'end' if ret==7 else'keep')
        return (tuple(map(bytes,(data,view,stream,env))),ret,log,tags)
    def alpha(x):put(data,P+0x18,x)
    def tick():
        log.append((TICK,data[P+0x18:P+0x44].hex()));tags.append('tick')
        rate=single(cfg['rate']);old=i(data,P+0x34);fract=f(data,P+0x38)
        put(data,P+0x3c,0);put(data,P+0x30,old)
        if not cfg['hook']or rnd(.99)<rate<rnd(1.01):
            new=old+1;nextf=rnd(fract+1.)
        else:
            new=int(rnd(fract+rate));nextf=rnd(fract+rate)
        put(data,P+0x34,new);store(data,P+0x38,nextf)
        return new,nextf
    def direction():
        state=get(stream,4)
        log.extend([(NEXT,state,data[P+0x30:P+0x44].hex()),(ENTER,),(LEAVE,)])
        state=(state*48271)%2147483647
        put(stream,4,state);put(stream,20,state)
        return state%get(stream,16)%3
    if a in TIMED:
        if end and a not in (0x4ba6d0,0x4ba700):
            tags.append('stop_flag');return finish(7)
        if a in TIMED[:2]:
            one=a==0x4ba010
            if one and (not cfg['paused'] or flags&0x77):
                tags.append('paused'if cfg['paused']else'no_status');return finish(1)
            now,t=tick()
            if one:
                if now<v0:
                    gain=quotient(t,rnd(v0))
                    tags.append('rise')
                elif now<v0+v1:
                    gain=1.;tags.append('level')
                elif now<v0+v1+v2:
                    gain=rnd(rnd(rnd((v0+v1+v2)&MASK)-t)/rnd(v2&MASK));tags.append('fall')
                else:return finish(7)
                size=rnd(rnd(dur)*gain)
            else:
                if now>=dur:return finish(7)
                size=rnd(rnd(v0)+quotient(rnd(rnd(v1-v0)*t),rnd(dur)))
            scale=single(cfg['scale']);axes=[direction(),direction()]
            tags.extend([f'axes_{axes[0]}{axes[1]}',f'side_{side}'])
            for axis,key in enumerate(axes):
                raw=(0.,size,-size)[key]
                multiplier=size if not one and not axis and key==2 else raw
                shift=0. if not key else rnd(multiplier*scale)
                store(view,ACTIVE[3]+0x14c+(side if one else 2)*8+axis*4,raw)
                for idx in ([1] if one else [1,0,2]):store(view,ACTIVE[idx]+0x14c+side*8+axis*4,shift)
            return finish(1)
        if a==0x4ba520:
            if cur<dur:
                opacity=get(data,P+0x24)>>24
                val=opacity-int(rnd(rnd(rnd(opacity)*elapsed)/rnd(dur)))
                alpha(max(val,0));tags.append('decay' if val>=0 else 'floor')
            else:
                alpha(0);put(data,P+0x20,v0-1)
                if v0<=1:return finish(7)
                fl=get(data,P+0x40)
                if not fl&1:
                    put(data,P+0x40,fl|1);put(data,P+0x3c,0);tags.append('new_clock')
                put(data,P+0x30,-1);put(data,P+0x34,0);store(data,P+0x38,0.)
                tags.append('repeat')
        elif a==0x4ba6d0:
            alpha(255)
            if cur>=dur:return finish(7)
        elif a==0x4ba700:
            if phase:
                if cur>8:return finish(7)
                alpha(128-int(rnd(rnd(elapsed*128.)/8.)));tags.append('lower')
            elif dur and cur<=dur:
                alpha(int(rnd(rnd(elapsed*128.)/rnd(dur))));tags.append('raise')
            else:tags.append('hold_zero' if not dur else 'hold_past')
        elif a==0x4ba7f0:
            if dur:alpha(255 if cur>=dur else max(0,int(rnd(rnd(elapsed*255.)/rnd(dur)))))
            if cur>=dur+2:return finish(7)
            if flags&5:tags.append('pause_after_alpha');return finish(1)
        else:
            check(a==0x4bab60,'unknown update')
            if dur:alpha(max(0,int(rnd(255.-rnd(rnd(elapsed*255.)/rnd(dur))))))
            if cur>=dur:return finish(7)
        tick();return finish(1)
    def emit(k,*args):
        log.append((k,args,data[0x1c0:0x1d4].hex(),get(view,0x904),get(view,0x908),env[:20].hex(),env[20:24].hex(),env[24:].hex()))
    def flush():
        count=get(env,20)
        if not count:return
        tags.append('pending')
        emit(89,DEV,0x144);emit(83,DEV,4,(count*2)&MASK,get(env,28),28)
        put(data,0x1c0,get(data,0x1c0)+1);put(env,28,get(env,24));put(env,20,0)
    def select():
        pos=ACTIVE[2];put(view,0x904,pos)
        emit(PROJ,pos,pos+0xe0);flush();emit(44,DEV,2,pos+0x60);emit(44,DEV,3,pos+0xa0)
        data[0x1c4:0x1cc]=view[pos+0x14c:pos+0x154]
        emit(47,DEV,pos+0x104)
        data[0x1c4:0x1cc]=view[pos+0x15c:pos+0x164]
        store(data,0x1cc,rnd(i(view,pos+0xfc)));store(data,0x1d0,rnd(i(view,pos+0x100)));put(view,0x908,0)
    tint=(v0|(get(data,P+0x18)<<24))&MASK
    if a==DRAW:
        rect=struct.unpack('<4f',data[P:P+16]);tint=cfg['color']
    elif a==0x4ba490:
        w,h,x,y=map(rnd,struct.unpack('<4i',cfg['field']))
        rect=(x,y,rnd(x+w),rnd(y+h));tint=((v1&0xffffff)|(get(data,P+0x18)<<24))&MASK
    elif a==0x4ba5f0:
        left=328. if side==1 else 16.;rect=(left,16.,left+296.,464.);tags.append('right'if side==1 else'left')
    else:
        rect=(0.,0.,*map(rnd,struct.unpack('<2i',cfg['screen'])))
        if a==0x4ba880:flush();select()
    log.append((DRAW,struct.pack('<4f',*rect).hex(),tint))
    flush();tags.append('submission')
    x,y=f(data,0x1cc),f(data,0x1d0)
    vertex=b''.join(struct.pack('<4fI',rnd(rect[u]+x),rnd(rect[v]+y),0.,1.,tint)for u,v in [(0,1),(2,1),(0,3),(2,3)])
    for slot,val in [(4,2),(1,2),(5,0),(2,0)]:emit(67,DEV,0,slot,val)
    emit(57,DEV,20,6);emit(89,DEV,0x44);emit(83,DEV,5,2,vertex.hex(),20)
    put(env,0,-1);put(env,4,0xffffff0b);put(env,16,0)
    for slot,val in [(4,4),(1,4),(5,2),(2,2)]:emit(67,DEV,0,slot,val)
    return finish(None if a==DRAW else 1)
def pack(state,ret,events,trace):
    return b''.join(state)+(b''if ret is None else word(ret))+repr((events,trace)).encode()
def run(seed,n):
    plan,cpus=start();obs={};errors={};failures=0
    for c in cpus.values():setup(c)
    for a in ALL:
        h=hex(a);r=keyed(seed,h);row=plan['procedures'][h];stats=Counter()
        expect=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpus};fails=0
        for j in range(n):
            state,cfg=fixture(r,j,a)
            wanted,ret,events,tags=simulate(a,state,cfg);stats.update(tags)
            for m,c in cpus.items():
                prepare(c,state,cfg)
                result,value,observed,writes=invoke(c,a,cfg,j)
                if m=='R':
                    reference_trace=writes
                    prediction=pack(wanted,ret,events,reference_trace);expect.update(prediction)
                actual=pack(result,value,observed,writes);hashes[m].update(actual)
                if actual!=prediction or c.bad:
                    diff=mismatch(actual,prediction);fails+=1
                    first=mismatch(events,observed)
                    errors.setdefault(h,{}).setdefault(m,dict(case=j,offset=diff,near=[d[diff:diff+20].hex()for d in [actual,prediction]]if diff is not None else None,
                        event=[first,str(observed[first])[:290],str(events[first])[:290]]if first is not None else None,ret=[value,ret],outside=c.bad[:3],
                        writes=[writes,reference_trace]if writes!=reference_trace else None))
                    c.bad.clear()
        blocks={m:coverage(c,plan,a)for m,c in cpus.items()}
        obs[h]=dict(cases=n,failures=fails,paths=stats,models=row['details'].get('models',[]),expected=expect.hexdigest(),
                 hashes={m:b.hexdigest()for m,b in hashes.items()},blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
        failures+=fails
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=failures),observations=obs,differences=errors)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
