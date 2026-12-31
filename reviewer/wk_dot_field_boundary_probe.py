"""Real variable and fixed playfield boundary comparisons, exact SSE ABI."""
import sys,math,json
sys.path[:0]=['/judge','/libpy']
from bare import *
from collections import Counter
H=0x4edea0;ROOTS={H:127,0x4f6000:119,0x4f6080:124};S=DATA+0x1200
def run(seed,n,selected=(H,),control=False):
    _,cs=start();obs={};diff={}
    for a in selected:
        r=keyed(seed,hex(a));cov={m:set()for m in cs};dg={m:hashlib.sha256()for m in cs};count=Counter();paths=Counter();bad={}
        l=ROOTS[a]
        for j in range(n):
            mw=[.5,0.,1.,-4.,18.25,98.5][j%6];mh=[0.,1.,.25,4.,16.5,-8.][j//2%6];fw=[296.,0.,-10.,256.,291.5][j//7%5];fh=[448.,0.,-100.,32.,999.5][j//13%5]
            edge=j//4%4;bias=[0.,.0625,-.0625,.125,-.25][j//5%5];rx=r.randint(-180,180)*.125;ry=r.randint(1,420)+.125
            if a==H:lx,ux,ly,uy=-fw/2,fw/2,224.-fh/2,224.+fh/2;ax,ay=mw,mh
            else:lx,ux,ly,uy=-148.,148.,(-64. if a==0x4f6080 else 0.),448.;ax,ay=mw/2,mh/2
            x,y=[(lx-ax+bias,ry),(ux+ax+bias,ry),(rx,ly-ay+bias),(rx,uy+ay+bias)][edge]
            bits=list(map(fbits,[x,y,mw,mh,fw,fh]))
            special=j%9==0
            if special:bits[r.randrange(6)]=r.choice([0,0x80000000,1,0x80000002,0xff800000,0x7f800000,0x7fc0d3ab,0x7f800100,0xffc0d3ab])
            x,y,mx,my,w,h=map(single,bits);xw,yw,mb,nb,wb,hb=bits
            f=lambda x:single(fbits(x))
            if a==H:lo,hi,top,bottom=-w/2,w/2,224.-h/2,224.+h/2;ex,ey=mx,my
            else:lo,hi,top,bottom=-148.,148.,(-64. if a==0x4f6080 else 0.),448.;ex,ey=mx/2,my/2
            want=int(f(x+f(ex))<=f(lo) or f(x-f(ex))>=f(hi) or f(y+f(ey))<=f(top) or f(y-f(ey))>=f(bottom))
            z=word(r.getrandbits(32));buf=word(xw)+word(yw)+z
            fp=(r.getrandbits(32),mb,nb,wb)if a==H else(r.getrandbits(32),mb,nb)
            paths['outside' if want else'inside']+=1
            if special:paths['special']+=1
            for m,c in cs.items():
                c.write(S-4,word(0x22113344)+buf+word(0x88776655));before=c.calls;c.blocks.clear()
                got=c.call(a,ecx=S,args=(hb,)if a==H else (),fp=fp,pop=0,clobber=j)
                mem=c.read(S-4,20);desired=word(0x22113344)+buf+word(0x88776655)
                count[m]+=c.calls-before
                loc=c.addr[a];hits={(p-loc,min(n0,loc+l-p))for p,n0 in c.blocks if loc<=p<loc+l};check(hits,'real body')
                cov[m].update(hits);dg[m].update(word(got)+mem)
                if m=='R':check(got==want and mem==desired,'independent floating-point reference')
                elif got!=want or mem!=desired:bad.setdefault(m,dict(first=j,failures=0))['failures']+=1
        blocks={m:dict(body=l,covered=len({i for a0,n0 in z for i in range(a0,a0+n0)}),blocks=sorted(z))for m,z in cov.items()}
        hs={m:z.hexdigest()for m,z in dg.items()};check(set(count.values())=={n},'measured real direct calls')
        obs[hex(a)]=dict(cases=n,measured_calls=dict(count),hashes=hs,expected=hs['R'],same_observed_blocks=blocks['R']==blocks['A']==blocks['B'],blocks=blocks,paths=dict(paths),failures=len(bad),models=['Actual register/stack ABI with ordinary static Vec member, finite and NaN/infinity/signed-zero dimensions and distinct margins, full immutable point and guards.'])
        if bad:diff[hex(a)]=bad
    return dict(summary=dict(roots=len(obs),cases=sum(z['cases']for z in obs.values()),invocations=sum(sum(z['measured_calls'].values())for z in obs.values()),failures=len(diff)),observations=obs,differences=diff)
def direct(seed,n,control=False):return run(seed,n,(H,),control)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
