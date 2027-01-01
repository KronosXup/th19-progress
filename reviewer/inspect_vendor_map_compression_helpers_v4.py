import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module
from native_identity_v3 import mapped
from vendor_map_compression_image_v4 import CompressionVendorMapImage
inspect_module.Image=CompressionVendorMapImage
inspect_module.mapped=mapped
import helper_gate
