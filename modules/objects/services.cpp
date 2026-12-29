#include "dispatch.h"
#include "checks.h"
extern "C" {
int _fltused;
const Matrix identity = {{{1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}}};
Anm *animation;
PanelOwner *panel_owner;
float speed_rate = 1.f;
float *speed_slots[] = {&speed_rate};
int __cdecl idle_action_3(Object *, int) { return 0; }
int __cdecl idle_action_4(Object *, int) { return 0; }
int __cdecl idle_action_5(Object *, int) { return 0; }
Action const actions[6] = {nullptr, f_4dbe90, f_4da890, idle_action_3, idle_action_4, idle_action_5};
__declspec(noreturn) void __cdecl unsupported_script() { __fastfail(8); }
}
