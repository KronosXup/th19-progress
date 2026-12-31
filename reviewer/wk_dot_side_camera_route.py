import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_side_camera_probe import route
if __name__=='__main__':print(json.dumps(route(sys.argv[1],int(sys.argv[2]))))
