"""Independent real native read-slot behavior, complete actor state, true ECL frame dispatch."""
import sys,json,math,struct
sys.path[:0]=['/judge','/libpy']
import native_identity
import inspect_module,bare
inspect_module.mapped=native_identity.mapped
bare.mapped=native_identity.mapped
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
ROOTS={0x4fd720:(2,2637,0x56b650),0x4fc530:(4,3518,0x56b770)}
VT=0x5a852c
E=DATA+0x10000;ALT=DATA+0x19000;MM=[DATA+0x30000,DATA+0x35000];PLAYER=[DATA+0x40000,DATA+0x43000];METER=[DATA+0x50000,DATA+0x50100];SHOT=[DATA+0x51000,DATA+0x51100];AN=DATA+0x55000;W=DATA+0x58000;ND=DATA+0x510
F=DATA+0x5a000;ARC=DATA+0x5c000;ENT=DATA+0x5e000;SEC=DATA+0x60000
GLOBALS={'script_rng':0x5c6620,'script_rng_lock':0x62aef8,'arrival_sides':0x5d1a60,'script_globals':0x637594,'script_settings':0x5d1a54,'script_special_flag':0x62c45c,'script_bonus_amount':0x62b260,'script_bonus_max':0x62b268,'script_stage_age':0x62baa0,'spawn_rank_limit':0x62ba8c,'spawn_group_number':0x62b250,'script_alternate_score':0x62baa4,'last_arrival':0x5d1a44,'animation':0x5d19bc}
STAGE_NAMES={'script_bonus_amount','script_bonus_max','spawn_group_number','spawn_rank_limit','script_alternate_score','script_stage_age'}
SERV=('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')
def wr(c,a,u):c.v.mem_write(a,word(u))
def rd(c,a):return get(c.read(a,4))
def init(c,root):
    c.vt=VT if c.mode=='R'else c.img.symbols['??_7SpawnContext@@6B@']
    c.S={k:v if c.mode=='R'else(c.img.symbols['_role_stage']+v-0x62b0a0 if k in STAGE_NAMES else c.img.symbols['_'+k])for k,v in GLOBALS.items()}
    c.cover=set();c.events=[];c.entry=[];c.os=Counter();c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);wr(c,0,MASK);wr(c,0x24,41)
    for q in c.S.values():
        a=q&~4095;check(not c.img.code(a)and not c.img.code(a+4095),'actual data only');c.v.mem_protect(a,4096,UC_PROT_READ|UC_PROT_WRITE)
    addr=c.addr[root];slot,n,parent=ROOTS[root];check(c.img.ptr(c.vt+4*slot)==addr,'real bound vtable')
    def seen(v,a,n,_,entry_address=addr):c.cover.update(range(a-entry_address,a-entry_address+n))
    def entry(v,a,k,_):c.entry.append((v.reg_read(CX),signed(rd(c,v.reg_read(SP)+4))))
    c.v.hook_add(UC_HOOK_CODE,seen,begin=addr,end=addr+n-1);c.v.hook_add(UC_HOOK_CODE,entry,begin=addr,end=addr)
    def actual(v,a,n,k):c.events.append(k)
    fields=load('plan')['procedures'][hex(root)]['fields']
    for key in sorted({t for _,k,t in fields if k=='rel32' and not root<=int(t,16)<root+load('plan')['procedures'][hex(root)]['span']}):
        q=c.addr[int(key,16)];check(c.img.code(q),'actual code target');c.v.hook_add(UC_HOOK_CODE,actual,key,begin=q,end=q)
    if c.mode=='R':
        port=0x3500000;c.v.mem_map(port,4096,UC_PROT_READ|UC_PROT_EXEC)
        for k,name in enumerate(SERV):
            addr=next(i for i,x0 in c.img.imports.items()if x0==('kernel32.dll',name));c.v.mem_protect(addr&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);pad=port+16*k;wr(c,addr,pad)
            def boundary(v,pc,n,num):
                c.os[SERV[num]]+=1;sp=v.reg_read(SP);v.reg_write(AX,0 if num else 41);v.reg_write(SP,sp+(8 if num else 4));v.reg_write(IP,rd(c,sp))
            c.v.hook_add(UC_HOOK_CODE,boundary,k,begin=pad,end=pad)
