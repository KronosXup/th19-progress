"""New exact narrow MAP interpretation only; original strict byte and native gates unchanged."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import inspect_bounds as frozen,inspect_module,inspect_native_bounds_v3 as direct
from gate133 import check,sha
from pathlib import Path
from vendor_map_settings_image_v6 import SettingsVendorMapImage,EVIDENCE_SHA
def inspect():
 plan=frozen.load('plan');receipt=frozen.load('vendor-map-settings-link-v6')
 check(plan.get('vendor_map_observation')==dict(version='vendor-map-settings-v6',evidence_sha256=EVIDENCE_SHA) and receipt['version']=='vendor-map-settings-v6' and receipt['plan_sha256']==sha(Path('/accept/plan.json').read_bytes()),'explicit independent narrow MAP and recipe binding')
 check(receipt['sdk_user32']=='f24b63f481aee97b0ad599c957dd72277b1bc44925b873dcebb2233586e37982' and receipt['sdk_kernel32']=='2bfc8d566e1ac333598cb39eaf61d6b4dec4ba9fe4fe8b2cd5f4da7189dd2618','exact actual SDK original stock import library identities')
 obs={}
 for m in 'AB':
  d=Path('/artifacts/trial'+m);img=SettingsVendorMapImage(d,'battle',m)
  check(img.vendor_map_observation is not None and receipt['stock_libraries']==img.vendor_map_observation['vendor_library_sha256'] and receipt['artifacts'][m]=={k:sha((d/k).read_bytes())for k in ('group.dll','group.map','group.pdb')},'bound actual artifacts and narrow COFF')
  obs[m]=img.vendor_map_observation
 old=(frozen.Image,inspect_module.Image,direct.Image)
 try:
  frozen.Image=inspect_module.Image=direct.Image=SettingsVendorMapImage
  result=direct.inspect()
 finally:frozen.Image,inspect_module.Image,direct.Image=old
 result['vendor_map_observation']=obs
 return result
if __name__=='__main__':print(json.dumps(inspect(),allow_nan=False))
