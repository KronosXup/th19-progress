#include "checks.h"
extern "C" {
void *__cdecl clear_bytes(void *dst, int value, unsigned count) {
    auto *bytes = static_cast<volatile unsigned char *>(dst);
    for (unsigned i = 0; i < count; ++i) {
        bytes[i] = static_cast<unsigned char>(value);
    }
    return dst;
}
}

#include "locking.h"
extern "C" {
Lock pair_lock, task_lock;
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
}
__declspec(noreturn) void __cdecl raise_error(int) { __fastfail(8); }
// No exception runtime in this image. A request for unwinding must stop the CPU probe.
extern "C" __declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
extern "C" __declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }

// The evaluator must handle each external edge explicitly.
int __cdecl unavailable() {
    __fastfail(7);
    return -1;
}
extern "C" {
void __stdcall capture_event(unsigned, const void *) { __fastfail(7); }
void *__stdcall reserve_frame(unsigned) {
    __fastfail(7);
    return nullptr;
}
}

#include "bindings.h"
// Gamepad, second gamepad, and three distinct keyboard layouts.
extern "C" { InputBinding default_bindings[5]={
 {{0,1,2,3,4,-1,-1,-1,-1}},
 {{0,1,2,5,10,-1,-1,-1,-1}},
 {{90,88,67,16,27,38,40,37,39}},
 {{90,88,67,16,27,71,66,86,78}},
 {{40,39,38,37,27,101,98,97,99}}
}; }
