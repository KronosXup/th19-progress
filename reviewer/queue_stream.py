"""Feed only two confirmed key masks per tick through the two compiled queues and input history.
This is a local input test. Record flags are synthetic, delay is zero and countdown has ended.
Each CPU owns all persistent state. No retail state or previous execution trace is read by a CPU."""
import sys
sys.path[:0]=['/judge','/libpy']
from input_probe import *
import hashlib,struct
def submit(buf,buttons):
    frame=get(buf,PAIR+0x40)
    for side,keys in enumerate(buttons):
        at=PAIR+0x98+704*side;prior=get(buf,at)
        put(buf,at+4,prior);put(buf,at,keys)
        put(buf,at+16,keys&~prior);put(buf,at+20,prior&~keys)
        masks=[0,0,0]
        for i in range(32):
            bit=1<<i
            for index,shift in enumerate((24,152,408)):
                pos=at+shift+4*i
                n=((get(buf,pos)+1)&MASK)if keys&bit else 0
                if not index and n>=8:masks[2]|=bit
                if index<2 and n>=26:
                    masks[index]|=bit;n-=(8,12)[index]
                put(buf,pos,n)
        for offset,value in zip((8,12,688),masks):put(buf,at+offset,value)
    put(buf,PAIR+0x44,frame);put(buf,PAIR+0x40,frame+1)
def packet(idx,keys):return word(0)+word(idx)+word(keys)
def control(buf,number,buttons):
    for side in (1,0):
        raw=packet(number,buttons[side])
        buf[INPUT+12*side:INPUT+12*side+12]=raw
        push(buf,side,raw)
    for side in (0,1):
        out=OUTPUT+12*side
        check(pop(buf,side,out),'empty model queue')
        check(get(buf,out+4)==number and get(buf,out+8)==buttons[side],'model changed sample')
    submit(buf,buttons)
def step(cpu,number,buttons):
    for side in (1,0):
        raw=ORIGIN+INPUT+12*side
        cpu.write(raw,packet(number,buttons[side]))
        cpu.call(PUSH,ecx=ORIGIN+QUEUE,args=(side,raw),clobber=number)
    pair=[]
    for side in (0,1):
        out=ORIGIN+OUTPUT+12*side
        addr=cpu.call(POP,ecx=ORIGIN+QUEUE,args=(side,out),clobber=number)
        check(addr==ORIGIN+QUEUE+0xf0+12*side,'invalid pointer to saved input')
        pair.append(get(cpu.read(out+8,4)))
    cpu.call(SUBMIT,ecx=ORIGIN+PAIR,args=tuple(pair),clobber=number)
    return cpu.read(ORIGIN,SIZE)
def protect(c):
    def escape(v,k,p,n,val,t):raise ValueError('nonlocal write '+hex(p))
    for left,right in ((DATA,ORIGIN-1),(ORIGIN+SIZE,DATA+LIMIT-1)):
        c.v.hook_add(UC_HOOK_MEM_WRITE,escape,begin=left,end=right)
def path_check(c,plan):
    wanted=[PRIME,POP,PUSH,UPDATE,SUBMIT];areas=[]
    for a in wanted:
        if c.mode=='R':n=plan['procedures'][hex(a)]['length']if a in IDS else plan['anchors'][hex(a)]['body']
        else:n=c.img.procs[c.addr[a]][0][1]
        areas.append((a,c.addr[a],n))
    paths={hex(a):[]for a in wanted}
    for p,n in sorted(c.blocks):
        hit=[(a,p-base,n)for a,base,w in areas if base<=p and p+n<=base+w]
        check(len(hit)==1,'unexpected stream block '+hex(p))
        a,off,width=hit[0];paths[hex(a)].append((off,width))
    check(all(paths.values()),'missing stream callee')
    return sha(repr(paths).encode())
