"""Run original current role auxiliary with the identical historical one-root plan."""
import sys,json
sys.path[:0]=['/judge','/libpy']
from wk_dot_default_late_history import run
if __name__=='__main__':print(json.dumps(run(sys.argv[1],'wk_dot_late_role_slots_aux')))