def result(c,root,v):
    if root==0x4fd720:return v
    top=(c.v.reg_read(x.UC_X86_REG_FPSW)>>11)&7
    val,ex=c.v.reg_read(x.UC_X86_REG_FP0+top)
    return (val,ex)
def initialize(c,j,rng):
    t=j%2;has=j//2%2==0;S=c.S;v=c.v
    for p,n in ((E,0x68e4),(ALT,0x68e4),(AN,0x2190),(W,0x180),(ND,32),(F,0x122c),(ARC,0x220),(ENT,16),(SEC,128)):c.write(p,bytes(n))
    wr(c,S['script_settings'],W);wr(c,W+0x160,j%3);wr(c,S['animation'],AN);wr(c,S['last_arrival'],0x80010000+rng.randrange(10000))
    for name,value in [('script_special_flag',j%2),('script_bonus_amount',[-99,20,10000][j%3]),('script_bonus_max',1333),('script_stage_age',[-8,44,10022][j%3]),('spawn_rank_limit',4000-j*200),('spawn_group_number',[-17,0,1,2,3,100001][j%6]),('script_alternate_score',[-11,300,200000][j%3])]:wr(c,S[name],value)
    for i in range(4):wr(c,S['script_globals']+4*i,rng.getrandbits(32))
    v.mem_write(S['script_rng_lock'],word(0x101)+bytes(36)+word(-1)+word(0));v.mem_write(S['script_rng'],word(0)+word(rng.randrange(1,0x7ffffff0))+bytes(8)+word(0x10000)+word(0))
    for n in (0,1):
        mgr=MM[n];ss=S['arrival_sides']+n*60;c.write(mgr,bytes(0x4d00));c.write(PLAYER[n],bytes(0x700));c.write(METER[n],bytes(0x60));c.write(SHOT[n],bytes(0x80));wr(c,ss,SHOT[n]);wr(c,ss+4,PLAYER[n]);wr(c,ss+8,mgr);wr(c,ss+0x2c,METER[n]);wr(c,SHOT[n]+0x44,j-3)
        for k in (0x68c,0x690):wr(c,PLAYER[n]+k,fbits(rng.uniform(-500,600)))
        for k,u in ((12,j*20-5),(24,500-j*7),(64,300),(68,[-4,200,440][j%3])):wr(c,METER[n]+k,u)
        for i in range(4):wr(c,mgr+0x10+4*i,rng.getrandbits(32))
        for i in range(8):wr(c,mgr+0x20+4*i,fbits(rng.uniform(-920,650)))
        for k in (0x40,0x44,0x48,0x4c,0x50,0x4acc,0x4b78):wr(c,mgr+k,k+j)
        wr(c,mgr+0x54,0x555 if (has or t==n) else 0);wr(c,mgr+0x4b50,ND+16*n);wr(c,ND+16*n,ALT if n else E)
    for k,obj in enumerate((E,ALT)):
        wr(c,obj,c.vt);wr(c,obj+0x6858,0x555 if k==1 and has else 0x111+k);wr(c,obj+0x685c,0x8000f001+k+j);wr(c,obj+0x68dc,t);wr(c,obj+0x68e0,S['arrival_sides']+60*t);wr(c,obj+0x63a0,0x10000108 if j%3 else 0);wr(c,obj+0x639c,0x21 if j%2 else 0);wr(c,obj+0x635c,10 if j%3 else 0);wr(c,obj+0x6398,7+j);wr(c,obj+0x6238,155+k)
        for off in [0x1230,0x1234,0x1278,0x127c,0x12c0,0x12c4,0x1308,0x130c,0x12f8,0x12fc,0x1340,0x1344,0x12dc,0x1324,0x12d8,0x1320,0x12e0,0x1328,0x12b0,0x12b4,0x1504]:wr(c,obj+off,fbits(rng.uniform(-400,350)))
        wr(c,obj+0x1500,-33+k+j)
        for i in range(4):wr(c,obj+0x14cc+i*4,rng.getrandbits(32))
        for i in range(8):wr(c,obj+0x14dc+i*4,fbits(rng.uniform(-5,5)))
        wr(c,obj+0x1364,0x40000)
    v.mem_write(AN+0xd98,b'\x01');wr(c,AN+0xc2c,0x40000);c.write(AN+0x754+0x45c,struct.pack('<h',-9+j))
    # Genuine frame call, valid archive entry/section and one ECL operand slot.
    wr(c,F+0x1018,E);wr(c,F+4,0);wr(c,F+8,0);wr(c,F+0x100c,0x500);wr(c,F+0x1010,0x80);wr(c,E+0x1218,ARC);wr(c,ARC+0x20c,ENT);wr(c,ENT+4,SEC)
    return t,has
