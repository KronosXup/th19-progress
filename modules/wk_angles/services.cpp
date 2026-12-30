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
#include <emmintrin.h>
namespace scalar_math {
struct Bits {
    unsigned lo, hi;
};
inline Bits bits(double a) { return __builtin_bit_cast(Bits, a); }
inline double value(Bits b) { return __builtin_bit_cast(double, b); }
constexpr double pi = 3.1415926535897932384626433832795;
constexpr double halfPi = pi / 2;
constexpr double quarterPi = pi / 4;

static double arc_unit(double ratio) {
    const bool rotate = ratio > 0.4142135623730950488;
    const double t = rotate ? (ratio - 1.) / (ratio + 1.) : ratio;
    const double z = -t * t;
    double series = 1. / 49.;
    for (int i = 47; i > 0; i -= 2)
        series = 1. / i + series * z;
    return (rotate ? quarterPi : 0.) + t * series;
}
static double arc(double y, double x) {
    const bool sy = (bits(y).hi >> 31) != 0, sx = (bits(x).hi >> 31) != 0;
    const double ax = sx ? -x : x, ay = sy ? -y : y;
    if (x != x || y != y)
        return x + y;
    double angle;
    if (ay == 0.)
        angle = 0.;
    else if (ax == ay)
        angle = quarterPi;
    else if (ay > ax)
        angle = halfPi - arc_unit(ax / ay);
    else
        angle = arc_unit(ay / ax);
    if (sx)
        angle = pi - angle;
    return sy ? -angle : angle;
}

} // namespace scalar_math
extern "C" {
double __cdecl runtime_sqrt(double x) {
    return _mm_cvtsd_f64(_mm_sqrt_sd(_mm_setzero_pd(), _mm_set_sd(x)));
}
double __cdecl runtime_atan2(double y, double x) { return scalar_math::arc(y, x); }
}

namespace scalar_math {
// floor((2/pi) * 2^1152), low limb first. Generated independently by tools/constants.py.
static const unsigned short reciprocal[72] = {
    0x5d08, 0x1f8d, 0x5fb1, 0x6bfb, 0x92ea, 0x8a52, 0x39f7, 0x3d07,
    0xf17b, 0xebe5, 0xbac7, 0x7527, 0xea2d, 0x9e5f, 0x3f66, 0x4f46,
    0x09b7, 0x27cb, 0x7ecf, 0x6d36, 0x6d1f, 0x5a0a, 0x118b, 0xef2f,
    0x980f, 0xde05, 0x97ff, 0x1ff8, 0x283b, 0xbdf9, 0x5f8b, 0x9c84,
    0x39f4, 0x8353, 0xd639, 0x3991, 0x7e41, 0xb45f, 0x7026, 0xe99c,
    0x4484, 0x2ebb, 0x35f5, 0xe882, 0xa73e, 0xb129, 0xeb1c, 0xfe1d,
    0x921c, 0x09d1, 0x2eea, 0x0649, 0xd2e0, 0x424d, 0x6e3a, 0xb724,
    0xc561, 0xdebb, 0x63ab, 0xfe51, 0x9041, 0x3c43, 0x9599, 0xdb62,
    0xddc0, 0xf534, 0x57d1, 0xfc27, 0x1529, 0x4e44, 0x836e, 0xa2f9,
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
    volatile unsigned short* clear=product;
    for (auto &element: product) { (void)element; *clear++=0; }
    for (int j = 0; j < 4; ++j) {
        unsigned carry = 0;
        for (int i = 0; i < 72; ++i) {
            unsigned part = reciprocal[i] * m[j] + product[i+j] + carry;
            product[i+j] = static_cast<unsigned short>(part);
            carry = part >> 16;
        }
        product[72+j] = static_cast<unsigned short>(carry);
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
        if (up) digit ^= 65535u;
        if (i == word) digit &= (1u << shift) - 1;
        fraction = fraction / 65536.0 + int(digit);
    }
    fraction /= int(1u << shift);
    return {(whole + up) & 3, (up ? -fraction : fraction) * halfPi};
}

static Reduced reduce(double x) {
    if (x <= quarterPi) return {0, x};
    if (x >= 262144.) return large_angle(x);
    const int n = static_cast<int>(x * (2.0 / pi) + 0.5);
    const double r = (((x - n * 1.5707963109016418) - n * 1.5893252935939017e-08) - n * 1.8375890629155006e-15) - n * 1.1644211747377496e-22;
    return {n & 3, r};
}

// On [-pi/4, pi/4] the two power series converge rapidly. All five wrappers return
// double; the caller, not the support routine, rounds the result to binary32.
static double sine_small(double x) {
    const double z = -x*x;
    double v = 1.;
    for (int i=21; i>=3; i-=2) v = 1. + v * z / (i * (i-1));
    return x * v;
}
static double cosine_small(double x) {
    const double z = -x*x;
    double v = 1.;
    for (int i=20; i>=2; i-=2) v = 1. + v * z / (i * (i-1));
    return v;
}
static double trig(double v, bool cosine) {
    Bits b=bits(v);
    if ((b.hi & 0x7ff00000u) == 0x7ff00000u) return v - v;
    bool negative = (b.hi >> 31) != 0;
    Reduced a = reduce(negative ? -v : v);
    int quadrant = (a.quadrant + int(cosine)) & 3;
    double r = quadrant & 1 ? cosine_small(a.remainder) : sine_small(a.remainder);
    return ((quadrant >= 2) != (negative && !cosine)) ? -r : r;
}



}
extern "C" {
double __cdecl runtime_atan(double x) { return scalar_math::arc(x,1.); }
double __cdecl runtime_acos(double x) {
    return scalar_math::arc(runtime_sqrt((1.-x)*(1.+x)),x);
}
double __cdecl runtime_tan(double x) { return scalar_math::trig(x,false) / scalar_math::trig(x,true); }
}
