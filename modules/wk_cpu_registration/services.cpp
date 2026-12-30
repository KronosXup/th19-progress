#include "duals.h"
#include "checks.h"
extern "C" {
int _fltused;
Side sides[2];
Match *world;
__declspec(noreturn) void __cdecl out_of_range() { __fastfail(8); }
}
extern "C" {
Timeline *timeline;
Combat *combat;
StoryProgress score;
int __cdecl copy_text(char *dst, unsigned capacity, const char *src) {
    if (dst && src && capacity) {
        for (unsigned i = 0; i < capacity; ++i) {
            char c = src[i];
            dst[i] = c;
            if (!c)
                return 0;
        }
    }
    __fastfail(7);
    return -1;
}
}

#include "cpu_types.h"
#include "arena.h"
extern "C" {
CPUInput control_slots[2];
CPUScreen *animation;
// Registered for the host. This probe does not run a CPU frame.
int __cdecl cpu_run(void *) { __fastfail(7); return 0; }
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
// No exception runtime in this image. A request for unwinding must stop the CPU probe.
extern "C" __declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
extern "C" __declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }

extern "C" {
StorageLock allocation_guard;
Lock chain_lock;
struct StorageRegistry {
    unsigned count;
    void *objects[32];
};
StorageRegistry ownership;
}
void __cdecl operator delete(void *ptr, unsigned) noexcept {
    if (ptr)
        __fastfail(8);
}
__declspec(noinline) void __cdecl operator delete(void *ptr) noexcept {
    if (!ptr)
        return;
    if (ownership.count > 32)
        __fastfail(8);
    for (unsigned i = 0; i < ownership.count; ++i) {
        if (ownership.objects[i] == ptr) {
            ownership.objects[i] = nullptr;
            return;
        }
    }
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

struct Manager;
struct LocalHeap {
    u8 *first;
    u32 capacity, used, count;
    unsigned sizes[32];
};
extern "C" {
Manager *chain_manager;
LocalHeap screen_heap;
void __cdecl release_sized(void *p, unsigned n) noexcept {
    for (unsigned j = 0; j < ownership.count && j < 32; ++j)
        if (p && ownership.objects[j] == p && screen_heap.sizes[j] == n) {
            ownership.objects[j] = nullptr;
            return;
        }
    __fastfail(8);
}
}
void *__cdecl operator new(unsigned n) {
    LocalHeap &reg = screen_heap;
    unsigned size = (n + 15u) & ~15u;
    if (!reg.first || !n || n > 0x36eecc || reg.used > reg.capacity || size > reg.capacity - reg.used ||
        ownership.count >= 32)
        __fastfail(8);
    u8 *result = reg.first + reg.used;
    reg.used += size;
    ++reg.count;
    reg.sizes[ownership.count] = n;
    ownership.objects[ownership.count++] = result;
    return result;
}

__declspec(noreturn) void __cdecl raise_error(int) { __fastfail(8); }

extern "C" {
void *__cdecl clear_bytes(void *dst, int value, unsigned count) {
    auto *p = static_cast<volatile unsigned char *>(dst);
    const unsigned fill = static_cast<unsigned char>(value) * 0x01010101u;
    while (count && (reinterpret_cast<unsigned>(p) & 3u)) {
        *p++ = static_cast<unsigned char>(value);
        --count;
    }
    while (count >= sizeof(unsigned)) {
        *reinterpret_cast<volatile unsigned *>(p) = fill;
        p += sizeof(unsigned);
        count -= sizeof(unsigned);
    }
    while (count--) *p++ = static_cast<unsigned char>(value);
    return dst;
}
}
