import sys, struct
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
F=0x4100000;SH=DATA+0x11000;P=DATA+0x20000;PROF=DATA+0x6000;V=DATA+0xc000;Q=0x625440;E=0x4f1340;S=0x4f3910;L=0x22f4
def init(c):
 c.v.mem_map(0,4096,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_write(0,word(0xffffffff))
 c.v.mem_map((DATA+0x64c0780)&~4095,0x2000,UC_PROT_READ|UC_PROT_WRITE)
 c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE)
 q=c.addr[Q];lo=q&~4095;hi=(q+L+4095)&~4095
 rate=c.addr[0x5c6418]; per={p for p in range(lo,hi,4096)}|{rate&~4095}
 def guard(v,access,a,size,value,_):
  check((q<=a and a+size<=q+L) or (a==rate and size==4),'write outside notice and clock')
 for page in per:
  check(not c.img.code(page) and not c.img.code(page+4095),'data only')
  c.v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
  c.v.hook_add(UC_HOOK_MEM_WRITE,guard,begin=page,end=page+4095)
 if c.mode!='R':
  c.addr[E]=c.img.symbols['?f_4f1340@DropView@@QAEHABUFieldVolley@@@Z']
  c.addr[S]=c.img.symbols['?emit_one@DropView@@QAEHABUFieldVolley@@HHM@Z']
 else:c.addr[E]=E;c.addr[S]=S
 def entering(vm,a,n,u):
  sp=vm.reg_read(SP);c.indices.append(tuple(get(c.read(sp+4+k*4,4))for k in (1,2,3)))
 c.v.hook_add(UC_HOOK_CODE,entering,begin=c.addr[S],end=c.addr[S])
