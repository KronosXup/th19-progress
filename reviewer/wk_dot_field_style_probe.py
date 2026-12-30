import sys, struct
sys.path[:0]=['/judge','/libpy']
from spawn_check import *
from collections import Counter
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE, UC_HOOK_BLOCK
F=0x4100000;SH=DATA+0x11000;P=DATA+0x20000;PROF=DATA+0x6000;V=DATA+0xc000;Q=0x625440;E=0x4f1340;S=0x4f3910;L=0x22f4
TEMPLATE=0x3700000
def init(c):
 setup(c);c.core=list(c.regions)
 c.alloc_lock=0x62ad48 if c.mode=='R' else c.img.symbols['_allocation_guard'];c.v.mem_protect(c.alloc_lock&~4095,4096,UC_PROT_READ|UC_PROT_WRITE);c.mutex[c.alloc_lock]=2;c.v.mem_write(c.alloc_lock,LOCK_INIT)
 c.v.mem_map(TEMPLATE,0x30000,UC_PROT_READ|UC_PROT_WRITE);c.v.mem_map(F,0x816000,UC_PROT_READ|UC_PROT_WRITE)
 q=c.addr[Q];lo=q&~4095;hi=(q+L+4095)&~4095
 for page in range(lo,hi,4096):
  check(not c.img.code(page),'queue data');c.v.mem_protect(page,4096,UC_PROT_READ|UC_PROT_WRITE)
 if c.mode!='R':
  c.addr[E]=c.img.symbols['?f_4f1340@DropView@@QAEHABUFieldVolley@@@Z']
  c.addr[S]=c.img.symbols['?emit_one@DropView@@QAEHABUFieldVolley@@HHM@Z']
 else:c.addr[E]=E;c.addr[S]=S
 def entering(vm,a,n,u):
  sp=vm.reg_read(SP);c.indices.append(tuple(get(c.read(sp+4+k*4,4))for k in (1,2,3)))
 c.v.hook_add(UC_HOOK_CODE,entering,begin=c.addr[S],end=c.addr[S])
 c.addr[0x4f1460]=0x4f1460 if c.mode=='R' else c.img.symbols['?start_directives@FieldShot@@QAEXXZ']
 if c.mode=='R':c.addr[0x5d1a3c]=0x5d1a3c
 else:c.addr[0x5d1a3c]=c.img.symbols.get('_combat',DATA+0x8310)
 c.addr[0x4f11a0]=0x4f11a0 if c.mode=='R' else c.img.symbols['?f_4f11a0@FieldShot@@QAEXHH@Z']
 c.addr[0x4fbff0]=0x4fbff0 if c.mode=='R' else c.img.symbols.get('?update@FieldStylePulse@@QAEHXZ',0)
 c.v.mem_map(0x4a00000,0x20000,UC_PROT_READ|UC_PROT_WRITE)