def simulate(seed,token,window,limit):
    src=Path('/input/keys.bin').read_bytes();check(len(src)%4==0,'malformed keys')
    inputs=list(struct.iter_unpack('<HH',src))
    if limit:inputs=inputs[:limit]
    plan,cpus=start()
    output={m:hashlib.sha256()for m in cpus};ref=hashlib.sha256()
    r=keyed(seed,token)
    initial=bytearray(r.randbytes(SIZE))
    initial[PAIR:PAIR+0x109c]=bytes(0x109c)
    put(initial,PAIR+0x48,11)
    before=bytes(initial);prime(initial)
    for m,c in cpus.items():
        protect(c);c.write(ORIGIN,before)
        c.call(PRIME,ecx=ORIGIN+QUEUE)
        check(c.read(ORIGIN,SIZE)==initial,'initial state')
    def same(target,actual,m,i,phase):
        if target!=actual:
            p=mismatch(target,actual)
            raise ValueError(repr((m,i+1,phase,p,target[p:p+8].hex(),actual[p:p+8].hex())))
    totals=Counter();totals['samples']=len(inputs)
    rows=[];last=None
    for at in range(0,len(inputs),window):
        end=min(len(inputs),at+window)
        length=min(1+r.randrange(7),end-at)
        begin=at+r.randrange(end-at-length+1)
        seat=(at//window)%2
        saved=[];snapshot={};model=None
        for i in range(at,end):
            if i==begin:
                snapshot={m:c.read(ORIGIN,SIZE)for m,c in cpus.items()};model=bytes(initial)
            control(initial,i+1,inputs[i]);ref.update(initial)
            values={m:step(c,i+1,inputs[i])for m,c in cpus.items()}
            for m,obs in values.items():
                same(initial,obs,m,i,'continuous');output[m].update(obs)
            if begin<=i<begin+length:saved.append(values)
            if i==begin+length-1:
                uninterrupted=values
                guess=inputs[begin-1][seat]if begin else 0
                corrected=0;differences=0
                for m,c in cpus.items():c.write(ORIGIN,snapshot[m])
                hypothetical=bytearray(model)
                for j in range(begin,i+1):
                    v=list(inputs[j]);corrected+=v[seat]!=guess;v[seat]=guess
                    control(hypothetical,j+1,v)
                    for m,c in cpus.items():
                        observed=step(c,j+1,v)
                        same(hypothetical,observed,m,j,'predicted')
                        if m=='R':differences+=observed!=saved[j-begin][m]
                check(bool(corrected)==bool(differences),'undetected changed input')
                totals['restore_windows']+=1;totals['nontrivial_windows']+=int(bool(corrected))
                totals['changed_masks']+=corrected;totals['changed_states']+=differences
                totals['prediction_steps']+=length;totals['replayed_steps']+=length
                totals['seat_'+str(seat+1)]+=1
                # Restore the prior snapshot for each CPU, never copy from a continuous-run endpoint.
                for m,c in cpus.items():c.write(ORIGIN,snapshot[m])
                for j in range(begin,i+1):
                    for m,c in cpus.items():
                        restored=step(c,j+1,inputs[j])
                        same(saved[j-begin][m],restored,m,j,'replayed')
                rows.append([begin+1,length,seat,corrected,differences])
        last=bytes(initial)
    check(last is not None,'empty recording')
    paths={m:path_check(c,plan)for m,c in cpus.items()}
    check(len(set(paths.values()))==1,'different visited blocks')
    signatures={m:q.hexdigest()for m,q in output.items()};check(set(signatures.values())=={ref.hexdigest()},'digest mismatch')
    totals['calls']=sum(c.calls for c in cpus.values())
    check(totals['calls']==3*(1+5*(len(inputs)+2*totals['replayed_steps'])),'missing calls')
    return dict(case=token,seed=seed,input=sha(src),totals=totals,expected=ref.hexdigest(),hashes=signatures,final_state=sha(last),
                path_checks=paths,windows=rows,additional_credit=0,failures=0)
if __name__=='__main__':print(json.dumps(simulate(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))))
