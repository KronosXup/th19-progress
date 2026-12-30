"""Compare behavior plus class and method identities across layouts.
The original probe still records every pointer. A differing link order may move
the code. No pointer may move to another class, a helper, a thunk or an alias."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import wk_story_initializers_suite as physical
import wk_story_initializers_probe as init

def identity(c,h,t,plan):
    # Compare the raw trace to the actual data and code in this exact PE,
    # then require each compiled slot's complete public symbol set.
    desc=plan['procedures'][h]['details']
    root=int(desc['table'],16);upd=int(desc['update'],16)
    p=c.addr[root]
    v=c.img
    check(t==dict(table=hex(p),slot0=hex(v.ptr(p)),slot1=hex(v.ptr(p+4))),'unbound trace')
    check(p in v.reloc and p+4 in v.reloc and v.ptr(p+4)==c.addr[upd] and v.code(v.ptr(p)),'incorrect class')
    if c.mode=='R':
        check(v.ptr(p)==0x40e9b0 and v.ptr(p+4)==upd,'reference identity')
        return t
    n=desc['stage']
    name='Stage'+str(n)+'Story@@'
    expected=dict(table=['??_7'+name+'6B@'],slot0=['??_'+x+name+'UAEPAXI@Z' for x in 'EG'],
        slot1=['?f_'+format(upd,'x')+'@'+name+'UAEXXZ'])
    names={k:sorted(s for s,q in v.symbols.items() if q==int(a,16))for k,a in t.items()}
    check(names==expected and names['table']==[plan['anchors'][hex(root)]['symbol']],'wrong public method')
    return names

def identities(t):
    plan,cpu=start()
    check(set(t)==set('RAB') and all(set(x)==set(map(hex,init.BUILDERS))for x in t.values()),'table inventory')
    result={}
    for m,c in cpu.items():
        result[m]={h:identity(c,h,v,plan)for h,v in t[m].items()}
        for i,a in enumerate(init.BUILDERS):
            current=hex(a);other=hex(init.BUILDERS[i-1])
            for key in ('slot0','slot1','table'):
                if m=='R' and key=='slot0':continue
                wrong=dict(t[m][current]);wrong[key]=t[m][other][key]
                check(wrong!=t[m][current],'constant slot')
                try:identity(c,current,wrong,plan)
                except ValueError as exc:check(str(exc)=='unbound trace','wrong error')
                else:raise ValueError('accepted switched target')
    check(result['A']==result['B'],'different compiled class targets')
    return result
def run(seed,*params):
    observed=physical.joined(seed,*params)
    return dict(observed,tables=identities(observed['tables']))
if __name__=='__main__':print(json.dumps(run(sys.argv[1],*map(int,sys.argv[2:]))))
