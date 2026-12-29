#include "duals.h"
#include "checks.h"
extern "C" {
int _fltused;
Side sides[2];
Match *world;
__declspec(noreturn) void __cdecl out_of_range() { __fastfail(8); }
}
