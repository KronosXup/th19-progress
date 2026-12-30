"""Use wk_attack's original input generator and independent queue oracle with
the existing EX module's allocated/live/released actor ticket. Keep both the
instruction range and the PDB extent. No writes from one CPU feed another."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_attack_probe import *
def open_lifecycle(c):
    setup(c,False)
    v=c.v
    def writable(addr,width):
        p=addr&~4095
        v.mem_protect(p,((addr+width+4095)&~4095)-p,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
    v.mem_write(0,word(MASK));v.mem_write(0x24,word(41))
    writable(c.addr[LOCK],48);writable(c.addr[ANIM],4)
    if c.mode!='R':
        c.ticket=c.img.symbols['_actor_heap'];writable(c.ticket,12)
    else:
        v.mem_map(PORT,4096,UC_PROT_READ|UC_PROT_EXEC)
        def os_boundary(vm,addr,n,tag):
            check(addr in (PORT,PORT+16,PORT+32),'unexpected external entry')
        v.hook_add(UC_HOOK_CODE,os_boundary,begin=PORT,end=PORT+4095)
        def system(vm,addr,n,index):
            sp=vm.reg_read(SP)
            if index:
                check(get(c.read(sp+4,4))==c.addr[LOCK]+8 and c.held==(index==2),'mutex owner')
                c.held=index==1
            vm.reg_write(AX,0 if index else 41);vm.reg_write(SP,sp+(8 if index else 4));vm.reg_write(IP,get(c.read(sp,4)))
        for i,api in enumerate(('GetCurrentThreadId','AcquireSRWLockExclusive','ReleaseSRWLockExclusive')):
            ptr,=[a for a,x0 in c.img.imports.items()if x0==('kernel32.dll',api)]
            endpoint=PORT+i*16;v.mem_write(ptr,word(endpoint));v.hook_add(UC_HOOK_CODE,system,i,begin=endpoint,end=endpoint)
    def visit(vm,addr,n,fn):
        sp=vm.reg_read(SP);obj=vm.reg_read(CX)
        def arg(i):return get(c.read(sp+4+4*i,4))
        if fn==RELEASE:record=(fn,obj)
        elif fn==FIND:record=(fn,obj,arg(0))
        elif fn==FILL:record=(fn,arg(0),arg(1),arg(2))
        elif fn in (DISPOSE,RETIRE):record=(fn,obj,get(c.read(obj+(0x90 if fn==RETIRE else 0),4)))
        elif fn in (ENTER,UNLOCK):
            check(arg(0)==c.addr[LOCK],'unexpected mutex')
            record=(fn,LOCK)
        else:
            check(fn==DELETE and arg(0)==c.owned and c.owned and c.read(c.addr[LOCK]+40,8)==word(41)+word(1),'wrong release request')
            record=(fn,arg(0))
            if c.mode=='R':
                vm.reg_write(AX,0);vm.reg_write(IP,get(c.read(sp,4)));vm.reg_write(SP,sp+4)
        c.events.append(record)
    for fn in (RELEASE,DISPOSE,RETIRE,FIND,FILL,DELETE,ENTER,UNLOCK):
        pc=c.addr[fn];v.hook_add(UC_HOOK_CODE,visit,fn,begin=pc,end=pc)
def act(c,a,start,owned,j):
    b,sides,base,entries,pointers=start
    c.events.clear();c.bad.clear();c.active=a;c.pool=base;c.owned=owned
    v=c.v
    v.mem_write(c.addr[S],sides);v.mem_write(c.addr[LOCK],IDLE)
    v.mem_write(c.addr[ANIM],word(SCENE))
    if c.mode!='R':v.mem_write(c.ticket,word(owned)+word(int(bool(owned)))+word(0))
    data=b.copy()
    for p in pointers:
        value=at(data,p);check(value in (S,S+60),'unexpected fixture context')
        set32(data,p,c.addr[S]+value-S)
    c.write(DATA,data)
    c.call(a,ecx=base,limit=400000,clobber=j)
    out=bytearray(c.read(DATA,SIZE))
    for pos in pointers:set32(out,pos,at(out,pos)-c.addr[S]+S)
    intact=not c.bad and not c.held and c.read(c.addr[S],120)==sides and c.read(0,4)==word(MASK) and c.read(c.addr[LOCK],48)==IDLE and c.read(c.addr[ANIM],4)==word(SCENE)
    if c.mode!='R':intact=intact and c.read(c.ticket,12)==word(owned)+word(0)+word(int(bool(owned)))
    return bytes(out),c.events[:],intact
def extent(c,a,row,report):
    p=c.addr[a];n=row['length'];size=report['body']
    # The old cover() reads the independent disassembler's length. Compare the
    # PDB and raw successor in addition, never in place of that length.
    check(size==n,'instruction extent changed: '+str((hex(a),c.mode,size,n)))
    if c.mode!='R':
        check([k[1] for k in c.img.procs[p]]==[row['pdb']],'debug length changed')
        check(min(x-p for x in c.img.starts if x>p)==row['span'],'changed successor')
    code=list(dis.disasm(c.read(p,n),p))
    check(sum(i.size for i in code)==n and c.read(p+n,row['span']-n)==bytes([204])*(row['span']-n),'changed tail')
    start={x.address-p for x in code};end={x.address+x.size-p for x in code}
    check(all(u in start and u+k in end and u+k<=n for u,k in report['blocks']),'executed outside instructions')
    reached={j for off,width in report['blocks']for j in range(off,off+width)}
    stop=n
    if a==RELEASE:
        q=code[-5:];stop=q[0].address-p
        check([i.mnemonic for i in q]==['push','call','push','mov','call']and code[-6].mnemonic=='ret','different terminal path')
        check(n-stop==24 and q[0].operands[0].imm==5 and q[2].operands[0].imm==6,'unknown status code')
        check(q[1].operands[0].imm==q[4].operands[0].imm==c.addr[0x4627e2],'wrong throw')
        check(q[3].operands[0].mem.disp==c.addr[LOCK]+44 and q[3].operands[1].imm==0x7ffffffe,'wrong depth')
        check(not reached&set(range(stop,n)),'exception executed')
    return dict(exercised=len(reached),unused_normal=sorted(set(range(stop))-reached),unexecuted_throw=[stop,n]if stop<n else [],
        body=n,pdb=row['pdb'],span=row['span'],tail_fill=row['span']-n)
def direct_owner(seed,n):
    plan,cpu=start();reports={};errors={}
    for c in cpu.values():open_lifecycle(c)
    for a in (RELEASE,RESET):
        h=hex(a);r=keyed(seed,'wk_attack/'+h)
        paths=Counter();truth=hashlib.sha256();hashes={m:hashlib.sha256()for m in cpu};bad=0
        for j in range(n):
            state=fixture(r,a,j);want,events=predict(*state[:4],a,paths)
            tickets=[x[1]for x in events if x[0]==DELETE];check(len(tickets)<=1,'multiple releases')
            expected=want,events,True;truth.update(packed(expected))
            for m,c in cpu.items():
                got=act(c,a,state,tickets[0]if tickets else 0,j)
                hashes[m].update(packed(got))
                if got!=expected:
                    row=errors.setdefault(h,{}).setdefault(m,dict(first=j,n=0,difference=mismatch(got[0],want),events=got[1][:10],expected=events[:10],guard=got[2],outside=c.bad[:4]))
                    row['n']+=1;bad+=1
        seen={m:cover(c,a,plan)for m,c in cpu.items()}
        ranges={m:extent(c,a,plan['procedures'][h],seen[m])for m,c in cpu.items()}
        reports[h]=dict(cases=n,failures=bad,expected=truth.hexdigest(),hashes={m:x.hexdigest()for m,x in hashes.items()},paths=paths,blocks=seen,ranges=ranges,
            same_observed_blocks=seen['R']['blocks']==seen['A']['blocks']==seen['B']['blocks'],
            same_instruction_report=seen['R']==seen['A']==seen['B'],models=plan['procedures'][h]['details']['models'])
    return dict(observations=reports,differences=errors,summary=dict(cases=n*2,roots=2,failures=sum(v['failures']for v in reports.values()),invocations=sum(c.calls for c in cpu.values())))
if __name__=='__main__':print(json.dumps(direct_owner(sys.argv[1],int(sys.argv[2]))))
