import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module
from native_identity_v3 import mapped
from vendor_map_format22000_image_v5 import FormatVendorMapImage
inspect_module.Image=FormatVendorMapImage
inspect_module.mapped=mapped
import helper_gate
