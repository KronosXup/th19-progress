#include "checks.h"
#include "graphics.h"
extern "C" {
Graphics graphics;
Anm *animation;
int _fltused;
}

extern "C" {
float text_scale;
Notifications *notifications;
const Displacement displacement[10] = {{2, 0}, {-1, 2}, {0, 2},  {3, 1}, {-3, -1},
                                       {2, 3}, {-2, 2}, {0, -4}, {2, 0}, {2, 0}};
void __stdcall project_view(Transforms *, ViewRect *) { __fastfail(7); }
int __cdecl text_copy(char *dst, unsigned capacity, const char *source) {
    if (!dst || !capacity || !source)
        __fastfail(7);
    for (unsigned i = 0; i < capacity; i++) {
        char value = source[i];
        dst[i] = value;
        if (!value)
            return 0;
    }
    __fastfail(7);
    return 1;
}
}
void Notifications::submit(Message *) { __fastfail(7); }
extern "C" {
Lock stream_guard;

Rng rng1 = {0, 1, 0, 0x00ffff00, 0, 0}, rng4 = {0, 1, 0, 0x00ffff00, 0, 0};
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
// No exception runtime in this image. A request for unwinding must stop the CPU probe.
extern "C" __declspec(noreturn) void __cdecl __std_terminate() { __fastfail(7); }
extern "C" __declspec(noreturn) void __cdecl __CxxFrameHandler3() { __fastfail(7); }

extern "C" {
Global game_speed = {1.f};
float *speed_slots[] = {&game_speed.rate};
PauseState *pause_state;
int effect_stop;
FieldBounds field_bounds;
Size viewport_size;
}
extern "C" {
StorageLock allocation_guard;
Lock chain_lock;
SideRecord drop_sides[2];
Disposable *single_5d1a40, *single_5d1bdc, *single_5d1c18;
unsigned pause_display;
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
    if (!reg.first || !n || n > 4096 || reg.used > reg.capacity || size > reg.capacity - reg.used ||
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
#include "task768.h"
namespace task768 {
int Owner_A::service_4e0520() { __fastfail(7); return 0; }
int Owner_A::service_4e0f60() { __fastfail(7); return 0; }
int Owner_4e7860::service_4e79e0() { __fastfail(7); return 0; }
int Owner_B::service_4ec1e0() { __fastfail(7); return 0; }
int Owner_B::service_4ec550() { __fastfail(7); return 0; }
int Owner_B::service_4ec920() { __fastfail(7); return 0; }
int Owner_5129f0::service_512d20() { __fastfail(7); return 0; }
int Owner_519760::service_519a60() { __fastfail(7); return 0; }
int Owner_C::service_536a40() { __fastfail(7); return 0; }
int Owner_C::service_536d60() { __fastfail(7); return 0; }
int Owner_D::service_5398d0() { __fastfail(7); return 0; }
int Owner_D::service_53a1d0() { __fastfail(7); return 0; }
int Owner_E::service_546080() { __fastfail(7); return 0; }
int Owner_E::service_546320() { __fastfail(7); return 0; }
int Owner_F::service_552a30() { __fastfail(7); return 0; }
int Owner_F::service_553000() { __fastfail(7); return 0; }
int Owner_G::service_5537a0() { __fastfail(7); return 0; }
int Owner_G::service_5539c0() { __fastfail(7); return 0; }
int Owner_55aa60::service_55ac60() { __fastfail(7); return 0; }
}

// Compiler-generated range violation terminates the local experimental image.
extern "C" __declspec(noreturn) void __cdecl __report_rangecheckfailure() { __fastfail(8); }

struct ScreenSide;
extern "C" { ScreenSide *primary_screen_side; }

// Isolated client. Only the startup callback may be serviced by the observer.
extern "C" {
int __cdecl render_tick(void *) { __fastfail(7); return 0; }
int __cdecl render_begin(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_1(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_14(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_15(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_25(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_26(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_47(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_48(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_64(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_65(void *) { __fastfail(7); return 0; }
int __cdecl draw_pass_104(void *) { __fastfail(7); return 0; }
}

extern "C" void *__cdecl clear_bytes(void *dst, int value, unsigned count) {
    auto *bytes = static_cast<volatile unsigned char *>(dst);
    for (unsigned i = 0; i < count; ++i) {
        bytes[i] = static_cast<unsigned char>(value);
    }
    return dst;
}
struct Task;
#include "menu_lifecycle.h"
#include "panel_types.h"
Panel *Panel::close_a(unsigned) { __fastfail(7);return nullptr; }
Panel *Panel::close_b(unsigned) { __fastfail(7);return nullptr; }
int PanelA::step_a() { __fastfail(7);return -1; }
int PanelB::step_b() { __fastfail(7);return -1; }
extern "C" {
PanelB *panel_b;
void __cdecl panel_load_a() { __fastfail(7); }
void __cdecl panel_load_b() { __fastfail(7); }
struct ScheduleTag { ScheduleTag(){} };
void __stdcall schedule_panel(void (__cdecl *)(),ScheduleTag) { __fastfail(7); }
}
