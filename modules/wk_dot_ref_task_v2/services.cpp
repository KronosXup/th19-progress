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

extern "C" SecondaryResources *secondary_resources;
extern "C" {
SecondaryResources *secondary_resources;
}
namespace scalar_math {
struct Bits {
    unsigned lo, hi;
};
inline Bits bits(double a) { return __builtin_bit_cast(Bits, a); }
inline double value(Bits b) { return __builtin_bit_cast(double, b); }
constexpr double pi = 3.1415926535897932384626433832795;
constexpr double halfPi = pi / 2;
constexpr double quarterPi = pi / 4;

// floor((2/pi) * 2^1152), low limb first. Generated independently by tools/constants.py.
static const unsigned short reciprocal[72] = {
    0x5d08, 0x1f8d, 0x5fb1, 0x6bfb, 0x92ea, 0x8a52, 0x39f7, 0x3d07, 0xf17b, 0xebe5, 0xbac7, 0x7527,
    0xea2d, 0x9e5f, 0x3f66, 0x4f46, 0x09b7, 0x27cb, 0x7ecf, 0x6d36, 0x6d1f, 0x5a0a, 0x118b, 0xef2f,
    0x980f, 0xde05, 0x97ff, 0x1ff8, 0x283b, 0xbdf9, 0x5f8b, 0x9c84, 0x39f4, 0x8353, 0xd639, 0x3991,
    0x7e41, 0xb45f, 0x7026, 0xe99c, 0x4484, 0x2ebb, 0x35f5, 0xe882, 0xa73e, 0xb129, 0xeb1c, 0xfe1d,
    0x921c, 0x09d1, 0x2eea, 0x0649, 0xd2e0, 0x424d, 0x6e3a, 0xb724, 0xc561, 0xdebb, 0x63ab, 0xfe51,
    0x9041, 0x3c43, 0x9599, 0xdb62, 0xddc0, 0xf534, 0x57d1, 0xfc27, 0x1529, 0x4e44, 0x836e, 0xa2f9,
};

struct Reduced {
    int quadrant;
    double remainder;
};

// Pay the fixed-point reduction cost only for large arguments. Keep the low two integral
// bits and enough fractional bits after the binary point to avoid subtracting close doubles.
static Reduced large_angle(double x) {
    Bits b = bits(x);
    const int exponent = int(b.hi >> 20) - 1023;
    const unsigned m[4] = {b.lo & 65535, b.lo >> 16, b.hi & 65535, 16 | ((b.hi >> 16) & 15)};
    unsigned short product[76];
    for (auto &v : product)
        static_cast<volatile unsigned short &>(v) = 0;
    for (int j = 0; j < 4; ++j) {
        unsigned carry = 0;
        for (int i = 0; i < 72; ++i) {
            unsigned part = reciprocal[i] * m[j] + product[i + j] + carry;
            product[i + j] = static_cast<unsigned short>(part);
            carry = part >> 16;
        }
        product[72 + j] = static_cast<unsigned short>(carry);
    }
    const int point = 1152 + 52 - exponent;
    const int word = point >> 4, shift = point & 15;
    const unsigned cursor = product[word] | (unsigned(product[word + 1]) << 16);
    const int whole = (cursor >> shift) & 3;
    const int up = (product[(point - 1) >> 4] >> ((point - 1) & 15)) & 1;
    double fraction = 0;
    // Complementing before conversion gives good relative accuracy near a full quadrant.
    for (int i = word - 10; i <= word; ++i) {
        unsigned digit = product[i];
        if (up)
            digit ^= 65535u;
        if (i == word)
            digit &= (1u << shift) - 1;
        fraction = fraction / 65536.0 + int(digit);
    }
    fraction /= int(1u << shift);
    return {(whole + up) & 3, (up ? -fraction : fraction) * halfPi};
}

static Reduced reduce(double x) {
    if (x <= quarterPi)
        return {0, x};
    if (x >= 262144.)
        return large_angle(x);
    const int n = static_cast<int>(x * (2.0 / pi) + 0.5);
    const double r =
        (((x - n * 1.5707963109016418) - n * 1.5893252935939017e-08) - n * 1.8375890629155006e-15) -
        n * 1.1644211747377496e-22;
    return {n & 3, r};
}

// On [-pi/4, pi/4] the two power series converge rapidly. All five wrappers return
// double; the caller, not the support routine, rounds the result to binary32.
static double sine_small(double x) {
    const double z = -x * x;
    double v = 1.;
    for (int i = 21; i >= 3; i -= 2)
        v = 1. + v * z / (i * (i - 1));
    return x * v;
}
static double cosine_small(double x) {
    const double z = -x * x;
    double v = 1.;
    for (int i = 20; i >= 2; i -= 2)
        v = 1. + v * z / (i * (i - 1));
    return v;
}
static double trig(double v, bool cosine) {
    Bits b = bits(v);
    if ((b.hi & 0x7ff00000u) == 0x7ff00000u)
        return v - v;
    bool negative = (b.hi >> 31) != 0;
    Reduced a = reduce(negative ? -v : v);
    int quadrant = (a.quadrant + int(cosine)) & 3;
    double r = quadrant & 1 ? cosine_small(a.remainder) : sine_small(a.remainder);
    return ((quadrant >= 2) != (negative && !cosine)) ? -r : r;
}

} // namespace scalar_math
extern "C" double __cdecl runtime_sin(double x) { return scalar_math::trig(x, false); }

extern "C" double __cdecl runtime_cos(double x) { return scalar_math::trig(x, true); }