def one(c,j):
 c.held.clear();c.regions=c.core;seeds,g,_,_,info=seed_state('field.trail114',3*j+1,CREATE);start_frame(c,seeds,g)
 c.regions=c.core+[(c.alloc_lock,48),(F+0x8156ac,0x90),(SH,0x1090),(c.addr[Q],L)]
 c.indices=[];w=lambda a,b:c.v.mem_write(a,bytes(b));wi=lambda a,v:w(a,word(v));wf=lambda a,f:wi(a,fbits(f))
 side=(j//16+j)%2;d=c.addr[0x5d1a60]+side*60;full=True;single=j%3!=1
 q=bytearray(L)
 for k in range(12):put(q,28+520*k,-1)
 w(c.addr[Q],q);w(F+0x8156ac,bytes(0x90));w(SH,bytes(0x1090));w(V,bytes(0x490));w(P,bytes(0x700))
 wi(c.addr[0x5d19bc],POOL);wi(d,F);wi(d+4,P);wi(d+44,PROF);w(PROF+0xb8,bytes([j%3==0]))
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
 co=1+j//5%6;ro=1+j//7%4;w(V+0x46c,struct.pack('<hhh',co,ro,(j+j//16)%13));wi(V+0x474,32 if j%3 else 0);wi(V+0x478,(1,3,7,42)[j%4]);w(V+0x485,bytes([j%3!=2]))
 aim=(.5,-1.25,3.75)[j%3]
 # Root/rate/sprite script and animation VM. No replacement for a game call.
 wi(0,0xffffffff);wi(c.addr[0x5d1a50],0);wf(c.addr[0x5c6418],1.);wi(c.addr[0x596da0],c.addr[0x5c6418])
 wf(F+0x48,0.); wi(F+0x815718,j%2)
 typ=(j//11*7+j%4)%48;color=j%16;wi(V,typ);wi(V+4,color)
 B=ORIGIN;T=0x4a10000;PROG=CODE;wi(F+0x81570c,B);wi(B+0x224,T);wi(B+0x22c,0);wi(RESOURCES+4*get(seeds[3],0),B)
 wi(POOL+0x64c08a4,0)
 aid=(37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,74,75,76,77,78,79,80,110,111,112,113,83,81,84,82,318,109,55,56,57,161,320,321,322,323,324,327,328,329,330)[typ];wi(T+4*aid,PROG);wi(T,PROG);w(PROG,struct.pack('<hHhHhHhH',2,8,0,0,-1,8,0,0))
 w(TEMPLATE+114*WIDTH,seeds[3][ORIGINALS-ORIGIN+info['chosen']*WIDTH:ORIGINALS-ORIGIN+(info['chosen']+1)*WIDTH])
 wi(B+0x210,TEMPLATE);wi(TEMPLATE+114*WIDTH+0x28,114);wi(T+4*114,PROG)
 wi(V+0x47c,-1);wi(V+0x480,0)
 if j%4 in (1,2):
  wi(V+0x48,2);wi(V+0x38,j%3);wi(V+0x4c,1)
 if j%4 in (0,2):
  n=1 if j%4==2 else 0;wi(V+0x48+44*n,0x80);wi(V+0x38+44*n,11);wi(V+0x4c+44*n,1)
 if single:result=c.call(S,ecx=F,args=(V,(j//3)%co,(j//11)%ro,fbits(aim)),clobber=j,limit=100000)
 else:result=c.call(E,ecx=F,args=(V,),clobber=j,limit=240000)
 initial_trail=get(c.read(SH+0x64c,4));check(bool(initial_trail)==(typ<4),'initial trail')
 shape=(j//5)%48; pal=(j*13)%19; aux=j%4==1
 bank_id=(j//3)%30; custom=172+(j%13);sim=(j//17)%2
 anims=(37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,74,75,76,77,78,79,80,110,111,112,113,83,81,84,82,318,109,55,56,57,161,320,321,322,323,324,327,328,329,330)
 wi(T+4*anims[shape],PROG);wi(T+4*custom,PROG)
 pr=DATA+0x8000; aux=j%3==1 and bool(c.addr[0x4fbff0])
 if aux:
  # These are genuine emitted types used by the pulse callback. Include 32-unit and 20-frame boundaries.
  typ2=(0,1,4,5,8,9,18,31,45)[j//3%9]; w(SH+0x1078,struct.pack('<HH',typ2,j%16))
  dist=(0.,31.75,32.,32.125)[j//5%4];gen=8+j%9
  wf(pr+0x48,x+dist);wf(pr+0x4c,y);wi(pr+0x563c,d);wi(pr+0x5628,gen)
  wi(SH+0x1070,gen-1 if j%7 else gen);wi(SH+0x104c,(19,20,21,50)[j//11%4])
  for id in (41,74,76,84,318):wi(T+4*id,PROG)
  c.regions.append((pr,0x5640))
  result=c.call(0x4fbff0,ecx=pr,clobber=j+1,limit=600000)
 else:
  # External direct calls to the appearance helper use its own valid palette range.
  shape=(j//3)%48;pal=j%16;wi(T+4*anims[shape],PROG)
  c.call(0x4f11a0,ecx=SH,args=(shape,pal),clobber=j+1,limit=600000)
 sh=bytearray(c.read(SH,0x1090));final_trail=get(sh,0x64c)
 if not aux:check(struct.unpack_from('<HH',sh,0x1078)==(shape,pal),'style entry arguments')
 if get(sh,0x1084):
  check(get(sh,0x1084)==d,'wrong shot owner');put(sh,0x1084,0x71717171)
 if get(sh,0x1074):
  check(get(sh,0x1074)==c.addr[0x5c6650]+344*typ,'wrong catalogue entry');put(sh,0x1074,0x72727272)
 view=bytearray(c.read(free,0x78));check(get(view,0x815720-0x8156ac)==d,'manager owner');put(view,0x815720-0x8156ac,0x71717171)
 check(not c.bad,'CPU write outside declared scene '+str(c.bad[:3]))
 check(not c.held and all(c.read(x,48)==LOCK_INIT for x in c.mutex),'game lock')
 trail_trans=(bool(initial_trail),bool(final_trail),initial_trail==final_trail,aux)
 return (result,tuple(c.indices),bytes(sh),bytes(view),c.read(c.addr[Q],L),tuple(c.read(p,n) for p,n in c.core),tuple(c.callsites),trail_trans)

def direct(seed,n):
    plan,cs=start();root=0x4f11a0;h=hex(root);length=plan['procedures'][h]['length'];rng=keyed(seed,h)
    hashes={m:hashlib.sha256()for m in cs};counts={m:0 for m in cs};prep={m:0 for m in cs};blocks={m:set()for m in cs};paths=Counter();bad={}
    for m,c in cs.items():
        init(c)
        # Actual caller prepare is measured separately from the scored root.
        prev=c.call;c.in_style=False
        entry=c.addr[root]
        def block(v,pc,span,_,m=m,c=c,entry=entry):
            if c.in_style:blocks[m].add((pc-entry,span))
        c.v.hook_add(UC_HOOK_BLOCK,block,begin=entry,end=entry+length-1)
        def call(addr,*args,m=m,c=c,prev=prev,**kw):
            if addr==root:
                c.in_style=True
                try:v=prev(addr,*args,**kw);counts[m]+=1
                finally:c.in_style=False
                return v
            prep[m]+=1
            return prev(addr,*args,**kw)
        c.call=call
    ids=[j for j in range(864)if j%3!=1]
    while len(ids)<n:
        j=rng.randrange(864,12000)
        if j%3!=1 and j not in ids:ids.append(j)
    ids=ids[:n];rng.shuffle(ids)
    for j in ids:
        values={}
        for m,c in cs.items():
            values[m]=one(c,j);hashes[m].update(repr(values[m]).encode())
        o=values['R'];paths['appearance']+=1;paths['trail '+str(o[-1])]+=1
        for m in 'AB':
            if values[m]!=o:
                q=bad.setdefault(h,{}).setdefault(m,dict(first=j,failures=0));q['failures']+=1
    check(set(counts.values())=={n}and set(prep.values())=={n} and all(cs[m].calls==counts[m]+prep[m] for m in cs),'actual separate call inventories')
    dig={m:d.hexdigest()for m,d in hashes.items()};b={m:dict(body=length,blocks=sorted(x),covered=len({i for a,z in x for i in range(a,min(length,a+z))}))for m,x in blocks.items()}
    return dict(observations={h:dict(cases=n,hashes=dig,expected=dig['R'],paths=paths,blocks=b,same_observed_blocks=b['R']==b['A']==b['B'],measured_calls=counts,preparation_calls=prep,models=['real slot, style, animation bank and bounded allocation services; callback path checked separately'],failures=len(bad.get(h,{})))},summary=dict(roots=1,cases=n,invocations=sum(counts.values()),failures=len(bad)),preparation_invocations=sum(prep.values()),differences=bad)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
