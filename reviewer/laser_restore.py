"""Rollback of native list ownership, creation, cursor callbacks and laser timers.
Rewind only the current image's own storage. No reference outputs supply candidate inputs.
Selections are derived from the four real dispatch sites in the supplied program."""
import sys
sys.path[:0]=['/judge','/libpy']
from laser_probe import *
SETUP=[(0x40ded0,0x464),(0x40de10,0x484),(0x40f620,0x46c),(0x40f6d0,0x460)]
ACTIONS=0x40df60
def save_state(c):
    return {p:c.read(p,n)for p,n in [(B,LEN),(0,4),(c.addr[SIDES],120),(c.addr[SPEED],4),(c.addr[POOL],4),(c.addr[TABLE],4)]}
def restore(c,b):
    for p,d in b.items():c.v.mem_write(p,d)
    check(save_state(c)==b,'incomplete restoration')
def op_list(kind,player,bit,rate,mode,flag,current,stale):
    return [(SETUP[kind][0],PARAM,(),(),None,PARAM),
        (BIND,NEW,(player,),(),None,None),(BIT,NEW,(bit,),(),None,None),
        (CREATE,M,(kind,PARAM),(),None,0 if stale else current+1),
        (AREA,M,(POS,0,flag),(0x7f809876,0x7fc43210,fbits(rate)),None,'sum'),
        (CANCEL,M,(mode,0),(),None,1),(CLEAR,M,(),(),None,0),
        (STYLE,0,(REF,flag),(),0,'style')]
