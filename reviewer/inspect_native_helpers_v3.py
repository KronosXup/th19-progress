"""Read actual helper observations with the immutable original helper gate."""
import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module
from native_identity_v3 import mapped
inspect_module.mapped=mapped
import helper_gate
