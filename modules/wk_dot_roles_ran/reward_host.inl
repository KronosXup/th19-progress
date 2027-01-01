#include "draw.h"
extern "C" {
Scene *scene;
DropSide drop_sides[2];
}
// Only the real exhausted-list path is supported in this module.
// Active allocation paths must stop instead of returning a guessed object.
void *RewardPool::issue(int kind, const Vec *, int, float, float, int, int, int) {
    if (kind > 20)
        return nullptr;
    ++requests;
    if (kind == 2) {
        if (next_regular)
            __fastfail(8);
        return nullptr;
    }
    if (kind < 9 || kind > 14 || next_special)
        __fastfail(8);
    return nullptr;
}
