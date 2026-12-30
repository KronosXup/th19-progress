"""Check two 4E79E0 update windows and the full 4E78E0 point-contact caller.
Only the measured methods are rebound to the respective build. The slot 9 predicates
and Suika's empty slot 4 execute with the pinned reference implementation."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_charge_fields_probe import *
from charge_probe import point_test,box_contact
CONTROL=LOCAL+0x440
UPDATE=0x4e79e0
STARTS={ORIN:UPDATE+0xd05,SUIKA:UPDATE+0x6f2}
STOP_AFTER=UPDATE+0xd10
QUERY=0x4e78e0
UNUSED=0x409900
PREDICATE={ORIN:0x41cba0,SUIKA:0x401f20}
def configure(c,plan,ref):
    setup(c,plan);v=c.v
    check(QUERY not in c.addr,'already bound')
    c.addr[QUERY]=QUERY
    if c.mode!='R':
        for page in {p&~4095 for p in [UPDATE,STOP_AFTER,QUERY,UNUSED,*PREDICATE.values()]}:
            v.mem_map(page,4096,UC_PROT_READ|UC_PROT_EXEC)
            v.mem_write(page,ref.read(page,4096))
        for page in {t&~4095 for t,_,_ in TABLES.values()}:
            v.mem_map(page,4096,UC_PROT_READ);v.mem_write(page,ref.read(page,4096))
    for a,(table,index,contact)in TABLES.items():
        slots={index:a,7:contact,9:PREDICATE[a]}
        if a==SUIKA:slots[4]=UNUSED
        for key,h in slots.items():
            p=table+key*4
            check(ref.ptr(p)==h and p in ref.reloc,'actual method table')
            dest=c.addr[h]if key in (index,7)else h
            if c.mode!='R' and dest!=h:v.mem_write(p,word(dest))
            check(get(c.read(p,4))==dest,'mapped dispatch')
    for addr,span in ((QUERY,79),(UPDATE,3363),(UNUSED,3),(PREDICATE[ORIN],11),(PREDICATE[SUIKA],3)):
        check(c.read(addr,span)==ref.read(addr,span),'caller bytes changed')
    def stop(v,p,n,arg):v.emu_stop()
    v.hook_add(UC_HOOK_CODE,stop,None,begin=STOP_AFTER,end=STOP_AFTER)
    def monitor(vm,p,n,slot):
        sp=vm.reg_read(SP)
        check(vm.reg_read(CX)==SELF,'wrong role receiver')
        resume={3:UPDATE+0x6fd,4:STOP_AFTER,7:QUERY+0x48,9:QUERY+0x26}[slot]
        check(get(c.read(sp,4))==resume,'resume')
        if slot==7:
            check(get(c.read(sp+4,4))==POINT and get(c.read(sp+8,4))==fbits(2.),'contact arguments')
        c.visits.append(slot)
    for a,(table,index,contact)in TABLES.items():
        for dest,key in [(c.addr[a],index),(c.addr[contact],7),(PREDICATE[a],9)]:
            v.hook_add(UC_HOOK_CODE,monitor,key,begin=dest,end=dest)
    v.hook_add(UC_HOOK_CODE,monitor,4,begin=UNUSED,end=UNUSED)
def scenario(seed,j,a):
    src,rate=sample(seed,j,a);b=bytearray(src)
    w(b,CONTROL+0x8c,SELF)
    w(b,CONTROL+0x18,(0,1,-2,7)[j%4]&MASK)
    w(b,SELF+0xa0,1+(j//4)%4)
    for i in range(3):
        w(b,SELF+0xdc+4*i,fbits((40.,20.,1.)[i]))
        w(b,PLAYER+0x68c+4*i,fbits((-35.,-180.,1.)[i]))
    for i in range(2):
        w(b,PLAYER+0x778+0x128*i,128*(40+220*i));w(b,PLAYER+0x77c+0x128*i,128*(20+160*i))
    p=SELF+(0xa4 if a==ORIN else 0x6c)
    for off,val in ((0,fbits(3.)),(4,fbits(30.)),(16,fbits(3.)),(20,-1),(24,0),(28,0),(32,0),(36,1),(40,12),(44,4)):
        w(b,p+off,val)
    for i,num in enumerate(((40.,20.),(-64.,-96.),(260.,180.),(-35.,-180.),(825.,-800.))[(j//2)%5]):
        w(b,POINT+4*i,fbits(num))
    return bytes(b),fbits(1.)
def prediction(s,a):
    b=s[0];x,y=struct.unpack('<ff',vec(b,POINT)[:8])
    active=signed(u(b,CONTROL+0x18))>0
    life=signed(u(b,SELF+0xa0))
    visits=[4]if a==ORIN else[3,4]
    if not active:
        visits.append(9)
        if a!=ORIN or life<=0:return 0,visits
    visits.append(7)
    def position(k):return struct.unpack('<ff',vec(b,SELF+k)[:8])
    radius=single(u(b,SELF+0x9c))
    if a==ORIN:
        if life and point_test(x,y,*position(0xdc),single(u(b,SELF+0xd8)),2.):return -2,visits
        return int(box_contact(*position(0x18),f(radius*2.),radius,0.,x,y,2.)),visits
    return int(any(point_test(x,y,*position(k),radius,2.)for k in (0x18,0xac,0xb8))),visits
def frame(c,state,j,a,stats):
    data,rate=state;v=c.v
    c.write(LOCAL,data);v.mem_write(c.addr[SPEED],word(rate))
    c.logs.clear();c.stores.clear();c.visits=[]
    sp=STACK-256-4*(j%27);v.mem_write(sp-512,bytes([0x59])*512+word(STOP))
    for idx,reg in enumerate(SAVED):v.reg_write(reg,0xabcc0440+idx)
    for reg,val in ((AX,0x1444),(CX,0x37),(DX,0x633),(SP,sp),(x.UC_X86_REG_EBX,CONTROL),
                    (x.UC_X86_REG_EFLAGS,2),(x.UC_X86_REG_MXCSR,0x1f80),(x.UC_X86_REG_FPCW,0x37f),
                    (x.UC_X86_REG_FPSW,0),(x.UC_X86_REG_FPTAG,0xffff)):v.reg_write(reg,val)
    saved=[v.reg_read(z)for z in SAVED]
    v.emu_start(STARTS[a],STOP,count=120000)
    check(v.reg_read(IP)==STOP_AFTER and v.reg_read(SP)==sp and get(c.read(sp,4))==STOP and
          saved==[v.reg_read(z)for z in SAVED]and v.reg_read(AX)==0,'return from update')
    want=expected(state,a,Counter())
    output=(c.read(LOCAL,TOTAL),get(c.read(c.addr[SPEED],4)))
    check(output==want[0]and tuple(c.logs)==want[1],'update at real dispatch')
    code,visits=prediction(output,a);writes=tuple(c.stores)
    x1=c.call(QUERY,ecx=CONTROL,fp=(0,0,fbits(2.)),args=(POINT,),clobber=j,limit=120000)
    check(signed(x1)==code and c.visits==visits,'point dispatch '+str((signed(x1),code,c.visits,visits)))
    check(writes==tuple(c.stores)and output[0]==c.read(LOCAL,TOTAL),'query changed owner')
    stats['answer_'+str(code)]+=1
    for n in visits:stats['slot_'+str(n)]+=1
    result=signature(want)+hashlib.sha256(repr((writes,code,visits)).encode()).digest()
    return output,result
def window(c,src,j,a,visits):
    first,r0=frame(c,src,j,a,visits)
    second,r1=frame(c,first,j+1,a,visits)
    third,r2=frame(c,second,j+2,a,visits)
    check(frame(c,first,j+1,a,visits)==(second,r1),'middle restore')
    forecast,w=frame(c,(src[0],fbits(.5)),j,a,visits)
    check(w!=r0 and forecast[0]!=first[0],'incorrect prediction indistinct')
    stale=bytearray(src[0]);ptr=OFF+(0xa4 if a==ORIN else 0x6c)+20
    stale[ptr:ptr+20]=forecast[0][ptr:ptr+20]
    after,wrong=frame(c,(bytes(stale),src[1]),j,a,visits)
    area=SELF+(0xd8 if a==ORIN else 0x9c)
    check(wrong!=r0 and u(after[0],area)!=u(first[0],area),'stale interpolation did not reach the radius')
    check(frame(c,src,j,a,visits)==(first,r0)and frame(c,first,j+1,a,visits)==(second,r1)
          and frame(c,second,j+2,a,visits)==(third,r2),'frame restoration')
    return r0+r1+r2+w+wrong
def history(seed,n):
    plan,cs=start()
    for c in cs.values():configure(c,plan,cs['R'].img)
    hashes={m:hashlib.sha256()for m in cs};counts={m:Counter()for m in cs}
    for a in TABLES:
        for j in range(n):
            inputs=scenario(seed,j,a)
            for m,c in cs.items():
                try:rec=window(c,inputs,j,a,counts[m])
                except Exception as e:raise ValueError(f'{hex(a)}/{m}/{j} {e}')from e
                if m=='R':truth=rec
                check(rec==truth,'execution trace diverged')
                hashes[m].update(rec)
    check(counts['R']==counts['A']==counts['B'],'live visits')
    stats=counts['R']
    if n>=20:check(all(stats[k]for k in ('slot_3','slot_4','slot_7','slot_9','answer_-2','answer_0','answer_1')),'missing branch')
    check(len({v.hexdigest()for v in hashes.values()})==1,'predictor hash changed')
    return dict(expected=hashes['R'].hexdigest(),additional_credit=0,history=dict(stale_interpolator=2*n,wrong_rate=2*n),
        summary=dict(roots=2,cases=n*2,windows=n*2,updates=18*n,invocations=108*n,failures=0),
        visits=counts,hashes={m:v.hexdigest()for m,v in hashes.items()},controls=dict(stale_interpolator=2*n,wrong_rate=2*n),
        references=['4E79E0 update windows','4E78E0 query','41CBA0 and 401F20 predicates','409900 slot 4'],differences={})
if __name__=='__main__':print(json.dumps(history(sys.argv[1],int(sys.argv[2]))))
