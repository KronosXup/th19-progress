import sys,copy,json,collections,time
sys.path[:0]=['/judge','/libpy']
from pathlib import Path
import inspect_bounds as frozen,inspect_module
from gate133 import Image,check,sha
from native_laser_units_v11 import identify,mapped,EVIDENCE_SHA,lock_identity,legacy_record
def eh_scope(ref,img,h,plan):
 from gate133 import read_target,compare
 a=int(h,16);name=plan['native_entries'][h]['symbol'];b=img.symbols[name]
 state_count=1 if a in (0x414b00,0x414b70,0x414be0,0x414c50)else 2
 rh=ref.ptr(a+6);lh=img.symbols['__ehhandler$'+name];rf=ref.ptr(rh+20);lf=img.symbols['__ehfuncinfo$'+name];ru=ref.ptr(rf+8);lu=img.symbols['__unwindtable$'+name];rp=ref.ptr(ru+4);lp=img.symbols['__unwindfunclet$'+name+'$0']
 check(a+6 in ref.reloc and b+6 in img.reloc and img.ptr(b+6)==lh and ref.ptr(rf+4)==img.ptr(lf+4)==state_count,'actual EH handler identity '+h)
 def exact(x,y,n,fields):
  original=ref.read(x,n);actual=img.read(y,n);targets=[]
  for off,k,old,new in fields:
   check(read_target(original,x,off,k)==old and read_target(actual,y,off,k)==new,'actual EH reference '+h)
   if k=='abs32':check(x+off in ref.reloc and y+off in img.reloc,'actual EH relocation '+h)
   targets.append((off,k,new))
  check(compare(actual,original,targets,y),'actual complete EH code or metadata '+h)
 exact(rh,lh,29,[(15,'rel32',0x462f2d,img.symbols['@__security_check_cookie@4']),(20,'abs32',rf,lf),(25,'rel32',0x464538,img.symbols['___CxxFrameHandler3'])]);exact(rf,lf,36,[(8,'abs32',ru,lu)]);fields=[(4,'abs32',rp,lp)]
 if state_count==2:fields.append((12,'abs32',0x464727,img.symbols['___std_terminate']))
 exact(ru,lu,state_count*8,fields)
 old_guard={0x414d80:('LaserInf',0x415310),0x414e50:('LaserInfiniteInf',0x4152a0),0x414f00:('LaserBeamInf',0x415230),0x414fb0:('LaserCurveInf',0x4151c0)}
 if a in old_guard:t,rg=old_guard[a];ng=next(k for k in img.symbols if k.startswith('??1ConstructionGuard@?$LaserObjectAllocator@V'+t+'@@'))
 else:rg=0x401db0;ng='??1debug_memory_resource@@UAE@XZ'
 exact(rp,lp,8,[(4,'rel32',rg,img.symbols[ng])]);return dict(handler=29,funcinfo=36,unwind=state_count*8,actual_funclet=8,terminate=state_count==2,non_scoring=True)
