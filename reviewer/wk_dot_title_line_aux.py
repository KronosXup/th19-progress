import sys,json
sys.path[:0]=['/judge','/libpy']
from bare import check
from wk_dot_title_line_direct import run
from wk_dot_title_line_parent import proof
if __name__=='__main__':
 z=run(sys.argv[1]+'|second-line-seed',1024);a=proof(sys.argv[1]+'|independent-real-title-window',192)
 check(not a['failed']and len(set(a['hashes'].values()))==1,'actual original parse-window and candidate real caller component behavior')
 z['original_parse_window']=a
 print(json.dumps(z))