def one(c,j):
 c.indices=[];w=lambda a,b:c.v.mem_write(a,bytes(b));wi=lambda a,v:w(a,word(v));wf=lambda a,f:wi(a,fbits(f))
 side=j%2;d=c.addr[0x5d1a60]+side*60;full=j%12>=4;single=j%5==0
 q=bytearray(L)
 for k in range(12):put(q,28+520*k,-1)
 w(c.addr[Q],q);w(F+0x8156ac,bytes(0x90));w(SH,bytes(0x1090));w(V,bytes(0x490));w(P,bytes(0x700))
 wi(c.addr[0x5d19bc],DATA);wi(d,F);wi(d+4,P);wi(d+44,PROF);w(PROF+0xb8,bytes([j%3==0]))
 wi(F+0x81571c,side);wi(F+0x815720,d);wf(F+0x48,16384.)
 free=F+0x8156ac;used=F+0x8156d4
 wi(free+16,SH if full else free);wi(used+16,used);wi(SH,SH)
 if full:wi(free+4,SH);wi(SH+8,free);wi(SH+12,free)
 for k in (0xfd8,0x101c,0x1030,0x1048,0x105c):
  wi(SH+k,3);wi(SH+k+4,7);wf(SH+k+8,7.125);wi(SH+k+12,j%3);wi(SH+k+16,j%4)
 wi(SH+0x10,0x344 if j%2 else 0x300);wi(SH+0x69c,9);wi(SH+0xfcc,36);wi(SH+0x1070,9)
 x=(0.,50.,-60.,64.)[j%4];y=(30.,100.,96.)[j%3]
 for n,f in zip((8,12,16,20,24,28,32,36),(x,y,7.5,(.25,-.75,3.3)[j%3],(.2,.5,-.125)[j%3],5.25,-1.5,(-4.,0.,2.5)[j%3])):wf(V+n,f)
 dx,dy=((0.,0.),(2.,4.),(-2.,0.),(3.,-2.))[(j//3)%4];wf(P+0x68c,x+dx);wf(P+0x690,y+dy)
 co=(-1,0,1,2,3,4)[(j//2)%6];ro=(-1,0,1,2,3)[(j//12)%5];w(V+0x46c,struct.pack('<hhh',co,ro,j%2));wi(V+0x474,32 if j%3 else 0);wi(V+0x478,(1,3,7,42)[j%4]);w(V+0x485,bytes([j%3!=2]))
 aim=(.5,-1.25,3.75)[j%3]
 # Root/rate/sprite script and animation VM. No replacement for a game call.
 wi(0,0xffffffff);wi(c.addr[0x5d1a50],0);wf(c.addr[0x5c6418],1.);wi(c.addr[0x596da0],c.addr[0x5c6418])
 wf(F+0x48,0.0 if j%5!=3 else 16384.); wi(F+0x815718,j%2)
 typ=(17,25,26,27,28)[j//2%5];color=j%4;wi(V,typ);wi(V+4,color)
 B=DATA+0x4000;T=DATA+0x8000;PROG=DATA+0x9100;wi(F+0x81570c,B);wi(B+0x224,T);wi(B+0x22c,0);wi(DATA+0x64c0780,B)
 wi(DATA+0x64c08a4,0)
 aid=(54,110,111,112,113)[j//2%5];wi(T+4*aid,PROG);wi(T,PROG);w(PROG,struct.pack('<hHhHhHhH',2,8,0,0,-1,8,0,0))
 wi(V+0x47c,-1);wi(V+0x480,0)
 if j%4 in (1,2):
  wi(V+0x48,2);wi(V+0x38,j%3);wi(V+0x4c,1)
 if j%4 in (0,2):
  n=1 if j%4==2 else 0;wi(V+0x48+44*n,0x80);wi(V+0x38+44*n,11);wi(V+0x4c+44*n,1)
 if single:result=c.call(S,ecx=F,args=(V,1 if co>1 else 0,1 if ro>1 else 0,fbits(aim)),clobber=j,limit=100000)
 else:result=c.call(E,ecx=F,args=(V,),clobber=j,limit=240000)
 sh=bytearray(c.read(SH,0x1090))
 if get(sh,0x1084):
  check(get(sh,0x1084)==d,'wrong shot owner');put(sh,0x1084,0x71717171)
 if get(sh,0x1074):
  check(get(sh,0x1074)==c.addr[0x5c6650]+344*typ,'wrong catalogue entry');put(sh,0x1074,0x72727272)
 view=bytearray(c.read(free,0x78));check(get(view,0x815720-0x8156ac)==d,'manager owner');put(view,0x815720-0x8156ac,0x71717171)
 return (result,tuple(c.indices),bytes(sh),bytes(view),c.read(c.addr[Q],L),c.read(DATA+0x64c0780,0x180))

def direct(seed,n):
    plan,cs=start();h=hex(E);length=plan['procedures'][h]['length'];rng=keyed(seed,h);ids=[j for j in range(360)if j%5!=0]
    while len(ids)<n:
        j=rng.randrange(360,20000)
        if j%5 and j not in ids:ids.append(j)
    ids=ids[:n];rng.shuffle(ids)
    obs={};bad={};hashes={m:hashlib.sha256()for m in cs};coverage={m:set()for m in cs};counts={m:c.calls for m,c in cs.items()};paths=Counter()
    for c in cs.values():init(c)
    for j in ids:
        samples={}
        for m,c in cs.items():
            c.blocks.clear();value=one(c,j);samples[m]=value
            a=c.addr[E];coverage[m].update((pc-a,k)for pc,k in c.blocks if a<=pc<a+length)
            hashes[m].update(repr(value).encode())
        if samples['R'][0]==1:paths['empty_pool_return']+=1
        else:paths['normal_return']+=1
        paths['real_child_calls']+=len(samples['R'][1]);paths['surviving_shot']+=get(samples['R'][2],0x1044)>0
        for m in 'AB':
            if samples[m]!=samples['R']:
                q=bad.setdefault(h,{}).setdefault(m,dict(first=j,failures=0));q['failures']+=1
    calls={m:c.calls-counts[m]for m,c in cs.items()};check(set(calls.values())=={n},'real direct calls')
    blocks={m:dict(body=length,blocks=sorted(b),covered=len({i for a,k in b for i in range(a,a+k)}))for m,b in coverage.items()}
    dig={m:v.hexdigest()for m,v in hashes.items()};o=dict(cases=n,paths=paths,hashes=dig,expected=dig['R'],measured_calls=calls,blocks=blocks,same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],failures=len(bad.get(h,{})),models=['real field slots, live script, animation VM initialization, two-sided bounded launch and notice queue'])
    return dict(observations={h:o},summary=dict(roots=1,cases=n,invocations=sum(calls.values()),failures=len(bad)),differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
