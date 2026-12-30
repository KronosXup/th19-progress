"""Rewind an EX activation through position changes, recycled animation handles and fresh shots."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_abi_pl16_wave_probe import *
from wk_abi_exwave_history import scenario
def window(c,start_scene,call,j):
    paths=Counter();side=load4(start_scene[0][0],ROLE+0xcc)
    cost=(100,90,90,80)[max(0,start_scene[0][2])]
    c.booted=False
    restore_scene(c,start_scene)
    c.booted=True
    boot=execute(c,BOOT,dict(ecx=POOL,args=(side,),clobber=j))
    initial=capture(c,start_scene,boot)
    check(initial[1:]==start_scene[1:]and not boot[1]and not boot[4]and rd(c,FREE+4)==POOL,'boot failure')
    slot_off=start_scene[4];token=get(start_scene[1],slot_off+0x4d8)
    check(token==load4(initial[0][0],ROLE+0xd4)and slot_off==slot(token&65535),'initial handle')
    def update(state,k,wrong=False,omit=False):
        data,g,opponent,scale,_,_=state
        b=bytearray(data[0])
        def input_word(addr,n):
            set4(b,addr,n);c.write(addr,word(n))
        before=load4(b,METER+28);add=0 if wrong else (cost,2*cost+9,cost-1,cost+4)[k]
        input_word(METER+28,before+add)
        x,y,z=struct.unpack('<fff',opponent)
        foe=struct.pack('<fff',x+(-30 if wrong else 7),y+(28 if wrong else -8),z)
        c.write(OTHER_PLAYER+0x68c,foe)
        # Between updates a manager may reuse the same occupied slot for a later generation.
        if k==2 and not omit:
            g=paint(g,slot_off+0x4d8,token+0x10000);c.write(ROOT+slot_off+0x4d8,word(token+0x10000))
        if k==3:input_word(ROLE+0xd4,token+0x10000)
        identity=get(g,slot_off+0x4d8)==load4(b,ROLE+0xd4)
        now=((bytes(b),*data[1:]),g,foe,scale,slot_off if identity else None,0 if identity else 2)
        truth,obj=predict(now,Counter());out=execute(c,TARGET,call);scene=capture(c,now,out)
        err=investigate(truth,obj,out,scene[1]);check(not err,'frame divergence '+str((k,j,err))[:380])
        chronological=projection(out)if c.mode=='R'else out[3]
        writes=[ev for ev in chronological if ROOT<=ev[0]<ROOT+WIDTH]
        check(bool(writes)==identity,'stale handle wrote position')
        record=sign(out,scene[1])+hashlib.sha256(repr((chronological,out[5])).encode()).digest()
        return scene,record
    warm=update(initial,0);saved=warm[0]
    check(rd(c,ACTIVE+4)==POOL and rd(c,FREE+4)==POOL+SLOT_WIDTH,'live slot')
    first=update(saved,1);middle=first[0]
    second=update(middle,2);last=update(second[0],3)
    def world(scene):return scene[1][slot_off+0x614:slot_off+0x620]
    check(world(saved)!=world(middle)and world(second[0])==world(middle)and world(last[0])!=world(middle),'stale and rebound effect')
    paths['stale_and_rebound']+=1
    restore_scene(c,middle)
    replay=update(middle,2);check(replay==second and update(replay[0],3)==last,'midpoint')
    paths['midpoint']+=1
    restore_scene(c,saved);forecast=update(saved,1,wrong=True)
    check(world(forecast[0])!=world(middle)and forecast[0][0][1]==saved[0][1]and forecast[1]!=first[1],'undetected prediction')
    restore_scene(c,saved)
    corrected=update(saved,1);again=update(corrected[0],2);final=update(again[0],3)
    check((corrected,again,final)==(first,second,last),'replay drift')
    paths['corrected']+=1
    seq=[sign(boot,initial[1]),warm[1],first[1],second[1],last[1],forecast[1]]
    restore_scene(c,middle);stale=update(middle,2,omit=True)
    check(world(stale[0])!=world(second[0])and stale[1][32:]!=second[1][32:],'missing generation')
    paths['omitted_generation']+=1;seq.append(stale[1])
    lost=(middle[0],saved[1],*middle[2:]);restore_scene(c,lost)
    previous=update(lost,2)
    check(world(previous[0])!=world(second[0])and previous[1]!=second[1],'lost prior position not detected')
    paths['omitted_position']+=1;seq.append(previous[1])
    for what in ('rng','clock','serial','foe'):
        base=saved[0]
        if what=='rng':data=base[0],middle[0][1],*base[2:]
        elif what=='foe':data=base
        else:
            start,n=(ROLE+0x88,20)if what=='clock'else(SERIAL,4)
            cut=start-BASE;mem=bytearray(base[0])
            donor=middle[0][0]
            if what=='clock' and base[3]==0.:
                # A paused clock is unchanged by a second frame. Preserve that
                # replay and use this same CPU's unpaused forecast as the bad clock.
                check(donor[cut:cut+n]==mem[cut:cut+n],'unexpected paused tick')
                moving=((*base[:3],1.,base[4]),*saved[1:])
                restore_scene(c,moving)
                advance,proof=update(moving,1)
                donor=advance[0][0]
                paths['paused_forecast']+=1;seq.append(proof)
            mem[cut:cut+n]=donor[cut:cut+n]
            data=(bytes(mem),*base[1:])
        partial=(data,saved[1],middle[2]if what=='foe'else saved[2],*saved[3:])
        check(partial!=saved,'empty omission '+what)
        restore_scene(c,partial);out=update(partial,1)
        check(out[1][32:]!=first[1][32:]and out[0]!=middle,'missed '+what)
        paths['omitted_'+what]+=1;seq.append(out[1])
    return b''.join(seq),paths
def history(seed,n):
    plan,cpus=start();counters=Counter();hashes={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():locate(c,plan)
    for j in range(n):
        scene,call=prepare(*scenario(seed,j,TARGET),seed,j,True)
        for m,c in cpus.items():
            try:record,counts=window(c,scene,call,j)
            except Exception as e:raise ValueError(str((j,m))+str(e))from e
            if m=='R':ref=record
            check(record==ref,'different live replay')
            hashes[m].update(record);counters.update(counts)
    result={m:x.hexdigest()for m,x in hashes.items()}
    check(len(set(result.values()))==1,'different replay hashes')
    return dict(summary=dict(cases=n,windows=n,invocations=sum(c.calls for c in cpus.values()),roots=1,failures=0),
                history=counters,hashes=result,expected=result['R'],differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
