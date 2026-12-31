"""Replay sealed driver with native identity selection for mixed cohort."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_native_laser_delete_v2_parent as old
import bare,inspect_module,native_identity_v3 as ni
bare.mapped=inspect_module.mapped=ni.mapped
if __name__=='__main__':
 result=old.run(sys.argv[1],int(sys.argv[2]))
 if 'parent'=='slot':
  result['hashes']={m:__import__('hashlib').sha256(''.join(result['observations'][h]['hashes'][m]for h in sorted(result['observations'])).encode()).hexdigest()for m in 'RAB'}
  result['expected']=result['hashes']['R']
 print(json.dumps(result))
