#include "vars.h"
#include "rng.h"
#include "checks.h"
#include "arena.h"
const Vec Vec::origin{};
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
StorageLock allocation_guard;
}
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

int __cdecl idle_action_3(Object *, int);
int __cdecl idle_action_4(Object *, int);
int __cdecl idle_action_5(Object *, int);
Action const actions[6] = {nullptr, support_4dbe90, support_4da890, idle_action_3, idle_action_4, idle_action_5};
}

extern "C" {
struct ActorHeapTicket { void *allocated; unsigned live,released; };
ActorHeapTicket actor_heap;
void __cdecl release_actor_record(void *p) noexcept {
    if(!actor_heap.live || p!=actor_heap.allocated)__fastfail(8);
    actor_heap.live=0;
    ++actor_heap.released;
}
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
// The same bounded test arena backs new and delete. No allocation is supplied by a caller.
void *__cdecl operator new(unsigned n) { return reserve(n); }
void __cdecl operator delete(void *p) noexcept { if(p)release(p); }
void __cdecl operator delete(void *p, unsigned) noexcept { if(p)release(p); }

namespace scalar_math {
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

}
extern "C" double __cdecl runtime_atan2(double y,double x) { return scalar_math::arc(y,x); }

#include "area_platform.inl"

#include "request.h"

GhostSpawnRequest::GhostSpawnRequest() noexcept {
    position.x=0; position.y=0; position.z=0;
    parameter4=0; parameter5=0; hit_points=0; mirrored=0; flags=0;
    integer0=0; integer1=0; integer2=0; integer3=0;
    real0=0.f; real1=0.f; real2=0.f; real3=0.f; real4=0.f; real5=0.f; real6=0.f; real7=0.f;
    parent_id=0;
}
extern "C" { ArrivalRequest attack_request; }
void FocusGate::post(const char *name,const AttackSpec *request) {
    attack_request.target=this;
    attack_request.name=name;
    attack_request.request=*request;
    ++attack_request.submitted;
}

#include "attack_pool.h"
// 54E960 is observed at dispatch. No bullet is created by this endpoint.
int AttackSlot::start(int,int,const Vec *,const void *,int) { return 0; }

extern "C" const float reward_launch_speed=2.2f;

#include <emmintrin.h>
extern "C" double __cdecl runtime_sqrt(double x) {
    return _mm_cvtsd_f64(_mm_sqrt_sd(_mm_setzero_pd(),_mm_set_sd(x)));
}

// The offline character test binds these graphics ABI boundaries to observed calls.
extern "C" {
int field_fog_enabled;
void __stdcall field_select_camera(int,int);
void __fastcall field_flush(Manager *) {__fastfail(8);}
void __stdcall field_device_state(int,int) {__fastfail(8);}
}
int Manager::render_object(Object *) {__fastfail(8);return -1;}

#include <cmath>
// Numerical endpoint used by the standalone game harness.
extern "C" double __cdecl runtime_magnitude(double value) { return std::fabs(value); }

#include "motion_phase.h"
MotionPhase &MotionSlots::operator[](unsigned slot) {return entries[slot];}

extern "C" double __cdecl runtime_abs(double value) {
    struct Words {
        unsigned low, high;
    };
    auto data = __builtin_bit_cast(Words, value);
    data.high &= 0x7fffffff;
    return __builtin_bit_cast(double, data);
}

// The offline image exercises the native submission checks. Actual device drawing
// is an injected backend; no OS graphics or sound device is opened.
extern "C" { int (__cdecl *ex_visual_backend)(Manager*,Object*); }
int Manager::show(Object *sprite){
    if(sprite->prepare || (sprite->active && sprite->visible && !sprite->state))
        return ex_visual_backend(this,sprite);
    return -1;
}

#include "extra_request.h"
FlightSettings::FlightSettings() noexcept{
  source={0,0,0};destination={0,0,0};tangent_a={0,0,0};tangent_b={0,0,0};
  attribute=0;code=0;policy=0;side=0;mode=0;variant=0;mark=0;override_tangents=0;settled=0;
}

#include "flight_image.h"
void FlightImage::release_owned() {
    void* const block=buffer;
    if(block){if(enter(&allocation_guard)!=0)raise_error(5);
        if(allocation_guard.depth==0x7fffffff){--allocation_guard.depth;raise_error(6);}
        release(block);leave(&allocation_guard);}
    buffer=nullptr;size=0;handle.v=0;position=-1;
    if(deferred)for(;;){}
}

#include "hud_text.inl"

#include "role_graphics.h"
namespace role_view { extern "C" { Graphics role_graphics; } extern "C" { Matrix *(__stdcall *role_look)(Matrix*,const Vec*,const Vec*,const Vec*);Matrix *(__stdcall *role_perspective)(Matrix*,float,float,float,float); }
static double runtime_tan(double x){return scalar_math::trig(x,false)/scalar_math::trig(x,true);}
void __stdcall project_view(Transforms *cam,ViewRect *v){
 const float distance=float(v->height/2u)/float(runtime_tan(double(cam->fov/2.f)));const float cy=float(v->height)/2.f+float(v->y);const float cx=float(v->width)/2.f+float(v->x);Vec eye;eye.x=cx;eye.y=cy;eye.z=distance;const float target_x=float(cam->active.width)/2.f+float(cam->active.x);const float target_y=float(cam->active.height)/2.f+float(cam->active.y);Vec at;at.x=target_x;at.y=target_y;at.z=0.f;const Vec up={0,-1,0};
 role_look(&cam->world,&eye,&at,&up);
 role_perspective(&cam->view,cam->fov,float(v->width)/float(v->height),1.f,10000.f);
}


}
extern "C" const float play_width=296.f,half_unit=2.f,left_x=16.f,right_x=328.f,center_x=320.f;
extern "C" void __stdcall field_select_camera(int mode,int side){
 using namespace role_view; Transforms &selected=role_graphics.views[mode];role_graphics.selected=&selected;int i=side<0?0:side;project_view(role_graphics.selected,&role_graphics.selected->split[i]);support_535a50(role_graphics.selected);
 role_graphics.device->SetViewport(&role_graphics.selected->split[i]);
 float adjust;
 if(side<0)adjust=0.f;else if(side==0)adjust=(play_width/half_unit+left_x)-center_x;else adjust=(play_width/half_unit+right_x)-center_x;
 Manager &m=*animation;m.offset_x=float(role_graphics.selected->field_x)+adjust;m.offset_y=float(role_graphics.selected->field_y);
 m.clip.x=role_graphics.selected->clips[i].x;m.clip.y=role_graphics.selected->clips[i].y;role_graphics.selection=side;
}

