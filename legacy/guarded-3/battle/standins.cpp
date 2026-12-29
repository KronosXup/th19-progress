// No entry point. OS-facing services outside the arena still require a host.
#include "chain.h"
extern "C" {
int _fltused = 0;
Manager* chain_manager;
Lock chain_lock;
StorageLock memory_lock;
u8 lock_depth, synchronize;
// x86 Win32 thread token and a private interlocked lock word. This is local to
// these images and is not intended for interchange with a native SRWLOCK.
unsigned long __readfsdword(unsigned long);
long _InterlockedCompareExchange(long volatile*, long, long);
long _InterlockedExchange(long volatile*, long);
int __cdecl enter(Lock* lock) noexcept {
    const unsigned id = __readfsdword(0x24);
    const long key = id ? static_cast<long>(id) : -1;
    volatile long* word = reinterpret_cast<volatile long*>(&lock->state[2]);
    for (;;) {
        const long before = _InterlockedCompareExchange(word, key, 0);
        if (!before) {
            lock->state[10] = id;
            lock->depth = 1;
            return 0;
        }
        if (before == key) {
            if (lock->state[0] != 1 && !(lock->state[0] & 0x100)) return 3;
            if (lock->depth == 0x7fffffff) return 3;
            ++lock->depth;
            return 0;
        }
    }
}
int __cdecl leave(Lock* lock) noexcept {
    if (lock->depth <= 0) return 3;
    if (--lock->depth == 0) {
        lock->state[10] = ~0u;
        _InterlockedExchange(reinterpret_cast<volatile long*>(&lock->state[2]),0);
    }
    return 0;
}
__declspec(noreturn) void __cdecl raise_error(int) {
    for (;;) {
    }
}
// The cookie and complement come directly from the unmodified Microsoft CRT source.
// The isolated image has no process exception handler. A compiler failure always stops it.
__declspec(noreturn) void __fastfail(unsigned);
extern unsigned __security_cookie;
void __fastcall __security_check_cookie(unsigned cookie) {
    if (cookie != __security_cookie) __fastfail(2);
}
int __CxxFrameHandler3() {
    return 0;
}
__declspec(noreturn) void __std_terminate() {
    for (;;) {
    }
}
}
// Single-threaded storage for this standalone test module. There is no CRT heap
// in a /NODEFAULTLIB image. A first-fit span can be returned and reused; distinct
// live allocations never alias. This is not a replacement for the production CRT.
namespace scratch_heap {
constexpr unsigned stride = 16;
constexpr unsigned slots = 32768;
alignas(stride) unsigned char data[slots * stride];
unsigned short span[slots];
constexpr unsigned short interior = 0xffff;
void* acquire(unsigned bytes) {
    if (bytes > sizeof(data)) return nullptr;
    const unsigned needed = bytes ? (bytes + stride - 1) / stride : 1;
    unsigned vacant = 0;
    for (unsigned i = 0; i < slots; ++i) {
        if (span[i]) {
            vacant = 0;
            if (span[i] != interior) i += span[i]-1;
        } else if (++vacant == needed) {
            const unsigned start = i+1-needed;
            span[start] = static_cast<unsigned short>(needed);
            for (unsigned n = 1; n < needed; ++n) span[start+n] = interior;
            return data + start*stride;
        }
    }
    return nullptr;
}
void release(void* p) noexcept {
    if (!p) return;
    const auto offset = reinterpret_cast<unsigned>(p) - reinterpret_cast<unsigned>(data);
    if (offset >= sizeof(data) || (offset % stride)) return;
    const unsigned start = offset / stride;
    const unsigned length = span[start];
    if (!length || length == interior || length > slots-start) return;
    for (unsigned i = 0; i < length; ++i) span[start+i] = 0;
}
}
void* __cdecl operator new(unsigned n) {
    if (void* p = scratch_heap::acquire(n)) return p;
    throw std::bad_alloc();
}
#include <typeinfo>
type_info::~type_info() noexcept {}
void __cdecl operator delete(void* p, unsigned) noexcept { scratch_heap::release(p); }
void __cdecl operator delete(void* p) noexcept { scratch_heap::release(p); }
extern "C" int __cdecl _purecall() {
    return 0;
}
extern "C" void __cdecl __std_exception_copy(const __std_exception_data*, __std_exception_data*) {}
extern "C" void __cdecl __std_exception_destroy(__std_exception_data*) {}
extern "C" __declspec(noreturn) void __stdcall _CxxThrowException(void*,
                                                                  _ThrowInfo*) noexcept(false) {
    for (;;) {
    }
}

extern "C" {
Service service;
}



extern "C" {
Lock timer_lock;
long long counter_frequency;
unsigned long long counter_start;
double time_base;

}

#if __has_include("input_linkage.inl")
#include "input_linkage.inl"
#endif
