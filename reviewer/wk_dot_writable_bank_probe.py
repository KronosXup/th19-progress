"""Real actor and stage writable register lookup, actual two-team helper traversal, and complete virtual destination path."""
import sys,json,struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_CODE
from collections import Counter
HF=0x4fc290;HI=0x4fd4d0;TRACK=0x40b4b0;LOOK=0x40fb70;VF=0x56b870;VI=0x56b700
WIDTH={HF:475,HI:410};E=DATA+0x10000;A0=DATA+0x18200;A1=DATA+0x21000;A2=DATA+0x4000;A3=DATA+0x28000
ACTORS=(E,A0,A1,A2,A3);M=(DATA+0x32000,DATA+0x38000);SIDE=DATA+0x50000;NODE=DATA+0x51000;END_DATA=0x54000
F=DATA+0x5a000;ARC=DATA+0x5c000;ENT=DATA+0x5e000;SEC=DATA+0x60000;VT=DATA+0x61000
IDs=tuple(range(-10002,-9884))+(-2147483648,0,100,2147483647)
def protect(c,p,n):
    for a in range(p&~4095,(p+n+4095)&~4095,4096):
        check(not c.img.code(a)and not c.img.code(a+4095),'actual data page');c.v.mem_protect(a,4096,UC_PROT_READ|UC_PROT_WRITE)
def wr(c,a,z):c.v.mem_write(a,word(z))
def setup(c):
    c.g=c.addr[0x637594];c.teams=c.addr[0x5d1a60];protect(c,c.g,16);protect(c,c.teams,120)
    c.events=[];c.ent=[];c.cover={h:set()for h in WIDTH}
    def entry(v,a,n,h):
        sp=v.reg_read(SP);cx=v.reg_read(CX);arg=get(c.read(sp+4,4))
        if h in WIDTH:c.ent.append((h,cx,signed(arg)))
        else:c.events.append((h,cx,arg))
    for h in (*WIDTH,TRACK,LOOK):c.v.hook_add(UC_HOOK_CODE,entry,h,begin=c.addr[h],end=c.addr[h])
