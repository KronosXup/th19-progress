#include "checks.h"
#include "env.h"
extern "C" {
StorageLock allocation_guard;
int _fltused;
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

extern "C" void __cdecl free_frame(void *p) noexcept {
    if (!p)
        __fastfail(8);
}

#include "checks.h"
#include "handles.h"
extern "C" {
Anm *animation;

__declspec(dllexport) void bind_animation_manager(Anm *manager) { animation = manager; }
}

#include "motion.h"
float motion_scale = 1.f;
int spawn_group_number, spawn_rank_limit;
const char disable_ghost[] = "GhostPureOrinDisable";
#include "controller.inl"
#include "external.inl"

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
    while (count--)
        *p++ = static_cast<unsigned char>(value);
    return dst;
}
}

// The caller supplies the bottom heap and missing-section log services.
void *__cdecl operator new(unsigned) {
    __fastfail(8);
    return nullptr;
}
void __cdecl operator delete(void *p) noexcept {
    if (p)
        free_frame(p);
}
void __cdecl operator delete(void *p, unsigned) noexcept {
    if (p)
        free_frame(p);
}
// The release build has no log sink.
extern "C" void __cdecl report_missing(const char8_t *, ...) {}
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

extern "C" {Side arrival_sides[2]; int script_globals[4];}

extern "C" __declspec(noreturn) void __cdecl actor_index_error(){__fastfail(8);}