def plan_input(r,j,init,alternate):
    n=j%4;kind=(n+int(alternate))%4
    player=(j//4+int(alternate))%2
    bit=(j^int(alternate))&1;radius=float((3*j)%30+(1 if alternate else 3))+.25
    current=u(init,M+0x3c)
    return dict(kind=kind,player=player,stale=alternate,
        commands=dict(factory=NEW,mutation=False,status=MASK if alternate else 0,
          radii={p:3+i*2+(j%7)for i,p in enumerate(SLOTS)},redirect={p:None for p in SLOTS}),
        operations=op_list(kind,player,bit,radius,j%3,(j//3)%2,current,alternate))
def expected(initial,spec,styles):
    b=initial.copy();c=spec['commands'];checks=[]
    for a,cx,args,fp,pop,ret in spec['operations']:
        log=[]
        if a in [h for h,z in SETUP]:
            z=SETUP[spec['kind']][1]
            b[PARAM-B:PARAM-B+z]=bytes(z)
            if a==0x40de10:put1(b,PARAM+0x2c,fbits(8.))
        elif a==BIND:put1(b,NEW+0x87c,args[0],SIDES+60*args[0])
        elif a==BIT:put1(b,NEW+0x8c0,(u(b,NEW+0x8c0)&~1)|args[0])
        elif a==CREATE:
            ident=u(b,M+0x3c)+1
            put1(b,M+0x3c,ident)
            log.append(('factory',args[0],ident,LABELS[args[0]]or 0))
            put1(b,NEW+0x94,ident)
            log.append(('init',NEW,PARAM,state(b,NEW)))
            if signed(c['status'])>=0:
                n=u(b,M+0x38);start=u(b,HEAD+4)
                put1(b,NEW+8,NEW,start,HEAD,0)
                if start:put1(b,start+8,NEW+8)
                if u(b,HEAD+16)==HEAD:put1(b,HEAD+16,NEW+8)
                put1(b,HEAD+4,NEW+8);put1(b,HEAD+12,HEAD);put1(b,M+0x38,n+1)
        elif a==STYLE:
            row=u(b,NEW+0x874);v=u(b,NEW+0x878)
            ret=args[1]if signed(get(styles,344*row+4))<0 else get(styles,344*row+4+20*v+4*args[1])
        else:
            if a==AREA:
                ret=0
                for i in range(3):put1(b,M+0x40+4*i,u(b,POS+4*i))
            depth=u(b,M+0x34);slot=M+0x24+depth*4
            if u(b,slot):
                depth=min(3,depth+1);put1(b,M+0x34,depth);slot=M+0x24+depth*4
            node=u(b,HEAD+4);visited=set()
            while node:
                check(node not in visited,'cycle in expected state')
                visited.add(node);obj=u(b,node);nxt=u(b,node+4);put1(b,slot,nxt)
                if a==CLEAR or u(b,obj+0x1c)!=1:
                    if a==CLEAR:
                        f=u(b,obj+0x844)
                        put1(b,obj+0x834,-1,0,0,u(b,obj+0x840) if f&1 else 0,f|1)
                        put1(b,obj+0x85c,0)
                    if a==AREA:
                        actual=(POS,fp[2],0,args[2]);ret+=c['radii'][obj]
                    else:actual=(1 if a==CLEAR else args[0],0)
                    log.append(('contact'if a==AREA else'cancel',obj,actual,state(b,obj)))
                node=nxt
            check(len(visited)==u(b,M+0x38),'owner count differs from links')
            put1(b,slot,0);put1(b,M+0x34,max(depth-1,0))
        checks.append((bytes(b),ret,log))
    return checks
def digest_steps(steps):
    h=hashlib.sha256()
    for b,v,log in steps:
        h.update(b);h.update(repr((v,log)).encode())
    return h.digest()
def step(c,spec,plan):
    c.commands=spec['commands'];result=[]
    for a,cx,args,fp,pop,ret in spec['operations']:
        c.entry=a;c.outside.clear();c.log.clear()
        value=c.call(a,ecx=cx,edx=0x132d5b20,args=args,fp=fp,pop=pop,limit=180000)
        check(c.read(0,4)==word(MASK),'exception state drift')
        permitted=[]
        if a in [x for x,z in SETUP]:
            check(all(z==[0,4]for z in c.outside),'write outside setup objects')
            permitted.append(ACTIONS)
        else:check(not c.outside,'write outside list objects')
        if a==CREATE:permitted.extend([*FACTORY,INSERT,BEGIN_PORT])
        if a in (AREA,CANCEL,CLEAR):permitted.append(AREA_PORT if a==AREA else CLEAR_PORT)
        def limit(q):
            if q in (AREA_PORT,CLEAR_PORT,BEGIN_PORT):return 1
            if c.mode!='R':return c.img.procs[c.addr[q]][0][1]
            if q in AUX:return AUX[q]
            return plan['procedures'][hex(q)]['length']
        c.seen(a,limit(a),[(q,limit(q))for q in permitted])
        data=c.read(B,LEN)
        if result:
            key=NEW+0x880-B
            check(get(data,key)==c.addr[SIDES]+60*spec['player'],'different side in owner')
            data=paint(data,key,SIDES+60*spec['player'])
        result.append((data,None if ret is None else value,c.log.copy()))
    return result
def run(seed,n):
    plan,cpus=start();ref=hashlib.sha256();outputs={m:hashlib.sha256()for m in cpus};diff={};stats=Counter()
    for c in cpus.values():
        setup(c)
        c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(MASK))
    styles={m:c.read(c.addr[STYLES]-4,48*344)for m,c in cpus.items()}
    check(len(set(styles.values()))==1,'different input data')
    r=keyed(seed,'list-windows')
    for j in range(n):
        initial,sides,*_=fixture(r,INSERT,j,styles['R'])
        put1(initial,M+0x3c,65535+3*j)
        wanted=plan_input(r,j,initial,False);wrong=plan_input(r,j,initial,True)
        direct=expected(initial,wanted,styles['R']);mistake=expected(initial,wrong,styles['R'])
        a=digest_steps(direct);b=digest_steps(mistake)
        check(a!=b,'wrong prediction unchanged')
        ref.update(a);stats['kind_'+str(j%4)]+=1
        edge=r.randbytes(32)
        for m,c in cpus.items():
            c.write(B-32,edge+initial+edge)
            for h,x in [(SPEED,word(fbits(1))),(TABLE,word(c.addr[SPEED])),(POOL,word(PROVIDER)),(SIDES,bytes(sides))]:
                c.v.mem_write(c.addr[h],x)
            snap=save_state(c)
            now=step(c,wanted,plan);after=save_state(c)
            restore(c,snap)
            predicted=step(c,wrong,plan);stale=c.read(M+0x3c,4)
            check(stale!=snap[B][M+0x3c-B:M+0x40-B],'counter unchanged')
            restore(c,snap);c.write(M+0x3c,stale)
            damaged=step(c,wanted,plan)
            check(damaged[3][1]==direct[3][1]+1 and get(damaged[3][0],NEW+0x94-B)==damaged[3][1] and digest_steps(damaged)!=a,'missed serial not detected')
            stats['omitted_serial_detected']+=1
            # A second control restores the links but leaves the count from a discarded full step.
            restore(c,snap)
            c.write(M+0x38,after[B][M+0x38-B:M+0x3c-B])
            unbalanced=step(c,wanted,plan)
            body=unbalanced[3][0]
            current=u(body,HEAD+4);previous=HEAD;walk=set()
            while current:
                check(current not in walk and u(body,current+8)==previous,'invalid back link')
                walk.add(current);previous,current=current,u(body,current+4)
            check(previous==u(body,HEAD+16) and len(walk)+1==u(body,M+0x38) and digest_steps(unbalanced)!=a,'partial restore of head count escaped')
            stats['omitted_list_count_detected']+=1
            restore(c,snap)
            replay=step(c,wanted,plan)
            check(c.read(B-32,32)==edge==c.read(B+LEN,32),'guard drift')
            check(save_state(c)==after and c.read(c.addr[SIDES],120)==bytes(sides),'direct and restored state differ')
            for label,seen,truth in [('direct',now,direct),('prediction',predicted,mistake),('replay',replay,direct)]:
                if seen!=truth:
                    ix=next(i for i,(actual,want)in enumerate(zip(seen,truth))if actual!=want)
                    x,y=seen[ix],truth[ix]
                    diff.setdefault(m,dict(window=j,phase=label,step=ix,offset=mismatch(x[0],y[0]),result=[x[1],y[1]],events=[x[2][:1],y[2][:1]]))
            outputs[m].update(digest_steps(replay));stats['restored']+=1
    return dict(summary=dict(cases=n,windows=n,roots=11,invocations=sum(c.calls for c in cpus.values()),additional_credit=0,failures=len(diff),per_window_steps=8),
        hashes={m:k.hexdigest()for m,k in outputs.items()},expected=ref.hexdigest(),differences=diff,history=stats,
        domain='Preset inputs. The real numeric constructors supply their block directly to the create call. Virtual initialization, contact, cancellation and object supply are monitored service boundaries.')
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