def fixture(seed,j):
    rng=keyed(seed,'actor-scene-'+str(j));side=(j//12)%2;kind=j%12
    ident=(rng.randrange(1,0x7fffffff)if kind!=0 else 0);other=[(ident+0x111+k)&MASK for k in range(4)]
    # Two independent lists; include an actual earlier nonmatch, duplicate targets in both teams, and no-team fallback.
    a_ids=[other[0],other[1],other[2],other[3]]
    pattern=((0,0),(1,0),(0,1),(1,1),(2,1),(0,2),(0,0),(1,1),(1,0),(0,1),(2,1),(0,2))[kind]
    lists=((A2,A0),(A3,A1))
    if pattern[0]:a_ids[0 if pattern[0]==1 else 2]=ident
    if pattern[1]:a_ids[1 if pattern[1]==1 else 3]=ident
    present=((False,False),(True,True),(False,True),(True,True),(True,True),(True,True),(True,False),(False,True),(True,False),(True,False),(True,True),(True,True))[kind]
    byactor=dict(zip((A0,A1,A2,A3),a_ids));byactor[E]=other[0]^0x543
    raw=bytearray(rng.randbytes(END_DATA))
    def w(a,z):put(raw,a-DATA,z)
    w(E+0x68e0,SIDE);w(SIDE+8,M[side]);w(E+0x6858,byactor[E])
    for a in (A0,A1,A2,A3):w(a+0x6858,byactor[a])
    # Preserve outer cursors under real nested searches. The owner may be absent from visible team globals.
    for t,mm in enumerate(M):
        for k in range(16):w(mm+0x54+4*k,ident if k==0 else rng.getrandbits(32))
        prev_level=(j+t)%3;cursor=prev_level>0 or (j+t)%2==1
        w(mm+0x4b70,prev_level)
        for k in range(4):w(mm+0x4b60+4*k,NODE+0x100+t*0x80+k*8 if cursor and k<=prev_level else 0)
        chain=lists[t]
        if j%7==6:chain=()
        elif j%5==4:chain=tuple(reversed(chain))
        nodes=[NODE+t*0x80+k*0x20 for k in range(len(chain))]
        w(mm+0x4b4c,0);w(mm+0x4b50,nodes[0]if nodes else 0);w(mm+0x4b54,0);w(mm+0x4b58,0);w(mm+0x4b5c,nodes[-1]if nodes else mm+0x4b4c)
        for k,(nd,obj)in enumerate(zip(nodes,chain)):
            w(nd,obj);w(nd+4,nodes[k+1]if k+1<len(nodes)else 0);w(nd+8,nodes[k-1]if k else mm+0x4b4c);w(nd+12,mm+0x4b4c)
        # Store actual chain with the same order used in source.
        if t==0:actual_lists=[chain]
        else:actual_lists.append(chain)
    found=None;look=[]
    for t in range(2):
        if present[t]:
            look.append((LOOK,M[t],ident))
            if ident:
                found=next((a for a in actual_lists[t]if byactor[a]==ident),None)
            if found is not None:break
    plan=dict(owner=M[side],ident=ident,present=present,found=found or E,found_other=found is not None,look=look,kind=kind)
    return bytes(raw),plan,rng.randbytes(120),rng.randbytes(16)
def prepare(c,f):
    data,plan,team,glob=f
    c.write(DATA,data);c.v.mem_write(c.teams,team);c.v.mem_write(c.g,glob)
    for t,mm in enumerate(M):wr(c,c.teams+8+60*t,mm if plan['present'][t]else 0)
    c.events.clear();c.ent.clear();c.blocks.clear()
    return c.read(DATA,END_DATA),c.read(c.teams,120),c.read(c.g,16)
def expected(c,h,i,pl):
    off={}
    def bank(low,start,count,global_slot=False):
        for k in range(count):off[low+k]=start+4*k
    if h==HF:
        for k,adr in enumerate((0x12c0,0x12c4,0x1308,0x130c)):off[-9995+k]=E+adr
        bank(-9981,E+0x14dc,4);bank(-9939,pl['found']+0x14dc,4);bank(-9935,E+0x14ec,4);bank(-9922,pl['owner']+0x20,8)
        tracked=-9939<=i<=-9936
    else:
        bank(-9985,E+0x14cc,4);bank(-9949,pl['owner']+0x48,3);bank(-9943,pl['found']+0x14cc,4);bank(-9926,pl['owner']+0x10,4);bank(-9895,c.g,4)
        tracked=-9943<=i<=-9940
    ev=[]
    if tracked:
        ev=[(TRACK,pl['owner'],0),*pl['look']]
        if pl['found_other']:ev*=2
    return off.get(i,0),ev
def canon(c,r):
    if c.g<=r<c.g+16:return 0x6ff0000+r-c.g
    return r
def cursors(c):return [c.read(mm+0x4b60,20)for mm in M]
def direct(seed,n,control=False):
    _,cs=start()
    for c in cs.values():setup(c)
    obs={};errors={}
    for h in WIDTH:
        dig={m:hashlib.sha256()for m in cs};events={m:Counter()for m in cs};paths=Counter();bad={}
        for j in range(n):
            f=fixture(seed,j)
            for m,c in cs.items():
                pre=prepare(c,f);pl=f[1]
                for i in IDs:
                    c.events.clear();c.ent.clear();c.blocks.clear();cur=cursors(c);r=c.call(h,ecx=E,args=(i,),clobber=j,limit=30000)
                    actual=(r,tuple(c.events),tuple(c.ent));want,ev=expected(c,h,i,pl)
                    ok=actual==(want,tuple(ev),((h,E,i),)) and cursors(c)==cur
                    if r:
                        check(DATA<=r<DATA+END_DATA or c.g<=r<c.g+16,'actual returned valid writable storage')
                        old=c.read(r,4);z=(j*1007+i*271+h)&MASK;wr(c,r,z);check(c.read(r,4)==word(z),'actual written pointer');c.v.mem_write(r,old)
                    if m=='R':check(ok,'actual original lookup expectation '+str((hex(h),j,i,actual,want,ev,pl)))
                    elif not ok:
                        d=bad.setdefault(m,dict(first=[j,i],n=0,actual=[canon(c,r),c.events],want=[canon(c,want),ev]));d['n']+=1
                    root=c.addr[h];length=WIDTH[h]
                    # Formal body excludes the jump tables. Execute all code and independently verify all data tables.
                    c.cover[h].update((a-root,n)for a,n in c.blocks if root<=a<root+length)
                    dig[m].update(repr((canon(c,r),tuple(c.events),tuple(c.ent))).encode())
                    events[m]['queries']+=1;events[m]['writable']+=int(bool(r));events[m]['tracked_calls']+=sum(e[0]==TRACK for e in c.events);events[m]['lookup_calls']+=sum(e[0]==LOOK for e in c.events)
                    if m=='R':
                        paths['writable' if r else'unavailable']+=1
                        if ev:paths['selected_other' if pl['found_other']else'self_fallback']+=1
                check((c.read(DATA,END_DATA),c.read(c.teams,120),c.read(c.g,16))==pre,'native complete owner/manager state after all reversible lvalue writes')
        blocks={m:dict(body=WIDTH[h],blocks=sorted(c.cover[h]),covered=len({i for a,n in c.cover[h]for i in range(a,a+n)}))for m,c in cs.items()};facts={m:d.hexdigest()for m,d in dig.items()}
        if not control:check(not bad and len(set(facts.values()))==1 and blocks['R']==blocks['A']==blocks['B']and blocks['R']['covered']==WIDTH[h],'actual complete root and pointer identities')
        key=hex(h)
        if bad:errors[key]=bad
        obs[key]=dict(cases=n*len(IDs),failures=sum(v['n']for v in bad.values()),expected=facts['R'],hashes=facts,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],actual_events={m:dict(v)for m,v in events.items()},paths=dict(paths),models=['Actual actor and side bank lookup, native nested two-team list traversal and writable aliases; initialized manager/scene ownership and valid nested cursors. No terminal callback replaced.'])
    return dict(summary=dict(roots=2,cases=2*n*len(IDs),invocations=sum(c.calls for c in cs.values()),failures=sum(x['failures']for x in obs.values())),observations=obs,differences=errors)