def inspect():
 t=time.monotonic();plans=frozen.load('laser-scopes-v11');rec=frozen.load('laser-exact-source-record-v11');mode=sys.argv[-1]
 check(mode in ('ordered','ordinary')and sha(Path('/accept/laser-exact-source-record-v11.json').read_bytes())==EVIDENCE_SHA and sha(Path('/accept/laser-scopes-v11.json').read_bytes())==rec['scopes_sha'],'fixed exact root scope and source object record')
 check(len(plans)==18 and set(plans)==set(rec['items'])and all(set(x['procedures'])=={h}for h,x in plans.items()),'only exact actual 18 scopes')
 parent=Image(Path('/reference/original.exe'));imgs={m:Image(Path('/artifacts/trial'+m),'battle',m)for m in 'AB'};oldobs={m:frozen.load(m)for m in 'AB'};old=legacy_record();oldroots=old['roots']
 for h,p in plans.items():
  q=dict(p,procedures={k:v['row']for k,v in oldroots.items()}|p['procedures'],anchors=dict(old['anchors']))
  for k,v in p['anchors'].items():
   if k in q['anchors']:check(all(v.get(n,0)==q['anchors'][k].get(n,0)for n in ('symbol','code','offset')),'shared actual anchor identity')
   else:q['anchors'][k]=v
  plans[h]=q
 ranges=sorted((int(h,16),int(v['procedures'][h]['next'],16))for h,v in plans.items());check(all(a<b and(i==0 or ranges[i-1][1]<=a)for i,(a,b)in enumerate(ranges)),'disjoint original intervals')
 ident={h:{m:identify(img,plan,parent)for m,img in imgs.items()}for h,plan in plans.items()};locks={m:lock_identity(parent,img,mode+'/'+m)for m,img in imgs.items()}
 for m in 'AB':
  linked=sorted((ident[h][m][1][int(h,16)],ident[h][m][1][int(h,16)]+v['procedures'][h]['span'])for h,v in plans.items());check(all(a<b and(i==0 or linked[i-1][1]<=a)for i,(a,b)in enumerate(linked)),'disjoint actual intervals')
  check(set(oldobs[m]['observed'])=={hex(ident[h][m][1][int(h,16)])for h in plans}|{hex(imgs[m].symbols[v['symbol']])for v in oldroots.values()},'all actual new and explicit old observations')
 eh={m:{h:eh_scope(parent,img,h,p)for h,p in plans.items()if int(h,16) in (0x414b00,0x414b70,0x414be0,0x414c50,0x414d80,0x414e50,0x414f00,0x414fb0,0x415c60)}for m,img in imgs.items()};old=(frozen.load,frozen.mapped,inspect_module.mapped);tot=collections.Counter();ctrl=collections.Counter();entries={};rejected={};negative=0;previous=None;scope_results={};oldn=len(oldroots);oldspan=sum(v['row']['span']for v in oldroots.values());oldfields=sum(len(v['row']['fields'])for v in oldroots.values())
 try:
  frozen.mapped=inspect_module.mapped=mapped
  for h,p in plans.items():
   def get(k):
    if k=='plan':return p
    if k in ('A','B'):
     sites={hex(ident[h][k][1][int(h,16)])}|{hex(imgs[k].symbols[v['symbol']])for v in oldroots.values()};z=oldobs[k];return dict(z,observed={v:z['observed'][v]for v in sites})
    return old[0](k)
   frozen.load=get
   z=frozen.inspect();check(set(z['entries'])==set(oldroots)|{h} and not set(z['unmatched'])&set(oldroots),'all explicit previously matched roots retained in same actual products')
   prev={k:z['entries'][k]for k in oldroots}
   if previous is None:previous=prev
   else:check(prev==previous,'all old explicit physical results identical across scopes')
   row=z['entries'][h];entries[h]=row;check(row['verdict']!='unmatched','new original strict byte scope rejected')
   expect={'byte':2*(oldspan+row['span']),'length':4*(oldn+1),'symbol':2*(oldfields+row['fields'])}
   check(all(z['controls'].get(k,0)==v for k,v in expect.items()),'all actual old and new negative controls')
   ctrl.update({'byte':2*row['span'],'length':4,'symbol':2*row['fields']})
   typ=row['verdict'];tot.update({'registered':1,typ:1,typ+'_span':row['span'],'span':row['span'],'body':row['length']})
   scope_results[h]={'complete_original_controls':z['controls'],'explicit_old_roots':oldn,'new_root':h}
   s=p['native_entries'][h]
   for m,img in imgs.items():
    changes=[('unit',s['symbol']),('pdb',None),('name',None)]
    if s['kind']=='virtual':changes.extend((('slot',None),('type',None)))
    else:changes.extend((('unit',s['linked_chain'][0]['symbol']),('retail_offset',None),('linked_offset',None),('caller_pdb',None)))
    for kind,k in changes:
     q=copy.deepcopy(p);x=q['native_entries'][h]
     if kind=='unit':q['unit_profile'][k]='foreign.obj'
     elif kind=='pdb':x['pdb_name']+='wrong'
     elif kind=='name':x['symbol']='?missingNativeIdentity@@YAXXZ'
     elif kind=='slot':x['slot']+=1
     elif kind=='type':x['retail_type']+='wrong'
     elif kind=='retail_offset':x['retail_chain'][0]['offset']+=1
     elif kind=='linked_offset':x['linked_chain'][0]['offset']+=1
     else:x['linked_chain'][0]['pdb_name']+='wrong'
     try:identify(img,q,parent)
     except ValueError:negative+=1
     else:raise ValueError('accepted wrong exact source/call/virtual identity')
 finally:frozen.load,frozen.mapped,inspect_module.mapped=old
 tot['failures']=len(rejected);return dict(summary=dict(tot),entries=entries,controls=dict(ctrl,exact_source_native=negative),unmatched=rejected,elapsed=time.monotonic()-t,shared_lock=locks,source_unit_observation=EVIDENCE_SHA,previous_services=previous,actual_eh=eh,individual_scope_controls=scope_results)
if __name__=='__main__':print(json.dumps(inspect(),allow_nan=False))
