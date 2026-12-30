"""End the trigger with the actual manager, nested effects, interpreter and request queue.
No audio playback. The operating-system guard model is inherited from spawn_check."""
import sys
sys.path[:0]=['/judge','/libpy']
from feedback_probe import *
END=0x4f6730
SCENE_VAR=0x5d1a50
BANK_VAR=0x5d1a3c
DISPOSE,QUEUED,IMMEDIATE,ENQUEUE=0x4cb3d0,0x4cb830,0x4cb7a0,0x4bb8d0
BASE=DATA+0x22000
SCENE=BASE+0x200
BANK=BASE+0x400
OWNER=BASE+0x20
LEN=0x4000
def install(c):
    setup(c)
    for a,n in [(SCENE_VAR,4),(BANK_VAR,4),(NOTIFY,0x22f4)]:protect(c,c.addr[a],n)
    c.regions.extend([(BASE,LEN),(c.addr[SCENE_VAR],4),(c.addr[BANK_VAR],4),(c.addr[NOTIFY],0x22f4)])
    def on_call(v,pc,n,key):
        sp=v.reg_read(SP)
        if key==DISPOSE:c.track.append(('drop',v.reg_read(CX),get(c.read(v.reg_read(CX),4))))
        else:
            args=struct.unpack('<2I',c.read(sp+4,8))
            if key==ENQUEUE:check(v.reg_read(CX)==c.addr[NOTIFY],'queue target changed')
            c.track.append((key,*args))
    for a in (DISPOSE,QUEUED,IMMEDIATE,ENQUEUE):
        p=c.addr[a];c.v.hook_add(UC_HOOK_CODE,on_call,a,begin=p,end=p)
    p=c.addr[END];c.n=load('plan')['procedures'][hex(END)]['length'] if c.mode=='R' else c.img.procs[p][0][1]
    c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+c.n-1)
    check(get(c.read(c.addr[0x5c4e0a]+69*20,4))&65535==5,'notice lifetime drift')
