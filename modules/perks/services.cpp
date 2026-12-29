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

struct Anm;
struct ReleaseTicket {
    void *allocation;
    unsigned bytes;
    unsigned released;
};
extern "C" {
Anm *animation;
ReleaseTicket release_ticket;
__declspec(dllexport) void __cdecl release_sized(void *ptr, unsigned bytes) noexcept {
    if (!ptr || ptr != release_ticket.allocation || bytes != release_ticket.bytes ||
        release_ticket.released)
        __fastfail(8);
    release_ticket.allocation = nullptr;
    ++release_ticket.released;
}
}
