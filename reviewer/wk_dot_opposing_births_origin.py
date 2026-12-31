"""Independent original and two actual native EX virtual start bodies, real RNG and real animation VM."""
import sys,json,copy,hashlib
sys.path[:0]=['/judge','/libpy']
import bare,inspect_module,native_identity as ni
bare.mapped=inspect_module.mapped=ni.mapped
from bare import *
import transits_probe as tr
import bows_probe as bo
from collections import Counter
from unicorn import UC_HOOK_BLOCK,UC_HOOK_CODE
NAMES={0x41af40:('nazrin','EXNazrinExtraInf',0x5a8e88,0x77c,0x54068c,0x540699,11),0x41bb20:('seiran','EXSeiranExtraInf',0x5a8f44,0x77c,0x5416fc,0x541709,15),0x41e200:('tsukasa','EXTsukasaExtraInf',0x5a90bc,0x780,0x41ebdb,0x41ebf2,16),0x424ea0:('toutetsu','EXToutetsuExtraInf',0x5a93dc,0x784,0x4258db,0x4258fc,21)}
# Two fixture-only globals already pinned in the existing bows registry, not new score.
FIXTURE={h:dict(code=False,offset=0,symbol=s,value_sha256='df3f619804a92fdb4057192dc43dd748ea778adc52bc498ce80524c014b81119',width=4)for h,s in [('0x5d1a54','_pause_state'),]}
bo.TYPES.update({0x41bb20:15})
tr.ARCS.update({0x41e200:16,0x424ea0:21})
def arc_variant(c,case,a,post,values):
    # Same complete existing stock physics expectations for the two new opposing-side arc variants.
    # The original Tsukasa program does not write the role-specific tail word; Toutetsu does.
    side=case['side'];b=case['data'];data=post[tr.OWNER];old=case['state'][tr.OWNER]
    view=bytearray(old);view[20:20+84]=b
    tr.timer(view,16+0x58);view[16+0x128:16+0x138]=word(tr.OBJ)+bytes(12)
    put(view,16+0x774,side);put(view,16+0x778,c.addr[tr.SIDES]+60*side)
    n=70+values[0][1]%60;put(view,16+0x6c,n)
    ratio=single(get(case['glob'][tr.SCALE]));start=tr.project(b[:12],side,ratio);dest=tr.project(b[12:24],1-side,ratio)
    view[16+0x70:16+0x7c]=start;view[16+0x110:16+0x128]=dest+b[12:24]
    if a==0x424ea0:put(view,16+0x780,get(b,0x48))
    check([v[0]for v in values[:3]]==[tr.SHORT,tr.NEXT,tr.NEXT],'actual short then two normal draws')
    rng_range=get(case['state'][4],16)
    begin=tr.point(tr.unit(values[1][1],rng_range)*100.,200.);end=tr.point(tr.unit(values[2][1],rng_range)*100.,-300.)
    if get(b,0x4c):begin=b[24:36];end=b[36:48]
    off=16+0xb8;tr.trajectory(c,case,a,data[off:off+88],tr.OBJ+0xb8,n,start,dest,begin,end)
    view[off:off+60]=start+dest+begin+end+start
    tr.timer(view,off+60);put(view,off+80,n);put(view,off+84,8)
    view[16+0x13c:16+0x770]=data[16+0x13c:16+0x770]
    check(c.extra[0]==(tr.SETUP,tr.OBJ)and c.extra[2]==(tr.INIT,tr.OBJ+0x13c),'actual setup order')
    handle=get(post[0],tr.mark(4)+0x4d8);put(view,16+0x138,handle)
    check(('create',tr.ORIGIN,case['animation'],tr.OBJ+0x70,0,MASK,0)in c.callsites,'actual creation input')
    check(get(data,16+0x75c)==tr.OBJ+4,'actual user data')
    check(data==view,'complete same original state field '+str(mismatch(view,data)))
    return paint(data,16+0x778,tr.SIDES+60*side)
tr.arc=arc_variant
def place_birth(c,case):
    # No standalone 51B6C0 route entry in this fixture. Only the four actual embedded/opposing birth owners.
    tr.start_frame(c,case['state'],case['glob'])
    c.extra.clear();c.seq.clear()
    c.write(tr.INBOX,case['data']);c.write(tr.TEMPLATE+case['animation']*tr.WIDTH,case['template'])
    c.v.mem_write(c.addr[tr.SIDES],case['banks'])
    for i in (0,1):
        c.write(tr.actor(i)+0x68c,case['players'][i]);c.write(tr.actor(i)+0x4adc,word(0))
        c.write(tr.gate(i)+0x4adc,word(0 if case['side']==i else tr.ORIGIN))
bo.place=place_birth
def fixture_plan():
    p=load('plan');check(ORIGINAL==sha(Path('/reference/original.exe').read_bytes())==p['reference'],'original executable pin')
    q=copy.deepcopy(p)
    for h,v in FIXTURE.items():
        check(h not in q['procedures']and h not in q['anchors'],'fresh fixture-only addresses')
        q['anchors'][h]=v
    return q
def ancestry(img,t):
    col=img.ptr(t-4);hi=img.ptr(col+16);ls=img.ptr(hi+12)
    return [img.read(img.ptr(img.ptr(ls+j*4))+8,80).split(b'\0')[0].decode()for j in range(img.ptr(hi+8))]
