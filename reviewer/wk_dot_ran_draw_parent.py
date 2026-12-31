import sys,json
sys.path[:0]=['/judge','/libpy']
import wk_dot_ran_draw_probe as actual
if __name__=='__main__':print(json.dumps(actual.run(sys.argv[1],int(sys.argv[2]),True)))
