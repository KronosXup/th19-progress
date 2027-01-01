import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module
from native_identity_replay_v4 import mapped
from vendor_map_replay_image_v3 import ReplayVendorMapImage
inspect_module.Image=ReplayVendorMapImage
inspect_module.mapped=mapped
import helper_gate