def snapshot(c):
    S=c.S;parts=[]
    for p in (E,ALT):
        b=bytearray(c.read(p,0x68e4));b[:4]=bytes(4);b[0x68e0:0x68e4]=word((rd(c,p+0x68e0)-S['arrival_sides'])//60);parts.append(bytes(b))
    for p in MM:parts.append(c.read(p,0x4d00))
    for p in METER:parts.append(c.read(p,0x60))
    parts.extend(c.read(S[k],4)for k in sorted(STAGE_NAMES));parts.append(c.read(S['script_rng'],24));parts.append(c.read(S['script_globals'],16))
    return hashlib.sha256(b''.join(parts)).hexdigest()
def run(seed,n,parent=False,control=False):
    reports={};differences={};total=0;calls=0;extra={}
    for root,(slot,length,frame) in ROOTS.items():
        _,cs=start();dig={m:hashlib.sha256()for m in cs};counts={m:Counter()for m in cs};expected={};bad={};num=0
        for c in cs.values():init(c,root)
        for j in range(n):
            for m,c in cs.items():
                side,has=initialize(c,j,keyed(seed,str(root)+'/independent-native/'+str(j)))
                ids=(-10000,-9985,-9944,-9931,-9895,-9882) if parent else list(range(-10001,-9880))+[-2147483648,2147483647]
                for k,id in enumerate(ids):
                    if root==0x4fd720 and not has and id in (-9963,-9962):continue
                    if root==0x4fd720 and id==-9889:
                        mgr=MM[side];level=(j//2)%4;wr(c,mgr+0x4b70,level)
                        for t in range(4):wr(c,mgr+0x4b60+4*t,ND+16*side if t==level and j%3 else 0)
                        wr(c,mgr+0x4b50,0 if j%5==0 else ND+16*side)
                    c.entry.clear();c.events.clear();c.blocks.clear()
                    check(rd(c,rd(c,E)+slot*4)==c.addr[root],'live object virtual pointer')
                    if parent:
                        wr(c,SEC+16+8,1);wr(c,SEC+16+16,id if root==0x4fd720 else fbits(float(id)))
                        rv=c.call(frame,ecx=F,args=(0,),clobber=j,limit=50000)
                    else:rv=c.call(root,ecx=E,args=(id,),clobber=j,limit=50000)
                    check(c.entry==[(E,id)],'genuine virtual slot called '+str((hex(root),m,j,id,c.entry)))
                    obs=(result(c,root,rv),snapshot(c),tuple(c.events));key=(j,id)
                    if m=='R':expected[key]=obs;num+=1
                    elif obs!=expected[key]:
                        z=bad.setdefault(m,dict(n=0,first=[j,id],expected=expected[key],actual=obs));z['n']+=1
                    dig[m].update(repr(obs).encode());counts[m].update(c.events);counts[m]['root']+=1
        outcomes={m:v.hexdigest()for m,v in dig.items()};blocks={m:dict(body=length,covered=len(c.cover),coverage=sorted(c.cover))for m,c in cs.items()}
        if not control:check(not bad and len(set(outcomes.values()))==1 and all(v['root']==num for v in counts.values()),('native read state',hex(root),bad))
        if not parent and not control:check(all(v['covered']==length for v in blocks.values()),('full root execution coverage',hex(root),blocks['R']['covered'],length))
        if bad:differences[hex(root)]=bad
        reports[hex(root)]=dict(cases=num,expected=outcomes['R'],hashes=outcomes,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],actual_events={m:dict(q)for m,q in counts.items()},failures=sum(v['n']for v in bad.values()),models=['Actual derived actor virtual slot and native expression evaluator, real tracked actor and other gameplay helpers; terminal OS lock/thread boundaries only. The two original crashing null-int selectors excluded with absent tracked actor.'])
        extra[hex(root)]=dict(os=dict(cs['R'].os),slot=slot,entry=hex(root),frame=hex(frame));total+=num;calls+=sum(c.calls for c in cs.values())
    return dict(summary=dict(roots=2,cases=total,invocations=calls,failures=sum(v['failures']for v in reports.values())),observations=reports,differences=differences,details=extra)
def direct(seed,n):return run(seed,n)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
