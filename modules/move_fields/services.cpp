#include "state.h"
#include "checks.h"
extern "C" {
int _fltused;
Scene *scene;
__declspec(dllexport) void bind_scene(Scene *owner) { scene = owner; }
}