def fixture(seed,j):
    before,gl,kw,ret,info=seed_state(seed,j,CREATE)
    q=list(before);r=keyed(seed,'trigger/'+str(j))
    ob=bytearray(q[0]);table=bytearray(q[1]);bank=bytearray(q[3])
    data=bytearray(r.randbytes(LEN));audio=bytearray(r.randbytes(0x22f4))
    ob[0x714:0x754]=bytes(64);table[:20]=bytes(20)
    index=info['chosen'];file=get(bank);active=j%4!=0;notify=(j//2)%2!=0;side=(j//3)%2
    flags=(r.getrandbits(32)&~0x81)|int(active)|(128 if notify else 0)
    put(data,OWNER-BASE+0x7c,flags);put(data,OWNER-BASE+0xbc,side)
    tape=Script();tape.emit(100,0,1,10000,100+j);tape.emit(2,1)
    val=tape.finish();bank[CODE-ORIGIN:CODE-ORIGIN+len(val)]=val
    for i in range(N):
        off=mark(i);ob[off:off+STEP]=bytes(STEP)
        actual=0x320000+i
        for b,v in ((0x1c,file),(0x20,file),(0x28,index),(0x2c,0 if j%9 else -1),(0x54,fbits(1.)),(0x58,fbits(1.)),(0x4d8,actual),(0x4dc,i),(0x648,i)):
            put(ob,off+b,v)
        ob[off+0x4b4]=1;ob[off+0x644]=1
    tree=j%5!=0
    if tree:
        for parent,k in ((0,2),(1,7),(4,6)):
            put(ob,mark(parent)+0x540,ptr(k)+0x54c)
            struct.pack_into('<4I',ob,mark(k)+0x54c,ptr(k),0,ptr(parent)+0x53c,0)
    def token(i):
        v=(j+2*i)%11
        return (0 if v==0 else 0x420000+i if v==3 else 0x320000+i)
    for i,k in enumerate((0,1,2,3,8)):put(data,OWNER-BASE+16+i*4,token(k))
    row=SCENE-BASE+0x6c*side
    put(data,row+0x54,token(4));put(data,row+0x58,token(5))
    qtype=(j//4)%5
    for i in range(12):
        p=28+i*520;put(audio,p,1+i if i<3 or qtype==4 else -1);put(audio,p+4,0)
    if qtype in (1,2,3):
        put(audio,28+520,69);put(audio,28+520+4,(0,1,59,60)[qtype])
    q[0]=bytes(ob);q[1]=bytes(table);q[3]=bytes(bank)
    q.extend([bytes(data),word(SCENE),word(BANK),bytes(audio)])
    return tuple(q),gl,dict(addr=END,ecx=OWNER,clobber=j,limit=400000)
def expect_case(case):
    before,gl,params=case;data=bytearray(before[9]);audio=bytearray(before[12]);seq=[];stats=Counter()
    p=OWNER-BASE;flags=get(data,p+0x7c);side=get(data,p+0xbc)
    stats['active'if flags&1 else'idle']+=1
    if flags&1:
        stats['side_'+str(side)]+=1
        put(data,BANK-BASE+0x360c,get(data,BANK-BASE+0x360c)|1)
        put(data,p+0x7c,flags&~0x21)
        for i in range(3):seq.append((QUEUED,get(data,p+0x14+4*i),1))
        seq.append(('drop',OWNER+0x10,get(data,p+0x10)));put(data,p+0x10,0)
        for i in range(2):seq.append((IMMEDIATE,get(data,SCENE-BASE+side*0x6c+0x54+4*i),3))
        seq.append(('drop',OWNER+0x20,get(data,p+0x20)));put(data,p+0x20,0)
        if flags&0x80:
            seq.append((ENQUEUE,69,0))
            for i in range(12):
                a=28+520*i;kind=signed(get(audio,a));n=get(audio,a+4)
                if kind<0:
                    put(audio,a,69);put(audio,a+4,1);put(audio,a+8,0)
                    put(audio,0x1a84+69*24+4,5);stats['posted']+=1;break
                if kind==69:
                    if n<=59:
                        put(audio,a+4,n+1);put(audio,a+8+4*n,0);stats['appended']+=1
                    else:stats['saturated']+=1
                    break
            else:stats['full']+=1
        else:stats['silent']+=1
    return bytes(data),bytes(audio),tuple(seq),stats
def run_trigger(c,case):
    before,gl,params=case
    start_frame(c,before,gl);c.track=[]
    v=perform(c,params,None)
    return v,tuple(c.track)
def direct(seed,n):
    plan,cpu=start();h=hex(END)
    for c in cpu.values():install(c)
    hashes={m:hashlib.sha256()for m in cpu};paths=Counter();diffs={};bad=0
    for j in range(n):
        case=fixture(seed,j);data,audio,seq,stats=expect_case(case)
        for m,c in cpu.items():
            try:result,track=run_trigger(c,case)
            except Exception as exc:raise ValueError((j,m,str(exc),c.callsites[-5:],c.track[-3:]))from exc
            if m=='R':
                check(data==result[0][9]and audio==result[0][12] and seq==track,'mismatch '+str((j,mismatch(data,result[0][9]),mismatch(audio,result[0][12]),seq,track)))
                if not seq:check(result[0]==case[0],'inactive mutation')
                paths.update(stats);paths['runs']+=sum(k[0]=='run'for k in result[1])
                ref=result,track
            if (result,track)!=ref:
                bad+=1;entry=diffs.setdefault(h,{}).setdefault(m,dict(n=0,first=reason(ref[0],result),case=j));entry['n']+=1
            hashes[m].update(trace_hash(result)+repr(track).encode())
    checks={m:x.hexdigest()for m,x in hashes.items()};blocks={m:c.seen(END,c.n)for m,c in cpu.items()}
    obs=dict(cases=n,failures=bad,paths=paths,blocks=blocks,expected=checks['R'],hashes=checks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],models=['OS thread and lock'])
    return dict(summary=dict(roots=1,cases=n,invocations=n*3,failures=bad),observations={h:obs},differences=diffs)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
