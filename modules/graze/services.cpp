#include "vars.h"
#include "rng.h"
#include "checks.h"
struct Lock {
    unsigned state[11];
    int depth;
};
extern "C" {
Lock stream_guard;
int _fltused;
Rng rng1 = {0, 1, 0, 0x00ffff00, 0, 0}, rng4 = {0, 1, 0, 0x00ffff00, 0, 0};
const Matrix identity = {{{1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}}};
Manager *animation;
View view;
// x86 Win32 thread token and a private interlocked lock word. This is local to
// these images and is not intended for interchange with a native SRWLOCK.
unsigned long __readfsdword(unsigned long);
long _InterlockedCompareExchange(long volatile *, long, long);
long _InterlockedExchange(long volatile *, long);
int __cdecl enter(Lock *lock) noexcept {
    const unsigned id = __readfsdword(0x24);
    const long key = id ? static_cast<long>(id) : -1;
    volatile long *word = reinterpret_cast<volatile long *>(&lock->state[2]);
    for (;;) {
        const long before = _InterlockedCompareExchange(word, key, 0);
        if (!before) {
            lock->state[10] = id;
            lock->depth = 1;
            return 0;
        }
        if (before == key) {
            if (lock->state[0] != 1 && !(lock->state[0] & 0x100))
                return 3;
            if (lock->depth == 0x7fffffff)
                return 3;
            ++lock->depth;
            return 0;
        }
    }
}
int __cdecl leave(Lock *lock) noexcept {
    if (lock->depth <= 0)
        return 3;
    if (--lock->depth == 0) {
        lock->state[10] = ~0u;
        _InterlockedExchange(reinterpret_cast<volatile long *>(&lock->state[2]), 0);
    }
    return 0;
}
__declspec(noreturn) void __cdecl raise_error(int) { __fastfail(8); }
}
// No exception runtime in this image. A request for unwinding must stop the CPU probe.
extern "C" __declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
extern "C" __declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }
#include "reward_host.inl"
#include "queue.inl"
extern "C" {
Global game_speed = {1.f};
float *speed_slots[] = {&game_speed.rate};
PauseState *pause_state;
}

extern "C" {
Lock allocation_guard;
}
extern "C" {
void *__cdecl clear_bytes(void *dst, int value, unsigned count) {
    auto *bytes = static_cast<volatile unsigned char *>(dst);
    for (unsigned i = 0; i < count; ++i) {
        bytes[i] = static_cast<unsigned char>(value);
    }
    return dst;
}
}
// A single allocation supplied by a private test arena, with ownership checks.
// Out-of-space and invalid free are unsupported and must stop the test image.
extern "C" {
struct Arena {
    unsigned char *base;
    u32 capacity, used;
};
Arena arena;
void *__cdecl reserve(u32 n) noexcept {
    if (!arena.base || arena.used || !n || n > arena.capacity)
        __fastfail(8);
    arena.used = n;
    return arena.base;
}
void __cdecl release(void *p) noexcept {
    if (!arena.used || arena.base != p)
        __fastfail(8);
    arena.used = 0;
}
}

extern "C" {
Lock creation_guard;
float magnification;
int view_offsets[4];
}
