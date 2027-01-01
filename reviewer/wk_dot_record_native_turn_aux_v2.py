"""Unchanged historical movement replay with only the explicit native identity adapter."""
import sys
sys.path[:0]=['/judge','/libpy']
from wk_dot_record_native_history import legacy_main
sys.argv.insert(1,'wk_turn_probe')
legacy_main()
