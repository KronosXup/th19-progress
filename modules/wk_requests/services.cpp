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
}

#include "arena807.h"
#include <new>
#include <typeinfo>
extern "C" { StorageLock memory_lock; }
// A bounded arena for the independent construction client. The owner supplies the
// starting slot, never a result object. A failed request must stop the probe.
struct Arena {
    unsigned char *begin;
    unsigned capacity;
    unsigned used;
    unsigned allocations;
};
extern "C" {
Arena factory_heap;
}
void *__cdecl operator new(unsigned n) {
    auto &a = factory_heap;
    unsigned bytes = (n + 15u) & ~15u;
    if (!a.begin || n > 0x100000 || a.used > a.capacity || bytes > a.capacity - a.used)
        __fastfail(8);
    void *out = a.begin + a.used;
    a.used += bytes;
    ++a.allocations;
    return out;
}
void __cdecl operator delete(void *ptr, unsigned) noexcept {
    if (ptr)
        __fastfail(8);
}
void __cdecl operator delete(void *ptr) noexcept {
    if (ptr)
        __fastfail(8);
}
extern "C" {
int __cdecl _purecall() {
    __fastfail(7);
    return -1;
}
void __cdecl __std_exception_copy(const __std_exception_data *, __std_exception_data *) { __fastfail(7); }
void __cdecl __std_exception_destroy(__std_exception_data *) { __fastfail(7); }
__declspec(noreturn) void __stdcall _CxxThrowException(void *, _ThrowInfo *) noexcept(false) {
    __fastfail(7);
}
}
#include <typeinfo>
type_info::~type_info() noexcept {}
