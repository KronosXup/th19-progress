#include "scene.h"
#include "checks.h"
extern "C" {
Anm *animation;
Scene *scene;
Notice notice;
// Explicit unsupported exception boundary. A valid queue request cannot reach this edge.
__declspec(noreturn) void __cdecl reject_index() { __fastfail(8); }
__declspec(dllexport) void set_scene(Anm *pool, Scene *current) {
    animation = pool;
    scene = current;
}
}
extern "C" const NoticeDescriptor notice_descriptors[90] = {
    0,   0,   5,   5,   100, 100, 100, 50,  50,  50,  100, 100, 10,  10,  100, 50,  50,  50,
    100, 0,   0,   0,   20,  20,  20,  50,  50,  50,  100, 20,  20,  20,  90,  50,  100, 100,
    0,   100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 0,   0,   0,   0,
    0,   100, 0,   100, 100, 100, 100, 100, 100, 100, 100, 5,   5,   100, 100, 5,   100, 100,
    0,   0,   0,   100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 0,   0,
};

struct Selector;
struct Options;
struct ChoiceSource {
    Options *watch;
};
extern "C" {
Selector *selector;
ChoiceSource options;
}
// MSVC requires this data symbol when a freestanding integer-only module is linked
// with the separate floating point comparison client. No game source references it.
extern "C" {
int _fltused;
}
