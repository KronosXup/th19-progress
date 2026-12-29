"""A strict extension of the dormant-state interrupt test to all three fixed signals.
Measure the real speed stores separately from the invocation sequence and final state."""
import sys
sys.path[:0]=['/judge','/libpy']
import objects_probe as old
from objects_probe import *
from unicorn import UC_HOOK_CODE
BASE_MEM=0
RECORDED=(0x403f70,0x403fa0,0x40b7e0,0x40b810,0x40b840,0x4cb260,0x4cb280,0x4cb500,0x4cb7a0,0x4cb830,0x4da890,0x4dbe90)
def enable(c,plan):
    c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE)
    c.v.mem_write(0,word(MASK));c.v.mem_write(0x24,word(41));c.outside=[]
    proof=prepare(c,plan)
    def watch(v,k,a,n,value,unused):
        if STACK-65536<=a and a+n<=STACK:return
        if a==c.addr[STAMP]and n==4:return
        if a==0 and n==4:return
        if ORIGIN<=a and a+n<=ORIGIN+SIZE:return
        c.outside.append((hex(a),n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,watch)
    return proof
def run_group(seed,count):
    plan,cpus=start();verification={k:enable(c,plan)for k,c in cpus.items()}
    for c in cpus.values():c.v.mem_map(RESOURCE_TABLE&~4095,4096,UC_PROT_READ|UC_PROT_WRITE)
    check(verification['R']==verification['A']==verification['B'],'helper mismatch')
    results={};errors={};counts=Counter()
    for a in RECORDED:
        h=hex(a);row=plan['procedures'][h];k=row['details']['kind'];r=keyed(seed,h)
        case_hash=hashlib.sha256();image_hash={m:hashlib.sha256()for m in cpus};stats=Counter();failed=0
        for j in range(count):
            if k=='fixed_signal':
                code=row['details']['event']
                before,expected,order,args,ret,rate,connected=state(r,j*16+code,'signal')
                check(args['args']==(code,),'wrong event');args['args']=()
            else:before,expected,order,args,ret,rate,connected=state(r,j,k)
            case_hash.update(expected+repr((order,ret,rate)).encode())
            for ev in order:
                stats[ev[0]]+=1
                if ev[0]=='action':stats['callback_'+str(ev[1])]+=1
            for m,c in cpus.items():
                c.write(ORIGIN,before)
                if k=='owner_pose':
                    resources=bytearray(1024)
                    if j%9:put(resources,4*((j//5)%256),ORIGIN+BANK)
                    c.v.mem_write(RESOURCE_TABLE,bytes(resources))
                c.v.mem_write(c.addr[STAMP],word(rate));c.v.mem_write(c.addr[SLOT],word(c.addr[STAMP]if connected else 0))
                c.events.clear()
                try:out=c.call(a,**args,clobber=j,limit=150000)
                except Exception as exc:raise ValueError(str((h,j,m,str(exc),c.events[-3:])))from exc
                after=c.read(ORIGIN,SIZE)
                if k=='owner_pose':check(c.read(RESOURCE_TABLE,1024)==resources,'modified resource table')
                check(c.read(0,4)==word(MASK)and not c.outside,'exception chain or stray write '+str(c.outside[:3]))
                observed=get(c.read(c.addr[STAMP],4))
                image_hash[m].update(after+repr((c.events,out if ret is not None else None,observed)).encode())
                if after!=expected or c.events!=order or observed!=rate or (ret is not None and out!=ret):
                    failed+=1
                    errors.setdefault(h,{}).setdefault(m,dict(index=j,first_byte=mismatch(expected,after),expected_events=order[:22],actual_events=c.events[:22],rate=rate,observed=observed,wrong_return=ret is not None and out!=ret))
            counts[k]+=1
        marks={}
        for m,c in cpus.items():
            def size(t):
                if m=='R':
                    if t==ADV:return 14519
                    if t==0x462f2d:return 9
                    z=hex(t)
                    return plan['procedures'][z]['length']if z in plan['procedures']else plan['anchors'][z]['body']
                return c.img.procs[c.addr[t]][0][1]
            permit=[(t,size(t))for t in (LOOK,COPY,DELAY,ADV,MENU,CLOCK,*LEAVES,0x4c1c20,0x4cb7a0)if t!=a]
            if m=='R':
                c.addr[0x462f2d]=0x462f2d;permit.append((0x462f2d,9))
            else:
                guard=c.img.symbols.get('@__security_check_cookie@4')
                if guard:
                    check(c.img.units['@__security_check_cookie@4']=='services.obj','wrong guard')
                    c.addr[guard]=guard;permit.append((guard,c.img.procs[guard][0][1]))
            marks[m]=c.seen(a,size(a),permit)
        results[h]=dict(cases=count,failures=failed,operations=stats,expected=case_hash.hexdigest(),hashes={m:v.hexdigest()for m,v in image_hash.items()},
            restrictions='Valid callback 0..5, no update handler. Script disabled for this direct test.',models=[],image_blocks=marks,
            same_observed_blocks=all(marks['R']['blocks']==marks[m]['blocks']for m in 'AB'))
    return dict(summary=dict(roots=len(results),failures=sum(v['failures'] for v in results.values()),cases=sum(counts.values()),invocations=sum(c.calls for c in cpus.values()),service_models=[],calls_by_kind=counts),differences=errors,observations=results,anchors=verification)
if __name__=='__main__':print(json.dumps(run_group(sys.argv[1],int(sys.argv[2]))))
