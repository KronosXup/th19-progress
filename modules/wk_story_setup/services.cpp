#include "duals.h"
#include "checks.h"
extern "C" {
int _fltused;
Side sides[2];
Match *world;
__declspec(noreturn) void __cdecl out_of_range() { __fastfail(8); }
}
extern "C" {
Timeline *timeline;
Combat *combat;
StoryProgress score;
int __cdecl copy_text(char *dst, unsigned capacity, const char *src) {
    if (dst && src && capacity) {
        for (unsigned i = 0; i < capacity; ++i) {
            char c = src[i];
            dst[i] = c;
            if (!c)
                return 0;
        }
    }
    __fastfail(7);
    return -1;
}
}

#include <typeinfo>
type_info::~type_info() noexcept {}
// The fixture owns the stage storage. Heap destruction is outside this test.
void __cdecl operator delete(void *, unsigned) noexcept { __fastfail(7); }
void __cdecl operator delete(void *) noexcept { __fastfail(7); }

extern "C" __declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
extern "C" __declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }
