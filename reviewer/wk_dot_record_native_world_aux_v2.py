"""Unchanged historical record and vector replay, synthetic offline test records only."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_record_native_history import legacy_main
sys.argv.insert(1,'wk_dualrng_probe')
legacy_main()
