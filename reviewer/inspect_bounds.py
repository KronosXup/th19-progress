"""Independent supplemental gate. Reads no compiler inputs or old verdicts, never changes PE files.
The 133-entry gate is used unchanged for the historical set. Its scanner and comparator are reused here.
"""
import sys
sys.path[:0]=['/judge','/libpy']
import json,re,struct,time,collections
from pathlib import Path
from gate133 import Image,scan,compare,read_target,read_spec,check,sha,ORIGINAL,dis


# Reject malformed lengths before gate133 reads a possibly truncated final operand.
# The sealed comparator itself retains its original end-of-function check.
from gate133 import compare as frozen_compare
def compare(buf,orig,positions,loc):
    return len(buf)==len(orig) and frozen_compare(buf,orig,positions,loc)

def load(k):return json.loads(Path('/accept/'+k+'.json').read_bytes())
def mapped(img,plan):
    names={}
    for n,p in img.symbols.items():
        found=re.match(r'^\?f_([0-9a-f]{6})@',n)
        if not found:continue
        h='0x'+found[1]
        check(h not in names and p is not None,'ambiguous scored label '+h)
        names[h]=n
    roots=plan['procedures']
    check(set(roots)==set(names),'unexpected or missing symbols')
    local={}
    for h in names:
        p=img.symbols[names[h]]
        check(img.code(p) and p in img.starts and img.units[names[h]]=='battle.obj','not compiler generated: '+h)
        local[int(h,16)]=p
    for h,definition in plan['anchors'].items():
        s=definition['symbol']
        check(h not in names and img.symbols.get(s) is not None,'ambiguous dependency '+h)
        p=img.symbols[s]+definition.get('offset',0)
        local[int(h,16)]=p
        check(img.code(p)==definition['code'],'wrong target section '+h)
        if img.code(p):check(p in img.starts,'callee outside function entry')
        if 'value_sha256' in definition:
            check(sha(img.read(p,definition['width']))==definition['value_sha256'],'wrong data '+h)
    check(len(set(local.values()))==len(local),'aliased symbols')
    return names,local
def check_bounds(ghidra,p,entry):
    r=ghidra['observed'].get(hex(p),{})
    check(r.get('contiguous') and r['ranges']==1 and r['n']==entry['length'] and int(r['end'],16)+1==p+r['n'],'external body measurement mismatch')
    return r
def inspect():
    t=time.monotonic()
    plan=load('plan');parent=load('retail')
    check(sha(Path('/accept/retail.json').read_bytes())==plan['body_record'],'changed body record')
    old=read_spec(Path('/judge/catalog.json'))
    prior={h for unit in old.values() for h in unit['procedures']}|{'0x4111e0'}
    check(not set(plan['procedures']).intersection(prior),'duplicate historical entry')
    check(sha(Path('/reference/original.exe').read_bytes())==ORIGINAL==plan['reference']==parent['artifact'],'wrong reference')
    r=Image(Path('/reference/original.exe'))
    imgs={};labels={};maps={};gh={}
    for m in 'AB':
        p=Path('/artifacts/trial'+m)
        imgs[m]=img=Image(p,'battle',m)
        labels[m],maps[m]=mapped(img,plan)
        gh[m]=load(m)
        check(gh[m]['artifact']==sha((p/'group.dll').read_bytes()),'unrelated Ghidra artifact')
        check(gh[m]['observer']==parent['observer'] and gh[m]['tool']==parent['tool'],'different observer')
        check(set(gh[m]['observed'])=={hex(maps[m][int(h,16)]) for h in plan['procedures']},'observed subset')
    check(labels['A']==labels['B'],'inconsistent identity')
    rows={};rejected={};ctrl=collections.Counter();tot=collections.Counter()
    for h,entry in plan['procedures'].items():
        a=int(h,16)
        n=entry['span'];l=entry['length']
        check(a+n==int(entry['next'],16) and n>=l and l>0,'bad interval')
        original=r.read(a,n)
        check(sha(original)==entry['reference'] and sha(original[:l])==entry['body'],'wrong interval')
        z=check_bounds(parent,a,entry)
        check(scan(r,a,entry)==entry['indirect'],'unknown reference branch')
        out=rows[h]=dict(length=l,span=n,fields=len(entry['fields']),group=entry['details']['kind'],links={},direct_callers=entry['callers'],reference=sha(original))
        for m,img in imgs.items():
            p=maps[m][a];rva=p-img.base
            label=labels[m][h]
            gap=min((q-p for q in img.starts if q>p),default=None)
            proc=img.procs[p]
            info=out['links'][m]=dict(va=hex(p),rva=hex(rva),symbol=label,pdb=proc,span=gap)
            causes=info['failures']=[]
            if gap!=n:causes.append('next entry')
            if [v[1] for v in proc]!=[entry['pdb']]:causes.append('PDB length')
            try:
                z2=check_bounds(gh[m],p,entry)
                if (z['last'],z['noreturn'])!=(z2['last'],z2['noreturn']):causes.append('terminator')
            except ValueError:causes.append('body')
            if gap is None:continue
            expected=[];shifted=bytearray(original)
            for k,kind,target in entry['fields']:
                t0=int(target,16)
                check(read_target(original,a,k,kind)==t0,'original operand mismatch')
                new=p+t0-a if a<=t0<a+n else maps[m][t0]
                if t0 in r.imports:check(r.imports[t0]==img.imports[new],'changed import')
                expected.append((k,kind,new))
                struct.pack_into('<I',shifted,k,(new if kind=='abs32' else new-p-k-4)&0xffffffff)
            actual=img.read(p,gap)
            info.update(raw=actual==original,artifact_sha256=sha(actual),expected_sha256=sha(shifted),field_targets=[(k,w,hex(value)) for k,w,value in expected])
            if gap==n:
                try:
                    if scan(img,p,entry)!=entry['indirect']:causes.append('transfer sites')
                except ValueError:causes.append('operand typing')
            if not compare(actual,original,expected,p) or actual!=shifted:
                causes.append('interval bytes')
                delta=[i for i in range(min(n,gap)) if shifted[i]!=actual[i]]+list(range(min(n,gap),max(n,gap)))
                info.update(different=len(delta),first_offsets=delta[:16])
            if not causes:
                check(all(not compare(test,original,expected,p) for test in (actual[:-1],actual+b'\x00')),'accepted length control')
                ctrl['length']+=2
                bad=bytearray(actual)
                for i in range(n):
                    bad[i]^=1
                    check(not compare(bad,original,expected,p),'single-byte mutation accepted '+h)
                    bad[i]^=1;ctrl['byte']+=1
                for j,(k,w,target) in enumerate(expected):
                    bad_targets=expected.copy();bad_targets[j]=(k,w,target+1)
                    check(not compare(actual,original,bad_targets,p),'wrong symbol accepted')
                    ctrl['symbol']+=1
        reasons={m:v['failures'] for m,v in out['links'].items() if v['failures']}
        if out['links']['A']['rva']==out['links']['B']['rva']:reasons['AB']=['same relative position']
        if reasons:
            rejected[h]=reasons
            out['verdict']='unmatched'
        else:
            status='raw' if all(x['raw'] for x in out['links'].values()) else 'mapped_only'
            out['verdict']=status;tot[status]+=1;tot[status+'_span']+=n;tot['span']+=n;tot['body']+=l
    return dict(summary=dict(**tot,registered=len(rows),failures=len(rejected)),entries=rows,controls=ctrl,unmatched=rejected,elapsed=time.monotonic()-t)
if __name__=='__main__':print(json.dumps(inspect(),allow_nan=False))
