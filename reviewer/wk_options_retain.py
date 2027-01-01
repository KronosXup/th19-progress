"""Re-execute the preceding settings dependencies and preserve their complete semantic transcripts."""
import sys,json,hashlib
sys.path[:0]=['/judge','/libpy']
from wk_options_old_format import run as formats
from wk_options_old_history import run as tree
from wk_options_old_client import run as write
from wk_options_old_multibyte import replay
from wk_options_old_support import run as support

def test(seed,primary,oldtree,oldparent):
    data={'wk_owned_format_direct':formats(primary,384),
          'wk_format_multibyte':replay(primary,48),
          'wk_format_support':support(primary,256,128),
          'wk_format_history':tree(primary,oldtree,oldparent),
          'wk_format_client':write(primary,12)}
    assert all(not a['differences'] and not a['summary']['failures'] for a in data.values())
    n=sum(a['summary']['cases'] for a in data.values())
    calls=sum(a['summary']['invocations'] for a in data.values())
    return dict(summary=dict(roots=5,cases=n,invocations=calls,failures=0),data=data,differences={})
if __name__=='__main__':print(json.dumps(test(*sys.argv[1:])))