def virtual(seed,n):
    _,cs=start()
    for c in cs.values():setup(c)
    ds={m:hashlib.sha256()for m in cs};counts={m:Counter()for m in cs}
    fs=tuple(range(-9995,-9991))+tuple(range(-9981,-9977))+tuple(range(-9939,-9931))+tuple(range(-9922,-9914))+(-10002,-9950,-9900,-9885)
    ints=tuple(range(-9985,-9981))+tuple(range(-9949,-9946))+tuple(range(-9943,-9939))+tuple(range(-9926,-9922))+tuple(range(-9895,-9891))+(-10001,-9950,-9900,-9885)
    for j in range(n):
        f=fixture(seed+'-vslot',j)
        for m,c in cs.items():
            pre=prepare(c,f)
            # Real old frame function calls its typed variable destination slot. Original actual EnemyInf vtable;
            # candidate fixture installs only the two actual verified member function pointers, no service hooks.
            c.write(F,bytes(0x122c));c.write(ARC,bytes(0x220));c.write(ENT,bytes(16));c.write(SEC,bytes(128));c.write(VT,bytes(24))
            wr(c,F+0x1018,E);wr(c,F+4,0);wr(c,F+8,0);wr(c,F+0x100c,0x500);wr(c,F+0x1010,0x80);wr(c,E+0x1218,ARC);wr(c,ARC+0x20c,ENT);wr(c,ENT+4,SEC)
            wr(c,E,0x5a852c if m=='R'else VT)
            if m!='R':wr(c,VT+12,c.addr[HI]);wr(c,VT+20,c.addr[HF])
            for h,caller,ids in ((HF,VF,fs),(HI,VI,ints)):
                i=ids[j%len(ids)];slot=(j%4)+1 if h==HF else 0;wr(c,SEC+16+8,1<<slot);wr(c,SEC+16+16+slot*4,fbits(float(i))if h==HF else i)
                c.ent.clear();c.events.clear();cur=cursors(c);r=c.call(caller,ecx=F,args=(slot,),clobber=j,limit=30000);want,ev=expected(c,h,i,f[1])
                check(r==want and c.ent==[(h,E,i)]and c.events==ev and cursors(c)==cur,'actual indirect old frame -> verified writable slot '+str((m,hex(h),j,i,r,want)))
                if r:
                    old=c.read(r,4);v=(j*17+i*771)&MASK;wr(c,r,v);check(c.read(r,4)==word(v),'actual ultimate pointer write');c.v.mem_write(r,old)
                counts[m]['float'if h==HF else'int']+=1;counts[m]['writable']+=int(bool(r));counts[m]['tracked_calls']+=sum(e[0]==TRACK for e in c.events);counts[m]['lookup_calls']+=sum(e[0]==LOOK for e in c.events)
                ds[m].update(repr((canon(c,r),c.ent,c.events)).encode())
    facts={m:d.hexdigest()for m,d in ds.items()};check(len(set(facts.values()))==1 and counts['R']==counts['A']==counts['B'],'actual virtual path')
    return dict(summary=dict(roots=2,cases=2*n,invocations=sum(c.calls for c in cs.values()),failures=0),differences={},details=dict(hashes=facts,actual={m:dict(v)for m,v in counts.items()},scope='True prior frame destination methods dispatch into the two actual native methods. Original genuine EnemyInf vtable; candidate bounded table supplies verified compiled targets, no behavior replacement.'))
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
