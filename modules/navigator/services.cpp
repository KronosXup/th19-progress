#include "actors.h"
#include "checks.h"
extern "C" {
int _fltused;
Side sides[2];
Scene *scene;
int viewport[2], round_number;
__declspec(dllexport) void bind_match(Scene *current, int width, int height, int round) {
    scene = current;
    viewport[0] = width;
    viewport[1] = height;
    round_number = round;
}
}

extern "C" {
double __cdecl runtime_abs(double value) {
    struct Words {
        unsigned low, high;
    };
    auto data = __builtin_bit_cast(Words, value);
    data.high &= 0x7fffffff;
    return __builtin_bit_cast(double, data);
}
void __cdecl release_storage(void *, unsigned) { __fastfail(7); }
__declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
__declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }
}
