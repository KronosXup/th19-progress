#include "timers.h"
#include "checks.h"
extern "C" {
int _fltused = 0;
Side sides[2];
__declspec(dllexport) bool connect_player(int index, Byte *player) {
    if (unsigned(index) >= 2)
        return false;
    sides[index].index = index;
    sides[index].player = player;
    return true;
}
}
