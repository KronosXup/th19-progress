import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_gauge_record_direct import run
if __name__=='__main__':print(json.dumps(run(sys.argv[1]+'|independent-queue-domain',768,64)))
