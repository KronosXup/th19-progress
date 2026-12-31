"""Exact prior 1196 seven-native-root behavior with the original official seed."""
import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ran_draw_suite as previous
OLD='d7f33ec7c53f230a422a62ef2fa55bc2'
if __name__=='__main__':
 z=previous.run(OLD,*map(int,sys.argv[2:]));z['historical_seed']=OLD;print(json.dumps(z))
