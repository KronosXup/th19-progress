"""Replay every original auxiliary driver without editing its code, against the expanded genuine PDB map."""
import sys,json,contextlib,runpy,io
sys.path[:0]=['/judge','/libpy']
import native_identity,inspect_module,bare
inspect_module.mapped=native_identity.mapped;bare.mapped=native_identity.mapped
import wk_spawn_clock_probe as prior_fixture
import wk_spawn_clock_probe_native as actual_fixture
prior_fixture.setup=actual_fixture.setup
CASES={'wk_spawn_clock_history':[48],'wk_script_frame_history':[48],'wk_dot_drop_area_probe':[192],'wk_dot_drop_area_replay':[80],'wk_dot_spawn_operand_packet':[288],'wk_dot_spawn_operand_invalid':[64],'wk_dot_writable_bank_virtual':[240]}
def run(seed):
    out={};old=sys.argv.copy()
    try:
        for g,args in CASES.items():
            sys.argv=[g+'.py',seed,*map(str,args)];b=io.StringIO()
            with contextlib.redirect_stdout(b):runpy.run_module(g,run_name='__main__')
            value=json.loads(b.getvalue())
            assert not value['differences'] and not value['summary']['failures'],g
            out[g]=value
    finally:sys.argv=old
    return dict(summary={k:sum(v['summary'][k]for v in out.values())for k in ('roots','cases','invocations','failures')},differences={},details=out)
if __name__=='__main__':print(json.dumps(run(sys.argv[1])))
