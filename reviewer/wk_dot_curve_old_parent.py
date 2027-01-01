"""Unchanged previous five-slot actual parent driver, complete prior plan restored in the fixture."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_curve_history import legacy_main
sys.argv.insert(1,'wk_dot_shot_init_parent')
legacy_main()
