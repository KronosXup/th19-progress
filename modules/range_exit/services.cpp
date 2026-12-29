#include "duals.h"
#include "checks.h"
extern "C" {
int _fltused;
Side sides[2];
Match *world;
extern const char range_message[] = "invalid array<T, N> subscript";
__declspec(noreturn) void __cdecl range_failure(const char *) { __fastfail(8); }
}
extern "C" {
Timeline *timeline;
Combat *combat;
unsigned __int64 score;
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
