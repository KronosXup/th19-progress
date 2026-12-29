"""Exercise the ten callback pairs already selected by the task table.
No scheduling, device output, destruction or full-frame equivalence claim."""
import sys
sys.path[:0]=['/judge','/libpy']
from shifts_ieee import *
PAIRS=[(0x4bab60,0x4ba880),(0x4ba250,None),(0x4ba7f0,0x4ba790),(0x4bab60,0x4ba790),
       (0x4ba520,0x4ba490),(0x4ba7f0,0x4ba880),(0x4ba700,0x4ba670),(0x4ba700,0x4ba5f0),
       (0x4ba010,None),(0x4ba6d0,0x4ba670)]
def verified_pairs(img):
    # Walk just the original switch arms, following unconditional branches until the common epilogue.
    check(img.read(0x4b9d54,7)==bytes.fromhex('ff249dd49e4b00'),'other dispatch table')
    for index,(step,emit) in enumerate(PAIRS):
        p=get(img.read(0x4b9ed4+4*index,4))
        items=[];targets=[]
        for _ in range(70):
            check(0x4b9d5b<=p<=0x4b9e70,'invalid registration target')
            if p==0x4b9e6c:break
            ins=next(dis.disasm(img.read(p,15),p));p+=ins.size
            if ins.mnemonic=='jmp':p=ins.operands[0].imm
            elif ins.mnemonic=='push'and ins.operands[0].type==2 and ins.operands[0].imm in ALL:items.append(ins.operands[0].imm)
            elif ins.mnemonic=='call':targets.append(ins.operands[0].imm)
        check(p==0x4b9e6c and items==[k for k in (step,emit)if k],'wrong callback arm')
        check(targets==([0x4d5a60,0x4d5c70]+([0x4d5a60,0x4d5bb0]if emit else [])),'wrong callback registration sequence')
def initial(seed,slot,j):
    a,emit=PAIRS[slot]
    r=keyed(seed,'screen/'+str(slot)+'/'+str(j));state,env=fixture(r,j,a)
    data,view,stream,extra=map(bytearray,state)
    put(data,P+0x10,slot);put(data,P+0x18,255 if slot==3 else 0)
    put(data,P+0x1c,9 if slot!=4 else 3);put(data,P+0x2c,0)
    if slot==1:put(data,P+0x20,16);put(data,P+0x24,4)
    if slot==4:put(data,P+0x20,4);put(data,P+0x24,r.randrange(0x40000000,0x100000000))
    if slot==8:put(data,P+0x20,3);put(data,P+0x24,8)
    put(data,P+0x28,0)
    put(data,P+0x30,-1);put(data,P+0x34,0);put(data,P+0x38,0)
    put(data,P+0x3c,0);put(data,P+0x40,1);put(data,P+0x44,j%2)
    put(data,0x940,0);put(stream,4,r.randint(1,2147483645));put(stream,16,0xffff00)
    put(extra,20,j%5+1);put(extra,0,r.randint(0,65535))
    env.update(paused=PAUSED,end=0,rate=fbits([.5,.75,1.0,1.25][j%4]),hook=True,scale=fbits([1.5,.5,1.0][j%3]))
    return tuple(map(bytes,(data,view,stream,extra))),env
def tick_frame(c,slot,cfg,j):
    step,emit=PAIRS[slot];chunks=[]
    for a in [step,emit]:
        if a is None:break
        ref,ret,events,_=simulate(a,snapshot(c),cfg)
        observed=invoke(c,a,cfg,j)
        check((ref,ret,events)==observed[:3] and not c.bad,'state, endpoint or boundary')
        chunks.append(hashlib.sha256(pack(*observed)).digest())
        if ret==7:break
    return b''.join(chunks)
def series(c,slot,cfg,n):
    out=[]
    for k in range(n):out.append((tick_frame(c,slot,cfg,k),snapshot(c)))
    return out
def window(c,slot,j,st,cfg,tally):
    prediction=cfg|dict(rate=fbits(2.))
    def restore(src,conditions):
        prepare(c,src,conditions)
        check(snapshot(c)==src,'restore changed bytes')
    restore(st,cfg)
    before=snapshot(c)
    gold=series(c,slot,cfg,5)
    def digest(vs):
        return hashlib.sha256(b''.join(k for k,s in vs)).digest()
    def negative(old,src,field,expected):
        # Simulate one omission by retaining a contiguous range from this CPU's forecast only.
        idx,pos,count=field
        base=src[idx];missing=base[:pos]+old[idx][pos:pos+count]+base[pos+count:]
        check(missing!=base,'ineffective omission')
        q=list(src);q[idx]=missing
        restore(tuple(q),cfg);obs=tick_frame(c,slot,cfg,0)
        check(obs!=expected,'missing restore not observed')
        return obs
    evidence=digest(gold)
    for cut in [0,1]:
        begin=before if not cut else gold[0][1]
        restore(begin,prediction)
        wrong=series(c,slot,prediction,3);end=wrong[-1][1]
        check(wrong[0]!=gold[cut],'no input divergence')
        evidence+=digest(wrong)
        evidence+=negative(end,begin,(0,P+0x30,20),gold[cut][0]);tally['omitted_clock']+=1
        if slot in (1,8):
            evidence+=negative(end,begin,(2,4,4),gold[cut][0]);tally['omitted_rng4']+=1
        elif not cut:
            evidence+=negative(end,begin,(3,20,4),gold[cut][0]);tally['omitted_pending']+=1
            evidence+=negative(end,begin,(3,0,20),gold[cut][0]);tally['omitted_cache']+=1
        restore(begin,cfg)
        corrected=series(c,slot,cfg,5-cut)
        check(corrected==gold[cut:],'timeline not reproduced')
        evidence+=digest(corrected);tally['midpoint'if cut else'restored']+=1
    return hashlib.sha256(evidence).digest()
def history(seed,n):
    plan,cpus=start();verified_pairs(cpus['R'].img)
    totals=Counter();hs={m:hashlib.sha256()for m in cpus}
    for c in cpus.values():setup(c)
    for slot in range(10):
        for j in range(n):
            state,cfg=initial(seed,slot,j)
            totals['slot_'+str(slot)]+=1
            for m,c in cpus.items():
                try:d=window(c,slot,j,state,cfg,totals)
                except Exception as e:raise ValueError((slot,j,m,str(e),c.bad[:2],c.logs[:2]))from e
                if m=='R':ref=d
                check(ref==d,'different trace history')
                hs[m].update(d)
            totals['with_submission']+=int(bool(PAIRS[slot][1]))
    out={m:v.hexdigest()for m,v in hs.items()}
    check(totals['restored']==totals['midpoint']==30*n and totals['omitted_clock']==60*n,'incomplete restore')
    check(totals['omitted_rng4']==12*n and totals['omitted_pending']==totals['omitted_cache']==24*n,'incomplete negative controls')
    return dict(summary=dict(roots=12,cases=n*10,windows=n*10,invocations=sum(c.calls for c in cpus.values()),failures=0,additional_credit=0),
                hashes=out,expected=out['R'],differences={},history=totals,
                domain='Ten original update/optional submission pairs, each five numeric steps. Model device, projection and native synchronization endpoints. Begin after registration. No task creation, deletion, phasing or complete fight.')
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
