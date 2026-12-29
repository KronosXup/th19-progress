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
