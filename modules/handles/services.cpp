#include "handles.h"
#include "checks.h"
extern "C" {
Anm *animation;
int _fltused;
__declspec(dllexport) void bind_animation_manager(Anm *manager) { animation = manager; }
}
