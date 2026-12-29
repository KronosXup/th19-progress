"""Multi-level cursors for lookup and nearest selection. Compare untouched neighbors and current-node repair."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
from unicorn import UC_HOOK_MEM_WRITE
from collections import Counter
REMOVE=0x50bdb0
PICK=0x521b70
FIND=0x54fad0
EXTEND=(REMOVE,PICK,FIND)
B=DATA+0x400
LENGTH=0xc500
LIST=0x500
LINKS=0x640
COORD=0x740
ITEM=0x1000
NAME=0x4b4c
FIRST=0x5000
OLD=FIRST+0x152c
def fp(x):return single(fbits(x))
def place(i):return ITEM+i*0xd00
def search(d,j,r,addr):
    q=B+LIST-(0xff858 if addr==PICK else 0x1283c)
    n=(j//8)%11;level=j%4;occupied=bool(j%8>=4);current=LIST+20+level*4
    put(d,LIST+4,B+LINKS if n else 0)
    put(d,LIST+36,level)
    put(d,current,B+0x3c8 if occupied else 0)
    dest=min(3,level+occupied);key=r.randrange(7)
    # Exact ties, equality to the limiting radius, a disabled first element, negative radius, empty lists.
    mode=(j//88)%6
    x,y=r.randint(-70,70),r.randint(-70,70)
    radius=fp(r.choice([0.,-5.,5.,25.,33.,12.5]))
    if mode in (0,1,2,3):radius=5.
    put(d,COORD,fbits(x));put(d,COORD+4,fbits(y))
    shortest=fp(radius*radius);pick=0;matches=0
    for i in range(n):
        k=LINKS+16*i;p=place(i)
        put(d,k,B+p);put(d,k+4,B+k+16 if i+1<n else 0)
        put(d,k+8,B+k-16 if i else B+LIST)
        if addr==FIND:
            ident=r.randint(0,7);put(d,p+16,ident)
            if key!=0 and ident==key:
                matches+=1
                if not pick:pick=B+p
        else:
            active=r.randrange(2)
            if mode==0:u,v=x+3,y+4;active=1
            elif mode==1:u,v=x+(1 if i&1 else -1),y;active=1
            elif mode==2:u,v=x+(i%3),y;active=i!=0
            elif mode==3:u,v=x+(n-i)/4,y;active=1
            else:u,v=fp(x+r.uniform(-21,21)),fp(y+r.uniform(-21,21))
            put(d,p+0xc80,fbits(u));put(d,p+0xc84,fbits(v));put(d,p+0xcc8,int(active))
            dx,dy=fp(u-x),fp(v-y);d2=fp(fp(dx*dx)+fp(dy*dy))
            if active and d2<shortest:pick=B+p;shortest=d2;matches+=1
    after=bytearray(d)
    bypass=addr==FIND and key==0
    if not bypass:
        put(after,LIST+20+4*dest,0);put(after,LIST+36,max(0,dest-1))
    if addr==FIND:params=dict(ecx=q,args=(key,))
    else:params=dict(ecx=q,args=(B+COORD,),fp=(r.getrandbits(32),r.getrandbits(32),fbits(radius)))
    kind='null_key'if bypass else'empty'if not n else'first_of_many'if addr==FIND and matches>1 else'edge'if addr==PICK and mode==0 else 'tie'if addr==PICK and mode==1 and n>1 else 'match'if pick else'miss'
    return after,params,pick,dict.fromkeys((kind,'depth_limit'if level==3 and occupied else'depth_regular'),1)
def unlink(d,j,r):
    left=0x4200;right=0x4240;owner=NAME
    has_left=bool(j&1);has_right=bool(j&2);attached=bool(j&4)
    if j&64:owner=0x4320
    tail=bool(j&8)
    same=bool(j&16);ignore=bool(j&32)
    put(d,OLD,B+FIRST)
    put(d,OLD+4,B+right if has_right else 0)
    put(d,OLD+8,B+left if has_left else 0)
    put(d,OLD+12,B+owner if attached else 0)
    put(d,left+4,B+OLD);put(d,right+8,B+OLD)
    put(d,owner+16,B+OLD if tail else B+right)
    put(d,0x4b74,B+OLD if same else B+left)
    count=r.randint(1,256);put(d,0x4b78,count)
    put(d,FIRST+0x63a0,(r.getrandbits(32)&~0x40000)|(0x40000 if ignore else 0))
    after=bytearray(d)
    if same:put(after,0x4b74,get(d,OLD+4))
    if attached and tail:put(after,owner+16,get(d,OLD+8))
    if has_left:put(after,left+4,get(d,OLD+4))
    if has_right:put(after,right+8,get(d,OLD+8))
    after[OLD+4:OLD+16]=bytes(12)
    if not ignore:put(after,0x4b78,count-1)
    return after,dict(ecx=B,args=(B+FIRST,)),None,dict(current=int(same),tail_repair=int(attached and tail),counted=int(not ignore),unowned=int(not attached),both_neighbors=int(has_left and has_right))
def run(seed,n):
    plan,cpus=start();obs={};errors={}
    def outside(v,k,p,w,value,c):
        if STACK-65536<=p and p+w<=STACK:return
        if B<=p and p+w<=B+LENGTH:return
        c.bad.append((hex(p),w))
    for c in cpus.values():
        c.bad=[]
        c.v.mem_map(DATA-0x110000,0x110000,UC_PROT_READ)
        c.v.hook_add(UC_HOOK_MEM_WRITE,outside,c)
    for a in EXTEND:
        h=hex(a);r=keyed(seed,h);src=r.randbytes(LENGTH);paths=Counter()
        ledger=hashlib.sha256();result={m:hashlib.sha256()for m in cpus};bad=0
        for j in range(n):
            d=bytearray(src)
            after,params,ans,meta=unlink(d,j,r)if a==REMOVE else search(d,j,r,a)
            paths.update(meta);ledger.update(after+(b''if ans is None else word(ans)))
            for m,c in cpus.items():
                c.write(B,d);ret=c.call(a,**params,clobber=j)
                actual=c.read(B,LENGTH);result[m].update(actual+(b''if ans is None else word(ret)))
                if c.bad or actual!=after or (ans is not None and ans!=ret):
                    bad+=1;errors.setdefault(h,{}).setdefault(m,dict(case=j,offset=mismatch(after,actual),returns=[ans,ret],escape=c.bad[:3]));c.bad.clear()
        row=plan['procedures'][h]
        paths_seen={m:c.seen(a,row['length']if m=='R'else c.img.procs[c.addr[a]][0][1])for m,c in cpus.items()}
        obs[h]=dict(cases=n,models=[],paths=paths,failures=bad,image_blocks=paths_seen,expected=ledger.hexdigest(),hashes={m:v.hexdigest()for m,v in result.items()},
          same_observed_blocks=all(paths_seen['R']['blocks']==paths_seen[m]['blocks']for m in 'AB'))
    return dict(observations=obs,differences=errors,summary=dict(roots=len(obs),cases=n*len(obs),invocations=sum(c.calls for c in cpus.values()),failures=sum(x['failures']for x in obs.values())))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
