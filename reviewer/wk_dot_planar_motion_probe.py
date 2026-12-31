import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_vector_measures_probe import direct as run
ROOTS=[4224208, 4251120]
def direct(seed,n):return run(seed,n,ROOTS)
if __name__=='__main__':print(json.dumps(direct(sys.argv[1],int(sys.argv[2]))))
