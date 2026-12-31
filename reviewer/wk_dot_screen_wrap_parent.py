import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_screen_wrap_probe import capture
if __name__=='__main__':print(json.dumps(capture(sys.argv[1],int(sys.argv[2]),False)))
