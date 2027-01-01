"""Actual parent factories plus an independent full native receiver traversal seed."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import load,check
import wk_dot_late_role_slots as slots,wk_dot_maincast_parents_factory as main,wk_dot_roles_aun_factory as aun,wk_dot_maincast_zanmu_factory as zan
def run(seed):
 p=load('plan');roots=set(p['procedures']);z=slots.run(seed+'|alternate-actual-parent')
 if roots&{'0x53bc20','0x53bc40','0x53d120','0x53d140'}:f=main.evaluate(seed+'|true-native-main-roles');n=144
 elif '0x53f140'in roots:f=aun.evaluate(seed+'|true-native-aun');n=72
 else:f=zan.evaluate(seed+'|true-native-zanmu');n=72
 check(f['executions']==n and f['modes']['R']==f['modes']['A']==f['modes']['B'],'actual concrete original and compiled parent factories');z['factory']=f
 return z
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
