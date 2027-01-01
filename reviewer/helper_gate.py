"""Independently verify repeated callees on both layouts, including their complete referenced byte intervals."""
import sys
sys.path[:0]=['/judge','/libpy']
from inspect_module import *
def helpers():
    old=read_spec(Path('/judge/catalog.json'))
    plan=load('plan');result={};alerts={};checks=collections.Counter()
    ref=Image(Path('/reference/original.exe'));parent=load('retail')
    check(sha(Path('/reference/original.exe').read_bytes())==ORIGINAL==parent['artifact']==plan['reference'],'wrong reference')
    check(sha(Path('/accept/retail.json').read_bytes())==plan['body_record'],'other observer')
    for m in 'AB':
        img=Image(Path('/artifacts/trial'+m),'battle',m)
        names,addresses=mapped(img,plan)
        gh=load('helpers-'+m)
        check(gh['artifact']==sha(Path('/artifacts/trial'+m+'/group.dll').read_bytes()),'unrelated observations')
        check(gh['observer']==parent['observer'] and gh['tool']==parent['tool'],'changed independent observer')
        wanted={hex(addresses[int(h,16)]) for h,item in plan['anchors'].items()if item.get('scope')}
        check(set(gh['observed'])==wanted,'helper subset')
        for h,item in plan['anchors'].items():
            if not item.get('scope'):continue
            if item['scope']=='pilot':
                original=old['pilot']['procedures'][h]
                check(all(original[k]==item[y]for k,y in [('span','width'),('length','body'),('fields','fields'),('reference','reference'),('pdb','pdb')]),'changed historical helper')
            a=int(h,16);p=addresses[a];n=item['width'];l=item['body'];fields=item['fields']
            row=dict(length=l,span=n,fields=fields)
            check(img.units[item['symbol']]=='battle.obj','unexpected object')
            check([z[1]for z in img.procs[p]]==[item['pdb']],'different PDB length '+h)
            check(min(y for y in img.starts if y>p)-p==n,'different successor '+h)
            one=check_bounds(parent,a,row);two=check_bounds(gh,p,row)
            check(one['last']==two['last'] and one['noreturn']==two['noreturn'],'different terminator '+h)
            check(scan(ref,a,row)==scan(img,p,row),'different indirect targets '+h)
            r=ref.read(a,n);b=img.read(p,n)
            check(sha(r)==item['reference'],'wrong original helper')
            targets=[]
            for offset,kind,u in fields:
                t=int(u,16)
                check(read_target(r,a,offset,kind)==t,'wrong reference target')
                dest=addresses[t] if not a<=t<a+n else p+(t-a)
                check(read_target(b,p,offset,kind)==dest,'relocated helper calls wrong target')
                targets.append((offset,kind,dest))
            check(compare(b,r,targets,p),'helper byte mismatch '+h)
            for i in range(n):
                v=b[:i]+bytes([b[i]^1])+b[i+1:]
                check(not compare(v,r,targets,p),'corruption accepted')
                checks['byte']+=1
            for i,(k,w,target) in enumerate(targets):
                bad=targets.copy();bad[i]=(k,w,target+1)
                check(not compare(b,r,bad,p),'wrong symbol accepted')
                checks['symbol']+=1
            result.setdefault(h,{})[m]=dict(original=sha(r),compiled=sha(b),address=hex(p),rva=hex(p-img.base),body=l,span=n,raw=b==r,typed_operands=len(fields),verified=True)
    for h,x in result.items():
        if x['A']['rva']==x['B']['rva']:alerts[h]='same relative position'
    return dict(summary=dict(reused=len(result),failures=len(alerts),new_count=0),differences=alerts,checks=checks,entries=result)
print(json.dumps(helpers()))
