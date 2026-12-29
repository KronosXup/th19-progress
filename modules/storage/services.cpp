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
