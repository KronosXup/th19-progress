import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_fog_interpolation_probe import replay
if __name__=='__main__':print(json.dumps(replay(sys.argv[1],int(sys.argv[2]))))
