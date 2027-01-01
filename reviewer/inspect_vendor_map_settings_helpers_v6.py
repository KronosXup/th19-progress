import sys
sys.path[:0]=['/judge','/libpy']
import inspect_module
from native_identity_v3 import mapped
from vendor_map_settings_image_v6 import SettingsVendorMapImage
inspect_module.Image=SettingsVendorMapImage
inspect_module.mapped=mapped
import helper_gate
