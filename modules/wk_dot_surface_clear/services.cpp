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

extern "C" __declspec(noreturn) void __cdecl out_of_range() { __fastfail(8); }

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

extern "C" { StageVertex quad_vertices[4]={{Vec(0.f,0.f,0.f),0.f,0xffffffffu,0.f,0.f},{Vec(0.f,0.f,0.f),0.f,0xffffffffu,0.f,0.f},{Vec(0.f,0.f,0.f),0.f,0xffffffffu,0.f,0.f},{Vec(0.f,0.f,0.f),0.f,0xffffffffu,0.f,0.f}}; }




void Anm::prepareMatrix(DrawItem*) { __fastfail(7); }
int __stdcall Anm::prepareChecked(DrawItem*) { __fastfail(7); return -1; }

extern "C" {
int view_offsets[4];
extern const float anchor_x[3][4]={{-.5f,.5f,-.5f,.5f},{0,1,0,1},{-1,0,-1,0}};
extern const float anchor_y[3][4]={{-.5f,-.5f,.5f,.5f},{0,0,1,1},{-1,-1,0,0}};
}

extern "C" const Matrix unit_matrix = {{
    1.f,0.f,0.f,0.f, 0.f,1.f,0.f,0.f,
    0.f,0.f,1.f,0.f, 0.f,0.f,0.f,1.f
}};
namespace display_math {
template<int axis>
Matrix *__stdcall rotation(Matrix *out, float angle) {
    const float s = float(runtime_sin(angle));
    const float c = float(runtime_cos(angle));
    const int u = (axis+1)%3;
    const int v = (axis+2)%3;
    *out = unit_matrix;
    out->element[4*u+u] = c;
    out->element[4*v+v] = c;
    out->element[4*u+v] = s;
    out->element[4*v+u] = -s;
    return out;
}
Matrix *__stdcall product(Matrix *out, const Matrix *a, const Matrix *b) {
    Matrix m;
    for (int i=0; i<4; ++i)
        for (int j=0; j<4; ++j) {
            float total=a->element[4*i]*b->element[j];
            for (int k=1; k<4; ++k)
                total += a->element[4*i+k]*b->element[4*k+j];
            m.element[4*i+j]=total;
        }
    *out=m;
    return out;
}
}
extern "C" {
MatrixRotation rotate_x = display_math::rotation<0>;
MatrixRotation rotate_y = display_math::rotation<1>;
MatrixRotation rotate_z = display_math::rotation<2>;
MatrixProduct matrix_product = display_math::product;
}

extern "C" { ViewScene *scene; }

#include <intrin.h>
extern "C" void *__cdecl clear_bytes(void *dst,int byte,unsigned count){auto *p=static_cast<unsigned char*>(dst);__stosb(p,static_cast<unsigned char>(byte),count);return dst;}
