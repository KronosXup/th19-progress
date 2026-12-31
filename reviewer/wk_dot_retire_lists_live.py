"""Independently execute the native callback table and lookup/cleanup chain."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_retire_lists_probe import *
class Live(Engine):
 def __init__(self,im):
    super().__init__(im,native=True);m=self.m;orig=self.mode=='R'
    self.lock=0x62ad48 if orig else im.symbols['_creation_guard']
    self.page(self.lock);self.page(0);self.put(0,0xffffffff)
    services=[('lock',0x46230c,'_enter_guard'),('unlock',0x46231d,'_leave_guard'),('data-free',0x47a4db,'_heap_free'),('object-free',0x4633ed,'_object_free')]
    for i,(kind,ref,symbol)in enumerate(services):
        pc=ref if orig else finish+0x200+32*i
        if not orig:self.put(im.symbols[symbol],pc)
        m.hook_add(UC_HOOK_CODE,self.trap,kind,begin=pc,end=pc)
    lookup=0x4cb8b0 if orig else im.symbols['?lookup@Manager@@QAEPAUObject@@UHandle@@@Z']
    self.hits=0;self.callbacks=0
    def track(_m,_a,_n,_):self.hits+=1
    m.hook_add(UC_HOOK_CODE,track,begin=lookup,end=lookup)
    attached=self.get(self.table+8)
    def attached_hit(_m,_a,_n,_):self.callbacks+=1
    m.hook_add(UC_HOOK_CODE,attached_hit,begin=attached,end=attached)
 def trap(self,m,_a,_n,kind):
    sp=m.reg_read(UC_X86_REG_ESP);a=self.get(sp+4)
    if kind in ('lock','unlock'):check(a==self.lock,'guard identity');v='guard'
    else:
        check(a in (self.objs if kind=='object-free'else self.buffers),'actual heap target');v=a
    self.events.append((kind,v));m.reg_write(UC_X86_REG_EAX,0)
    m.reg_write(UC_X86_REG_ESP,sp+4);m.reg_write(UC_X86_REG_EIP,self.get(sp))
 def prime(self,seed,j,k):
    self.j=j;self.active=k;self.pages=set();r=random.Random(seed+'/live/'+str(j)+hex(k))
    for m in M:
        for s in (0,1,2,3,4,11,12,13,65535):self.touch(slot(m,s),0x64c)
        self.touch(m+0x714,64);self.touch(avail(m),32)
    target=extern[1]+0x4000
    for a in (*extern,G,owners,target):self.touch(a,0x900)
    self.buffers=[0x3a0000+i*0x1000 for i in range(6)]
    for a in self.buffers:self.touch(a,800)
    for a in sorted(self.pages):self.m.mem_write(a,bytes(4096))
    main=M[j%2];self.put(self.gl,main);self.put(self.lock+44,6);self.put(0,0xffffffff)
    self.objs=[slot(main,0),slot(main,3),slot(main,65535),*extern]
    r.shuffle(self.objs);n=(j%5+1)if k==0x4cbbd0 else j%6;self.objs=self.objs[:n]
    split=(j//6)%(n+1);self.lists=[self.objs[:split],self.objs[split:]]
    for t,o in enumerate(self.objs):
        self.put(o+0x508,G);self.put(o+0x4d8,0x256700+t)
        self.put(o+0x4dc,(o-slot(main,0))//0x64c if slot(main,0)<=o<=slot(main,65535)else t%4)
        slotno=0 if j%7==0 else (j+t)%6+1;self.put(o+0x600,slotno)
        self.put(o+0x564,0x442100+t);self.put(o+0x568,0x441100+t);self.put(o+0x2c,17)
        self.m.mem_write(o+0x644,b'\x01')
        self.put(o+0x50c,o);self.put(o+0x54c,o)
        for b in (0x50c,0x54c):
            owner=owners+48*t+(24 if b==0x54c else 0)
            self.put(o+b+12,owner if (j+t)%3 else 0);self.put(owner+16,o+b)
        a=self.buffers[t]if slotno==2 or (j+t)%3 else 0
        self.put(o+0x570,a);self.put(o+0x574,800 if a else 0)
        handles=[0x8123000b,0x8123000c,0x7777000d,0x8123000d,0,0x4321ffff,0x6666ffff]
        self.m.mem_write(self.buffers[t],b''.join(word(handles[(j+t+x)%7])for x in range(200)))
    for g,vals in zip((G,G+8),self.lists):
        nodes=[o+0x50c for o in vals];self.put(g,nodes[0]if nodes else 0);self.put(g+4,nodes[-1]if nodes else 0)
        for i,a in enumerate(nodes):
            self.put(a+4,nodes[i+1]if i+1<len(nodes)else 0);self.put(a+8,nodes[i-1]if i else 0)
    for i,a in enumerate([slot(main,11),slot(main,12),slot(main,13),target]):
        self.put(a+0x4d8,0x8123000b+i if i<3 else 0x4321ffff);self.m.mem_write(a+0x644,b'\x01'if i!=1 else b'\0');self.put(a+0x2c,17);self.m.mem_write(a+0x4b4,b'\x01')
    field=main+0x714+32*((j//5)%2)+8*((j//3)%2);self.put(field,target+0x50c);self.put(target+0x50c,target)
    self.hits=0;self.callbacks=0
def live(seed,n):
    q={m:Live(im)for m,im in [('R',Image(Path('/reference/original.exe'))),*((s,Image(Path('/artifacts/trial'+s),'battle',s))for s in 'AB')]}
    hist=collections.Counter();lookup_counts=collections.Counter();callbacks=collections.Counter();sums={m:hashlib.sha256()for m in q}
    for k in ROOTS:
        for j in range(n):
            first=None
            for m,e in q.items():
                e.prime(seed,j,k);result=e.run(k);check(e.get(0)==0xffffffff,'SEH TEB restored')
                got=(digest(result),e.callbacks)
                lookup_counts[m]+=e.hits;callbacks[m]+=e.callbacks;sums[m].update(got[0]+word(got[1]))
                if m=='R':
                    first=got;hist['lookup']+=e.hits;check(e.hits==200*e.callbacks,'original lookup count');hist.update(v[0]for v in result[1])
                else:check(got==first,'actual callback/lookup/storage chain '+str((j,k,m,e.hits,first[1])))
    hashes={m:v.hexdigest()for m,v in sums.items()};check(set(hashes.values())=={hashes['R']}and hist['lookup']>0 and hist['data-free']>0 and hist['object-free']>0 and len(set(callbacks.values()))==1,'native coverage')
    return dict(summary=dict(roots=2,cases=n*2,invocations=sum(sum(e.calls.values())for e in q.values()),failures=0),differences={},details=dict(counts=dict(hist),lookup_counts=dict(lookup_counts),callback_entries=dict(callbacks),hashes=hashes,scope='real callback table, lookup, storage cleanup, external return; boundary stubs only OS lock and final heap release'))
if __name__=='__main__':print(json.dumps(live(sys.argv[1],int(sys.argv[2]))))
