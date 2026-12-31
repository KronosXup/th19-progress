import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_ability_text_line_probe import direct
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
