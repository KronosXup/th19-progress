import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_ribbon_views_probe import histories
if __name__=='__main__':print(json.dumps(histories(sys.argv[1],int(sys.argv[2]))))
