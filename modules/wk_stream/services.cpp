#include "state.h"
#include "checks.h"
extern "C" {
int _fltused;
const Pair zero_pair = {};
World *world;
Scene *scene;
CounterTable *counter_table;
int round_number;
__declspec(noreturn) void __cdecl out_of_range() { __fastfail(8); }
}

extern "C" { extern const float serializer_zero_float=0.f; extern const double serializer_zero_double=0.; }
