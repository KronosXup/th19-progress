"""Exact previously sealed 42E620 native receiver tests on the same later natural source."""
import sys,copy,contextlib,importlib
sys.path[:0]=['/judge','/libpy']
import bare
from bare import check
raw_load=bare.load
NEW={'0x409910','0x415a30'}
def historical_plan(formal):
 old=copy.deepcopy(formal)
 for h in NEW:old['procedures'].pop(h);old['native_entries'].pop(h);old['original_interval_witnesses'].pop(h)
 for h in ('0x5a8b20','0x4e78e0','0x4e7870','0x416f10','0x416f60'):old['anchors'].pop(h)
 check(set(old['procedures'])=={'0x42e620'},'actual original previous one-root plan')
 return old
@contextlib.contextmanager
def historical():
 for n in ('wk_dot_late_role_slots','wk_dot_late_role_slots_aux'):importlib.import_module(n)
 prior=historical_plan(raw_load('plan'))
 def old_load(k):return copy.deepcopy(prior)if k=='plan'else raw_load(k)
 changes=[]
 for m in tuple(sys.modules.values()):
  if m is None or not str(getattr(m,'__file__','')).startswith('/judge/'):continue
  if getattr(m,'load',None)is raw_load:changes.append(m);m.load=old_load
 try:yield
 finally:
  for m in reversed(changes):m.load=raw_load
def run(seed,name):
 with historical():return sys.modules[name].run(seed)
