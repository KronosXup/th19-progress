using u8 = unsigned char;
using u32 = unsigned;
extern "C" void *__cdecl clear_bytes(void *, int, unsigned);
struct Input {
    u32 raw, prev_raw, mask_a, mask_b, pressed, released;
    u32 count_a[32], count_b[32], low_repeat[32], count_c[32], low_held[32];
    u32 more[6], mask_ac, tail[3];

    __declspec(noinline) void update();
    __forceinline void count_keys();
};

__forceinline void Input::count_keys() {
    // Save raw before clearing repeat masks, as in the inlined frame loop.
    u32 bits = raw;
    mask_a = 0;
    mask_b = 0;
    mask_ac = 0;
    u32 bit = 1;
    for (int i = 0; i < 32; ++i, bits >>= 1, bit *= 2) {
        if (bits & 1) {
            count_a[i] += 1;
            count_b[i] += 1;
            count_c[i] += 1;
            if (count_a[i] >= 8) {
                mask_ac |= bit;
            }
            if (count_a[i] >= 0x1a) {
                mask_a |= bit;
                count_a[i] -= 8;
            }
            if (count_b[i] >= 0x1a) {
                mask_b |= bit;
                count_b[i] -= 0xc;
            }
        } else {
            count_a[i] = 0;
            count_b[i] = 0;
            count_c[i] = 0;
        }
    }
    pressed = (prev_raw ^ raw) & raw;
    released = ~raw & (prev_raw ^ raw);
}
void Input::update() { count_keys(); }
#include "pair.inl"
// 432CE0. Suppress input during the first eleven ticks of the pair countdown.
struct PairStep : Pair {
    __declspec(dllexport) __declspec(noinline) void submit_pair(unsigned a, unsigned b);
};
void PairStep::submit_pair(unsigned a, unsigned b) {
    if (wait > 10) {
        players[0].prev_raw = players[0].raw;
        players[0].raw = a;
        players[0].update();
        players[1].prev_raw = players[1].raw;
        players[1].raw = b;
        players[1].update();
    } else {
        clear_bytes(&players[0], 0, sizeof(Input));
        clear_bytes(&players[1], 0, sizeof(Input));
    }
    last = frame;
    ++frame;
}

void Pair::f_432990() {
    queues.f_432260();
    history.write = 0;
    wait = 0;
    status = 0;
    remote = 0;
    sequence = 0;
    b = 0;
    a = 0;
    player_fields[0] = 0;
    player_fields[1] = 0;
    state = 0;
    local = 0;
    history.frame[0] = -1;
    history.value[0] = 0;
    history.frame[1] = -1;
    history.value[1] = 0;
    history.frame[2] = -1;
    history.value[2] = 0;
    history.frame[3] = -1;
    history.value[3] = 0;
    history.frame[4] = -1;
    history.value[4] = 0;
    history.frame[5] = -1;
    history.value[5] = 0;
    history.frame[6] = -1;
    history.value[6] = 0;
    history.frame[7] = -1;
    history.value[7] = 0;

    pending = 0;
    frame = 0;
    clear_bytes(&players[0], 0, sizeof(Input));
    clear_bytes(&players[1], 0, sizeof(Input));
    remaining = 0;
    interval = 120;
    progress.frame = -1;
}
#include "consume.inl"

#include "locking.h"
#include "owner.inl"
#include "rng.h"
#include "stream.inl"
#include "events.h"
#include "events.inl"

#include "reward.inl"

#include "notices.inl"
#include "credits.inl"

#include "clock.h"
#include "screen_graphics.h"
#include "clock.inl"
#include "screen_shake.inl"
