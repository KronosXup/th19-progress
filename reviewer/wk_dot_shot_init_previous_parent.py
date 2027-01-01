"""Actual prior immutable parent driver and original directory restored in memory only."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_shot_init_history import legacy_main
sys.argv.insert(1,'wk_dot_referenced_shots_parent')
legacy_main()
