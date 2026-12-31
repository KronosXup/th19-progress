import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_native_card_base_probe import report
if __name__=='__main__':print(json.dumps(report(sys.argv[1],int(sys.argv[2]))))