def constructors(cs):
    facts={};prior={}
    for m,c in cs.items():
        facts[m]={}
        c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK));c.v.mem_write(0x24,word(41))
        for a,(role,kls,table,n,start,end,scr)in NAMES.items():
            t=table if m=='R' else c.img.symbols['??_7'+kls+'@@6B@']
            check(c.img.ptr(t+4)==c.addr[a] and t+4 in c.img.reloc and ancestry(c.img,t)==['.?AV'+kls+'@@','.?AVExtraAttackBaseInf@@'],'actual direct original and real native slot 1 and inheritance')
            c.write(tr.OBJ-8,b'BEFORE!!'+bytes(n)+b'AFTER!!!')
            if m=='R':
                # Actual original factory constructor fragment; preceding operator-new/zero allocation is modeled by the zero initialized local storage.
                check(any(k in c.img.reloc and c.img.ptr(k)==table for k in range(start,end)),'original concrete class factory writes real vtable')
                v=c.v;v.reg_write(x.UC_X86_REG_EDI,tr.OBJ);v.reg_write(x.UC_X86_REG_ESI,tr.OBJ);v.reg_write(CX,tr.OBJ);v.reg_write(SP,STACK-0x400);v.reg_write(x.UC_X86_REG_EBP,STACK-0x100);v.reg_write(x.UC_X86_REG_MXCSR,0x1f80);v.reg_write(x.UC_X86_REG_FPCW,0x037f);
                try:v.emu_start(start,end,count=100000)
                except Exception as ex:raise ValueError((role,m,hex(v.reg_read(IP)),str(ex)))from ex
                check(v.reg_read(IP)==end,'actual original factory fragment')
            else:
                k=0x7fff1000;c.addr[k]=c.img.symbols['_place_'+role+'_extra'];check(c.call(k,args=(tr.OBJ,),pop=0,limit=200000)==tr.OBJ,'true native placement constructor')
            buf=c.read(tr.OBJ,n);check(get(buf)==t and c.read(tr.OBJ-8,8)==b'BEFORE!!'and c.read(tr.OBJ+n,8)==b'AFTER!!!','true constructor boundaries')
            physical=paint(buf,0,table);facts[m][hex(a)]=dict(kls=kls,base='ExtraAttackBaseInf',size=n,slot=1,state=sha(physical),script=scr)
            if m=='R':prior[a]=physical
            else:check(prior[a]==physical,'full native factory object '+role+' '+str(mismatch(prior[a],physical)))
    return facts
def run(seed,n):
    q=fixture_plan();ctor=constructors({m:Raw(m,q)for m in 'RAB'});cs={m:Raw(m,q)for m in 'RAB'}
    for c in cs.values():
        tr.init(c)
        for i in range(2):c.v.mem_map((bo.group_view(i)+0x81570c)&~4095,4096,UC_PROT_READ)
        c.selected=[];c.v.mem_write(c.addr[bo.PAUSE],word(bo.PAUSE_CONTEXT))
    obs={};errors={}
    for a,(role,kls,table,nbytes,beg,end,scr) in NAMES.items():
        h=hex(a);row=q['procedures'][h];embedded=role in ('seiran','nazrin');counts=Counter();dig={m:hashlib.sha256()for m in cs};bad=0;hooks={}
        for m,c in cs.items():
            p=c.addr[a];t=table if m=='R'else c.img.symbols['??_7'+kls+'@@6B@'];check(c.img.ptr(t+4)==p,'actual true slot entry')
            hooks[m]=(c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=p,end=p+row['length']-1),row['length'])
        for j in range(n):
            initial=bo.setup_case(q,seed,j,a)if embedded else tr.sample(seed,j,a)
            for m,c in cs.items():
                case=copy.deepcopy(initial);state=list(case['state']);t=table if m=='R'else c.img.symbols['??_7'+kls+'@@6B@'];state[tr.OWNER]=paint(state[tr.OWNER],16,t);case['state']=tuple(state)
                if embedded:bo.begin(c,a,case)
                else:place_birth(c,case)
                check(get(c.read(tr.OBJ,4))==t and c.img.ptr(t+4)==c.addr[a],'actual initialized native vptr and slot selected')
                try:actual=bo.run_one(c,a,case,j)if embedded else tr.procedure(c,a,j,case)
                except Exception as ex:raise ValueError((h,m,j,str(ex),str(c.extra)[:180],str(c.callsites)[:200]))from ex
                values=list(actual[0]);values[tr.OWNER]=paint(values[tr.OWNER],16,table);actual=(tuple(values),*actual[1:])
                if m=='R':ref=actual
                dig[m].update(tr.trace_hash(actual))
                if actual!=ref:
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(j=j,delta=str(tr.reason(ref,actual))[:300]))
            counts['side_'+str(case['side'])]+=1;counts['rng1']+=sum(i[1]==1 for i in c.seq);counts['rng4']+=sum(i[1]==4 for i in c.seq)
            counts['override'if get(case['data'],76)else'generated']+=1
            if embedded:counts['clear'if case['clear']else'run']+=1
            else:counts['create']+=1
        blocks={}
        for m,c in cs.items():
            hk,size=hooks[m];c.v.hook_del(hk);blocks[m]=c.seen(a,size)
        hs={m:v.hexdigest()for m,v in dig.items()};obs[h]=dict(cases=n,failures=bad,models=row['details']['models'],paths=counts,expected=hs['R'],hashes=hs,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'])
    return dict(summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cs.values()),failures=sum(x['failures']for x in obs.values())),observations=obs,differences=errors,constructors=ctor,os=cs['R'].os,behavior_scope='Actual base/RNG/curve/object defaults/script and allocation execution on all images, only original OS boundaries supplied; actual original factory fragments and native constructors separately fingerprinted; no host game returns.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
