#include "select807.h"
namespace catalog807 {
void Local::f_412d90(int index) {
    OpaqueRecord *selected=cfg_catalog+index;
    current.marker=-1;
    cfg_selected=selected;
    current.counter=0;
    current.index=index;
}
__declspec(dllexport) void __stdcall f_430c00(int index) {
    OpaqueRecord *selected=cfg_catalog+index;
    cfg_global.marker=-1;
    cfg_selected=selected;
    cfg_global.counter=0;
    cfg_global.index=index;
}
}
