#include "arena.h"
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

extern "C" {
int level_index, mode_index, bonus_index;
StorageLock allocation_guard;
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
struct EffectHeap {
    unsigned char *begin;
    unsigned capacity;
    unsigned used;
    unsigned allocations;
};
extern "C" {
EffectHeap factory_heap;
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
    if (!ptr)
        return;
    if (release_ticket.allocation != ptr || release_ticket.released)
        __fastfail(8);
    release_ticket.allocation = nullptr;
    ++release_ticket.released;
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

extern "C" __declspec(dllexport) __declspec(noinline) void *__cdecl pool_clear_memory(void *dst,int value,unsigned n) {
    auto *p=static_cast<volatile unsigned char *>(dst);
    for (unsigned i=0;i<n;++i) p[i]=static_cast<unsigned char>(value);
    return dst;
}