extern "C" {

int __cdecl idle_action_3(Object *, int) { return 0; }
int __cdecl idle_action_4(Object *, int) { return 0; }
int __cdecl idle_action_5(Object *, int) { return 0; }
Action const actions[6] = {nullptr, support_4dbe90, support_4da890, idle_action_3, idle_action_4, idle_action_5};
}

extern "C" const int item_patterns[16][2] = {
    {-1, -1},   {115, 137}, {116, 138}, {117, 139}, {118, 140}, {119, 141}, {120, 142}, {121, 143},
    {122, 144}, {123, -1},  {124, -1},  {125, -1},  {126, -1},  {127, -1},  {128, -1},  {-1, -1}};
void Manager::choose_layer(int, int) { __fastfail(7); }
void Manager::draw_reward(Object *) { __fastfail(7); }

#include "avatar.h"
struct MovementPad;
struct PlayerRoutes;
extern "C" {
MovementPad *pad_inputs[4];
PlayerRoutes *input_map;
Handle status_handles[3];
}
extern "C" const GridPoint directions[9] = {{0, 0},   {0, -1}, {0, 1},  {-1, 0}, {1, 0},
                                            {-1, -1}, {1, -1}, {-1, 1}, {1, 1}};

#include "deck.h"
extern "C" {
int page_width;
}
extern "C" const CardRecord catalog[41] = {
    {nullptr, 0, 1, 999, 1, 5, 6, 1},    {nullptr, 1, 1, 999, 1, 7, 8, 1},
    {nullptr, 2, 1, 999, 1, 9, 10, 1},   {nullptr, 3, 1, 999, 1, 11, 12, 1},
    {nullptr, 4, 1, 999, 1, 13, 14, 1},  {nullptr, 5, 1, 999, 1, 15, 16, 1},
    {nullptr, 6, 1, 999, 1, 17, 18, 1},  {nullptr, 7, 1, 999, 1, 19, 20, 1},
    {nullptr, 8, 1, 999, 1, 21, 22, 1},  {nullptr, 9, 1, 999, 1, 23, 24, 1},
    {nullptr, 10, 1, 999, 1, 25, 26, 1}, {nullptr, 11, 1, 999, 1, 27, 28, 1},
    {nullptr, 12, 1, 999, 1, 29, 30, 1}, {nullptr, 13, 1, 999, 1, 31, 32, 1},
    {nullptr, 14, 1, 999, 1, 33, 34, 1}, {nullptr, 15, 1, 999, 1, 35, 36, 1},
    {nullptr, 16, 1, 999, 1, 37, 38, 1}, {nullptr, 17, 1, 999, 1, 39, 40, 1},
    {nullptr, 18, 1, 999, 1, 41, 42, 1}, {nullptr, 19, 1, 999, 1, 43, 44, 1},
    {nullptr, 20, 1, 999, 1, 45, 46, 1}, {nullptr, 21, 1, 999, 1, 47, 48, 1},
    {nullptr, 22, 1, 999, 1, 49, 50, 1}, {nullptr, 23, 1, 999, 1, 51, 52, 1},
    {nullptr, 24, 1, 999, 1, 53, 54, 1}, {nullptr, 25, 1, 999, 1, 55, 56, 1},
    {nullptr, 26, 1, 999, 1, 57, 58, 1}, {nullptr, 27, 1, 999, 1, 59, 60, 1},
    {nullptr, 28, 1, 999, 1, 61, 62, 1}, {nullptr, 29, 1, 999, 1, 63, 64, 1},
    {nullptr, 30, 1, 999, 1, 65, 66, 1}, {nullptr, 31, 1, 999, 1, 67, 68, 1},
    {nullptr, 32, 1, 999, 1, 69, 70, 1}, {nullptr, 33, 1, 999, 1, 71, 72, 1},
    {nullptr, 34, 1, 999, 1, 73, 74, 1}, {nullptr, 35, 1, 999, 1, 75, 76, 1},
    {nullptr, 36, 1, 999, 1, 77, 78, 1}, {nullptr, 37, 1, 999, 1, 79, 80, 1},
    {nullptr, 38, 1, 999, 1, 81, 82, 1}, {nullptr, 40, 1, 999, 1, 3, 4, 0},
    {nullptr, 0, 0, 0, 0, 0, 0, 0}};

struct DropListener;
extern "C" {
Lock card_heap_lock;
void (__cdecl* card_heap_release)(DropListener*);
__declspec(dllexport) void __cdecl release_card_memory(DropListener* c){card_heap_release(c);}
}

struct CardNetworkWorld; class AbilityInf;
extern "C" {CardNetworkWorld* card_network_world; int checksum_error; void (__cdecl* restore_card_record)(AbilityInf*,int);}

struct SceneWorker; struct FrameTask; struct Manager;
extern "C" {
Lock worker_lock,task_lock;
void* card_task_manager;void* card_ability_texts;
void (__cdecl* join_card_worker)(SceneWorker*);
void (__cdecl* remove_card_task)(void*,FrameTask*);
void (__cdecl* unload_card_bank)(Manager*,int);
void (__cdecl* free_card_texts)(void*);
void (__cdecl* delete_card_storage)(void*,unsigned);
}
void __cdecl operator delete(void* p) noexcept {if(p)delete_card_storage(p,0);}
void __cdecl operator delete(void* p,unsigned n) noexcept {if(p)delete_card_storage(p,n);}

#include <typeinfo>
type_info::~type_info() noexcept {}
