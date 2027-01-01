"""Re-exercise old deployment and alternate-activation inputs on the same compiled clients."""
import sys
sys.path[:0]=['/judge','/libpy']
from activation_probe import *
import wk_dot_bomb_cohort_starts as first
from wk_marker_probe import rd,service_writes,first_delta
REI,SEI,NAZ,AUN,MAMI,SUI=0x53c7d0,0x41b5c0,0x540f00,0x53fe30,0x41ed00,0x4259e0
ROLES=(REI,SEI,NAZ,AUN,MAMI,SUI)
def connect(c,plan):
    first.prepare_case(c,plan)
    c.heap=None;c.visits=[];c.effects=[];c.allocating=False
    def observe(vm,k,p,n,v,_):
        check(OBJECT<=p and p+n<=OBJECT+c.extent,'unexpected owner write')
        if c.allocating:c.effects.append((p-OBJECT,n))
    c.v.hook_add(UC_HOOK_MEM_WRITE,observe,None,begin=OUTER,end=OUTER+343)
    def at_start(vm,p,n,a):
        table=ACTORS[a][0];obj=CLOCK_OWNER if a==MAMI else OBJECT
        check(rd(c,obj)==c.addr[table] and rd(c,c.addr[table]+4)==p and vm.reg_read(CX)==obj,'start table')
        if a!=MAMI:
            c.visits.append(('begin',a,rd(c,vm.reg_read(SP)+4)));c.allocating=True
    for i,h in enumerate(ROLES):
        table=ACTORS[h][0];p=c.addr[h]
        check(int(plan['procedures'][hex(h)]['details']['table'],16)==table,'registry')
        if c.mode=='R':check(table+4 in c.img.reloc and rd(c,table+4)==p,'role selection')
        else:
            locator=c.img.symbols['??_7'+({0x53c7d0:'BombReimuInf',0x41b5c0:'BombSeiranInf',0x53dc50:'BombMarisaInf'}[h])+'@@6B@'];check(rd(c,locator+4)==p,'true compiled role startup')
        c.addr[table]=table if c.mode=='R'else locator
        c.v.hook_add(UC_HOOK_CODE,at_start,h,begin=p,end=p)
def fixture(seed,j,h):
    return initialize_case(seed,j,h)if h==MAMI else sample(seed,j,h)
def begin(c,h,q):
    c.side=q['side'];c.writes.clear();c.os.clear()
    if h==MAMI:return arrange(c,q)
    return place(c,q)
def run(c,h,q,inputs):
    c.writes.clear();c.os.clear();reset_events(c)
    if h==MAMI:
        z=perform(c,dict(addr=h,ecx=CLOCK_OWNER,args=(q['side'],),limit=600000,clobber=q['j']),1)
        after=list(z[0])
        check(c.read(c.addr[SIDES],120)==q['actors'] and all(c.read(p,WIDTH)==v for p,v in q['templates'].items()),'input mutation')
        if c.mode=='R':
            check(not z[2],'four-handle return')
            previous.activation(c,h,q,inputs,after)
        table=q['table']
        check(rd(c,CLOCK_OWNER)==c.addr[table]and rd(c,CLOCK_OWNER+0xc4)==c.addr[SIDES]+c.side*60,'bound role')
        after[OWNER]=paint(paint(after[OWNER],16,table),16+0xc4,SIDES+60*c.side)
        for i in range(2):
            p=16+0x6c*i+0x68
            check(get(after[ROWS],p)==c.addr[SIDES]+60*i,'panel owner')
            after[ROWS]=paint(after[ROWS],p,SIDES+60*i)
        out=(tuple(after),z[1],z[2],tuple(c.touch),tuple(c.load_order))
    else:
        out=raw(c,q,inspect if c.mode=='R'else None,inputs)
        check(c.read(c.addr[SIDES],120)==q['actors'] and all(c.read(p,WIDTH)==v for p,v in q['templates'].items()),'inputs changed')
    check(out[0][6]==q['rows'][6],'speed not restored')
    for code in (3,4):
        stream=bytearray(q['rows'][code+1]);value=get(stream,4)
        for _ in range(out[1].count(('next',code))):value=value*48271%2147483647;put(stream,4,value);put(stream,20,value)
        check(out[0][code+1]==stream,'RNG advance')
    records=[]
    for p,n,v in c.writes:
        if p==OBJECT+0xc4:
            check(n==4 and v==c.addr[SIDES]+60*c.side,'incorrect player')
            v=SIDES+60*c.side
        records.append((p,n,v))
    return out,tuple(records)
def direct(seed,n):
    plan,cs=start();obs={};bad={}
    for c in cs.values():connect(c,plan)
    for h in ROLES:
        k=hex(h);row=plan['procedures'][k];seen=Counter()
        lengths={m:row['length'] if m=='R'else c.img.procs[c.addr[h]][0][1]for m,c in cs.items()}
        hooks={m:c.v.hook_add(UC_HOOK_BLOCK,c._block,begin=c.addr[h],end=c.addr[h]+lengths[m]-1)for m,c in cs.items()}
        hashes,writes=({m:hashlib.sha256()for m in cs}for _ in range(2))
        projection=hashlib.sha256();fails=0
        for j in range(n):
            q=fixture(seed,j,h)
            for m,c in cs.items():
                try:got,w=run(c,h,q,begin(c,h,q))
                except Exception as e:raise ValueError(f'{h:x} {m} {j} {e}')from e
                hashes[m].update(trace_hash(got));writes[m].update(repr(w).encode())
                if m=='R':
                    ref=got;rw,pairs=service_writes(w,c.os);projection.update(repr(rw).encode());seen['os_pairs']+=pairs
                elif got!=ref or w!=rw:
                    fails+=1
                    msg=dict(j=j,state=reason(ref[:3],got[:3]) if ref[:3]!=got[:3]else None,
                            writes=first_delta(rw,w)if rw!=w else None,extra=ref[3:]!=got[3:])
                    bad.setdefault(k,{}).setdefault(m,dict(n=0,first=msg))['n']+=1
            seen['side_'+str(q['side'])]+=1
            seen[('visible_' if h==MAMI else 'panel_')+str(int(q['active']))]+=1
            seen['rng4_calls']+=ref[1].count(('next',4))
            seen['create']+=sum(e[0]=='create'for e in ref[1])
            if h==MAMI:
                seen['delete_'+str(q['flag']&1)]+=1
                for name in ('dispose','delayed','immediate','release'):seen[name]+=sum(e[0]==name for e in ref[1])
            meter=signed(get(q['rows'][STATS],q['side']*0x120+36))
            seen['below'if meter<0 else'above'if meter>2500 else'inside']+=1
        blocks={}
        for m,c in cs.items():c.v.hook_del(hooks[m]);blocks[m]=c.seen(h,lengths[m])
        obs[k]=dict(cases=n,expected=hashes['R'].hexdigest(),hashes={m:v.hexdigest()for m,v in hashes.items()},
            writes={m:v.hexdigest()for m,v in writes.items()},with_private_lock=projection.hexdigest(),blocks=blocks,models=row['details']['models'],
            same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],paths=seen,failures=fails)
    return dict(observations=obs,summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cs.values()),failures=sum(x['failures']for x in obs.values())),differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
