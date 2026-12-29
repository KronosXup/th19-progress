#include "state.h"
#include "checks.h"
extern "C" {
int _fltused;
const Matrix identity = {{{1, 0, 0, 0}, {0, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 1}}};
__declspec(dllexport) const Record *template_at(const Scripts *records, unsigned index) {
    return records->originals + index;
}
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
extern "C" {
__declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
__declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }
}

#include "locking.h"
extern "C" {
Lock allocation_guard;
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
// A release is valid exactly once, while holding the allocation guard.
// The reviewer supplies at most two live tokens. No host allocator is used.
extern "C" {
struct LiveSet {
    void *first;
    void *second;
    unsigned used;
} live_set;
__declspec(noinline) void __cdecl release(void *p) noexcept {
    if (!p || allocation_guard.depth <= 0)
        __fastfail(8);
    if (live_set.first == p)
        live_set.first = nullptr;
    else if (live_set.second == p)
        live_set.second = nullptr;
    else
        __fastfail(8);
    ++live_set.used;
}
__declspec(noinline) void __cdecl release_record(void *p) noexcept { release(p); }
}
