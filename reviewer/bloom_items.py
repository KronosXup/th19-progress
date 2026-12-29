"""Full combined test set. No selected root can be omitted or assigned to two drivers."""
import sys
sys.path[:0]=['/judge','/libpy']
from bare import *
import credit_probe,paired_effects,spawn_check,feedback_probe
import tween_probe,template_pooled,phase_probe,extra_children
import reaction_probe,fallback_probe
import beam_probe,drops_probe,pickup_lists,pickup_effects
def run(seed,n):
    plan=load('plan')
    # These partitions are the previously declared public interfaces, never filtered by score.
    operands=('0x404320','0x404990','0x4049a0','0x4049c0','0x404ae0','0x4c1400','0x4c14c0',
      '0x4c1600','0x4c1760','0x4c1c20','0x4d0b30','0x50f1d0','0x521c60','0x549fb0')
    workers=[
        ('operands',lambda:credit_probe.exercise(seed,n,operands)),
        ('storage',lambda:paired_effects.test(seed,n)),
        ('construction',lambda:spawn_check.test(seed,n)),
        ('queue',lambda:feedback_probe.check_direct(seed,n)),
        ('interpolation',lambda:tween_probe.run(seed,n,('0x402bf0', '0x402c00', '0x402c10', '0x402c20', '0x402c30', '0x402dd0', '0x403000', '0x403250', '0x403410', '0x4037e0', '0x403b40', '0x403b70', '0x403c80', '0x403d00', '0x4bc9a0', '0x4d5e10'))),
        ('initialize',lambda:template_pooled.test(seed,n)),
        ('ownership',lambda:phase_probe.test(seed,n)),
        ('child_objects',lambda:extra_children.extra_test(seed,n)),
        ('interrupt',lambda:reaction_probe.run_group(seed,n)),
        ('fallback',lambda:fallback_probe.run_handles(seed,n)),
        ('beam',lambda:beam_probe.test(seed,n)),
        ('drops',lambda:drops_probe.run(seed,n)),
        ('pickup_lists',lambda:pickup_lists.run(seed,n)),
        ('pickup_effects',lambda:pickup_effects.run(seed,n))]
    controls={};tests={};errors={};summaries={}
    for name,measure in workers:
        x=measure()
        check(not set(x['observations'])&set(tests),'duplicate')
        check(x['summary']['invocations']==3*sum(q['cases']for q in x['observations'].values()),'wrong invocation count')
        tests.update(x['observations']);errors.update(x['differences']);summaries[name]=x['summary']
        controls[name]=x.get('os',x.get('original_os',{}))
    check(set(tests)==set(['0x402bf0', '0x402c00', '0x402c10', '0x402c20', '0x402c30', '0x402dd0', '0x403000', '0x403250', '0x403410', '0x4037e0', '0x403b40', '0x403b70', '0x403c80', '0x403d00', '0x403d90', '0x403f70', '0x403fa0', '0x404230', '0x404320', '0x404990', '0x4049a0', '0x4049c0', '0x404ae0', '0x404cf0', '0x405530', '0x405560', '0x40b7e0', '0x40b810', '0x40b840', '0x40f840', '0x40f860', '0x40f870', '0x40f880', '0x40f900', '0x40f920', '0x40f990', '0x40f9b0', '0x40f9d0', '0x4bc9a0', '0x4bd4b0', '0x4c1400', '0x4c14c0', '0x4c1600', '0x4c1760', '0x4c1b10', '0x4c1c20', '0x4cac70', '0x4caca0', '0x4cb1e0', '0x4cb260', '0x4cb280', '0x4cb500', '0x4cb7a0', '0x4cb830', '0x4cb960', '0x4cbd70', '0x4cbe00', '0x4cbea0', '0x4cbf30', '0x4cc980', '0x4cca30', '0x4ccaf0', '0x4ccc10', '0x4cccc0', '0x4ccd60', '0x4cce00', '0x4cd7b0', '0x4d0770', '0x4d09b0', '0x4d0b30', '0x4d5e10', '0x4d7440', '0x4d74a0', '0x4d9880', '0x4da890', '0x4da930', '0x4daaf0', '0x4dafd0', '0x4dbe90', '0x4dc010', '0x4dc510', '0x505da0', '0x50c6d0', '0x50f1d0', '0x5208e0', '0x520960', '0x520a60', '0x520ad0', '0x520b00', '0x521b70', '0x521c60', '0x528f90', '0x529070', '0x52b490', '0x52dff0', '0x549fb0']) and len(tests)==96,'incomplete combined scope')
    for h,q in tests.items():
        check(q['cases']==n,'incomplete batch')
        check(bool(q.get('failures'))==(h in errors),'unreported mismatch')
    return dict(summary=dict(cases=n*len(tests),roots=len(tests),invocations=n*len(tests)*3,failures=sum(q.get('failures',0)for q in tests.values())),
        observations=tests,differences=errors,parts=summaries,services=controls)
if __name__=='__main__':print(json.dumps(run(sys.argv[1],int(sys.argv[2]))))
