#include "state.h"
#include "checks.h"
extern "C" {
int _fltused;
const Matrix identity = {{{1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}}};
__declspec(dllexport) const Record *template_at(const Scripts *records, unsigned index) {
    return records->originals + index;
}
}
extern "C" {
void *__cdecl clear_bytes(void *dst, int value, unsigned count) {
    auto *bytes = static_cast<volatile unsigned char *>(dst);
    for (unsigned i = 0; i < count; ++i) {
        bytes[i] = static_cast<unsigned char>(value);
    }
    return dst;
}
}
extern "C" {
__declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
__declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }
}
