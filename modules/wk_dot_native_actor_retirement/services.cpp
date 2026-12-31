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
extern "C" { RoleStageState role_stage; }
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

extern "C" { Side arrival_sides[2]; unsigned last_arrival; ArrivalSerial next_arrival; }

extern "C" { ArrivalHud *scene; }

namespace spawn_trig {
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

} // namespace spawn_trig
extern "C" double __cdecl runtime_sin(double x) { return spawn_trig::trig(x, false); }

extern "C" double __cdecl runtime_cos(double x) { return spawn_trig::trig(x, true); }
extern "C" {
extern const float ecl_motion_two=2.f;
extern const float ecl_motion_grid=100.f;
extern const float ecl_motion_pi=3.1415927410125732f;

double __cdecl ecl_floor(double d){
    using namespace spawn_trig;
    Bits b=bits(d);
    int exponent=int((b.hi>>20)&2047)-1023;
    if(exponent>=52 || ((b.hi&0x7fffffffu)==0 && b.lo==0))return d;
    if(exponent<0)return b.hi>>31 ? -1.0 : 0.0;
    Bits truncated=b;
    if(exponent<20){truncated.lo=0;truncated.hi&=~((1u<<(20-exponent))-1u);}
    else if(exponent==20)truncated.lo=0;
    else truncated.lo&=~((1u<<(52-exponent))-1u);
    if(truncated.lo==b.lo && truncated.hi==b.hi)return d;
    return (b.hi>>31)? value(truncated)-1.0:value(truncated);
}
}

extern "C" void __cdecl ecl_polar(float a,float r,Vec *v){
    v->x=float(runtime_cos(double(a))*double(r));
    v->y=float(runtime_sin(double(a))*double(r));
    v->z=0.f;
}


// ABI port for an animation backend: the independent character probe supplies the service.
// The stock module provides the implementation; this character-only image does not seal it.
using VisualCreate = Handle*(__cdecl*)(VisualBank*,Handle*,int,int,const Vec*,float,int,unsigned,Object**);
extern "C" { __declspec(dllexport) VisualCreate motion_animation_create=nullptr; }
Handle *VisualBank::create(Handle *out,int file,int script,const Vec *pos,float angle,int layer,unsigned flags,Object **o){
 return motion_animation_create(this,out,file,script,pos,angle,layer,flags,o);
}

extern "C" {extern const float shot_negative_pi=-3.1415927410125732f; extern const float shot_seek_radius=128.f;}

extern "C" {int script_globals[4];}

extern "C" {ScriptRng script_rng;Lock script_rng_lock;int script_special_flag;WorldOptions *script_settings;}

extern "C" int run_actor_script(Enemy *x){extern int(__cdecl *role_script_update)(Enemy *);return role_script_update(x);}


extern "C" {int (__cdecl *role_script_update)(Enemy *)=nullptr; void (__cdecl *role_script_cleanup)(SpawnContext *)=nullptr;}

extern "C" {StageArrivalCounts *active_arrival_counts;}

extern "C" void release_array(void *p){free_frame(p);}
namespace std { __declspec(noreturn) void __cdecl _Xout_of_range(const char *){__fastfail(8);} }

extern "C" {int (__cdecl *role_active_visual_phase)(Enemy *,Object *);void (__cdecl *role_attached_mesh_phase)(Enemy *,ArrivalAttachment *);}

#include <emmintrin.h>
extern "C" double role_square_root(double x){ return _mm_cvtsd_f64(_mm_sqrt_sd(_mm_setzero_pd(),_mm_set_sd(x))); }

extern "C" __declspec(noreturn) void __cdecl actor_index_error(){__fastfail(8);}
