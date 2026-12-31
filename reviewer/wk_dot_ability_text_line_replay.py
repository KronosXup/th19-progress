import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_ability_text_line_probe import replay
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
