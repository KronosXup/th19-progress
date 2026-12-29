#include "arena.h"
#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Texture;
struct ViewRect {
    unsigned x, y, width, height;
    float near_z, far_z;
};
struct Matrix {
    float element[16];
};
// Only the invoked device methods have a declared parameter list.
struct Device {
    virtual void __stdcall reserved0() = 0;
    virtual void __stdcall reserved1() = 0;
    virtual void __stdcall reserved2() = 0;
    virtual void __stdcall reserved3() = 0;
    virtual void __stdcall reserved4() = 0;
    virtual void __stdcall reserved5() = 0;
    virtual void __stdcall reserved6() = 0;
    virtual void __stdcall reserved7() = 0;
    virtual void __stdcall reserved8() = 0;
    virtual void __stdcall reserved9() = 0;
    virtual void __stdcall reserved10() = 0;
    virtual void __stdcall reserved11() = 0;
    virtual void __stdcall reserved12() = 0;
    virtual void __stdcall reserved13() = 0;
    virtual void __stdcall reserved14() = 0;
    virtual void __stdcall reserved15() = 0;
    virtual void __stdcall reserved16() = 0;
    virtual void __stdcall reserved17() = 0;
    virtual void __stdcall reserved18() = 0;
    virtual void __stdcall reserved19() = 0;
    virtual void __stdcall reserved20() = 0;
    virtual void __stdcall reserved21() = 0;
    virtual void __stdcall reserved22() = 0;
    virtual int __stdcall CreateTexture(u32, u32, u32, u32, u32, u32, Texture **, void *) = 0;
    virtual void __stdcall reserved24() = 0;
    virtual void __stdcall reserved25() = 0;
    virtual void __stdcall reserved26() = 0;
    virtual void __stdcall reserved27() = 0;
    virtual void __stdcall reserved28() = 0;
    virtual void __stdcall reserved29() = 0;
    virtual void __stdcall reserved30() = 0;
    virtual void __stdcall reserved31() = 0;
    virtual void __stdcall reserved32() = 0;
    virtual void __stdcall reserved33() = 0;
    virtual void __stdcall reserved34() = 0;
    virtual void __stdcall reserved35() = 0;
    virtual void __stdcall reserved36() = 0;
    virtual void __stdcall reserved37() = 0;
    virtual void __stdcall reserved38() = 0;
    virtual void __stdcall reserved39() = 0;
    virtual void __stdcall reserved40() = 0;
    virtual void __stdcall reserved41() = 0;
    virtual void __stdcall reserved42() = 0;
    virtual void __stdcall reserved43() = 0;
    virtual int __stdcall SetTransform(u32, const Matrix *) = 0;
    virtual void __stdcall reserved45() = 0;
    virtual void __stdcall reserved46() = 0;
    virtual int __stdcall SetViewport(const ViewRect *) = 0;
    virtual void __stdcall reserved48() = 0;
    virtual void __stdcall reserved49() = 0;
    virtual void __stdcall reserved50() = 0;
    virtual void __stdcall reserved51() = 0;
    virtual void __stdcall reserved52() = 0;
    virtual void __stdcall reserved53() = 0;
    virtual void __stdcall reserved54() = 0;
    virtual void __stdcall reserved55() = 0;
    virtual void __stdcall reserved56() = 0;
    virtual int __stdcall SetRenderState(u32, u32) = 0;
    virtual void __stdcall reserved58() = 0;
    virtual void __stdcall reserved59() = 0;
    virtual void __stdcall reserved60() = 0;
    virtual void __stdcall reserved61() = 0;
    virtual void __stdcall reserved62() = 0;
    virtual void __stdcall reserved63() = 0;
    virtual void __stdcall reserved64() = 0;
    virtual int __stdcall SetTexture(u32, Texture *) = 0;
    virtual void __stdcall reserved66() = 0;
    virtual int __stdcall SetTextureStageState(u32, u32, u32) = 0;
    virtual void __stdcall reserved68() = 0;
    virtual int __stdcall SetSamplerState(u32, u32, u32) = 0;
    virtual void __stdcall reserved70() = 0;
    virtual void __stdcall reserved71() = 0;
    virtual void __stdcall reserved72() = 0;
    virtual void __stdcall reserved73() = 0;
    virtual void __stdcall reserved74() = 0;
    virtual void __stdcall reserved75() = 0;
    virtual void __stdcall reserved76() = 0;
    virtual void __stdcall reserved77() = 0;
    virtual void __stdcall reserved78() = 0;
    virtual void __stdcall reserved79() = 0;
    virtual void __stdcall reserved80() = 0;
    virtual void __stdcall reserved81() = 0;
    virtual void __stdcall reserved82() = 0;
    virtual int __stdcall DrawPrimitiveUP(u32, u32, const void *, u32) = 0;
    virtual void __stdcall reserved84() = 0;
    virtual void __stdcall reserved85() = 0;
    virtual void __stdcall reserved86() = 0;
    virtual void __stdcall reserved87() = 0;
    virtual void __stdcall reserved88() = 0;
    virtual int __stdcall SetFVF(u32) = 0;
};
struct Header {
    u8 prefix[10];
    unsigned short width, height;
};
struct Surface {
    Texture *texture;
    u8 unknown[8];
    int bytes_per_pixel;
    const Header *info;
    unsigned flags;
    __forceinline void create(u32 w, u32 h);
};
struct MaterialEntry {
    u8 prefix[8];
    int texture;
    u8 rest[0x58 - 12];
};
struct Bank {
    u8 prefix[0x214];
    int count;
    u8 rest[8];
    MaterialEntry *materials;
    u8 pad[4];
    Surface *targets;
};
static_assert(sizeof(Surface) == 24 && __builtin_offsetof(Bank, targets) == 0x228);
struct StageVertex {
    float x, y, z, rhw;
    u32 color;
    float u, v;
};
struct DrawItem {
    u8 prefix[0x20];
    int bank, index;
    u8 b[0x4af - 0x28];
    u8 opacity;
    u8 c[4];
    u8 enabled, visible;
    u8 d[5];
    u8 mode;
    u32 flags;
    u8 e, filter, stage;
    u8 gap[6];
    u8 wrap_v, wrap_u;
    u8 more[0x570 - 0x4cb];
    StageVertex *vertices;
};
static_assert(sizeof(StageVertex) == 28 && __builtin_offsetof(DrawItem, flags) == 0x4bc &&
              __builtin_offsetof(DrawItem, vertices) == 0x570 &&
              __builtin_offsetof(DrawItem, wrap_u) == 0x4ca);
extern "C" __declspec(noreturn) void __cdecl out_of_range();
struct ColorPoint {
    struct Point {
        float x, y;
    } point;
    float z, rhw;
    u32 color;
};
static_assert(sizeof(ColorPoint) == 20);
struct Anm {
    u8 stage_mode;
    u8 prefix[0xbc - 1];
    u32 prepared;
    unsigned submitted;
    int width, height;
    float offset_x, offset_y;
    u8 to_entries[0x64c0780 - 0xd4];
    Bank *resources[256];
    u8 to_cache[0x64c0efc - 0x64c0b80];
    int cached_bank;
    u8 state, stage1, stage2, stage3;
    u8 reserved_cache[2];
    u8 filter, wrap_u, wrap_v;
    u8 cache_end[3];
    u32 cached_texture;
    u8 before_count[0x64c0f64 - 0x64c0f10];
    unsigned count;
    u8 buffer[0x80c0f68 - 0x64c0f68];
    void *current, *begin;
    u32 pending_color;
    ColorPoint color_data[65536];
    ColorPoint *color_current, *color_begin;
    __declspec(noinline) int f_4c3080(float, float, u32);
    __declspec(noinline) int f_4c42b0(float x, float y, float width, float height, float rotation, u32 left,
                                      u32 right, int across, int down);
    __declspec(noinline) int f_4c4380(float x, float y, float width, float height, float rotation, u32 left,
                                      u32 right, int across, int down);
    __declspec(noinline) int f_4c46b0(float x, float y, float width, float rotation, u32 left, u32 right,
                                      int across, int down);
    __declspec(noinline) int f_4c4910(float x, float y, float width, float height, float rotation, u32 left,
                                      u32 right, int across, int down);
    __declspec(noinline) int f_4c4d20(float x, float y, float width, float height, float rotation, u32 left,
                                      u32 right, int across, int down);

    __forceinline Texture *texture(int);
    __forceinline void use(DrawItem *);
    __declspec(dllexport) Texture *f_405030(int);
    __declspec(dllexport) __declspec(noinline) int f_4c5fa0(DrawItem *, StageVertex *, int);
    __declspec(dllexport) int f_4c6210(DrawItem *, StageVertex *, int);
    __declspec(dllexport) __declspec(noinline) void f_4c9dc0(DrawItem *);
    __declspec(noinline) void apply_stage(u8);

    __declspec(noinline) void f_4ca3c0();
    __forceinline void flush();
    __declspec(dllexport) void f_4ca360();
};
struct Shift {
    float x, y;
};
struct Transforms {
    u8 a[0x60];
    Matrix world, view;
    ViewRect active;
    int field_z, field_x, field_y;
    ViewRect main, alt, third;
    union {
        struct {
            int width, height, extra[2], sub_width, sub_height;
        } dims;
        Shift offset[3];
    };
    u8 tail[0x18c - 0x164];
};
struct Graphics {
    u8 prefix[8];
    Device *device;
    u8 a[0xec - 12];
    unsigned format;
    u8 b[0x2d4 - 0xf0];
    Transforms views[4];
    Transforms *selected;
    unsigned selection;
    u8 c[0xbcc - 0x90c];
    __declspec(dllexport) __declspec(noinline) void f_401ae0(int id);
    int field28, field14;
    __declspec(dllexport) int f_534c70();
    __declspec(dllexport) int f_534cb0();
    __declspec(dllexport) int f_534cf0();
    __declspec(dllexport) int f_535d10();
    __declspec(dllexport) int f_534d30(unsigned state, unsigned value);
};
extern "C" {
extern Graphics graphics;
extern Anm *animation;
}

#include "notice.h"

static_assert(__builtin_offsetof(Transforms, field_x) == 0xfc &&
              __builtin_offsetof(Transforms, field_y) == 0x100);

static_assert(__builtin_offsetof(Anm, cached_texture) == 0x64c0f0c &&
              __builtin_offsetof(Anm, count) == 0x64c0f64);
static_assert(__builtin_offsetof(Transforms, offset) == 0x14c && sizeof(Transforms) == 0x18c);
static_assert(__builtin_offsetof(Graphics, views) == 0x2d4 &&
              __builtin_offsetof(Graphics, selected) == 0x904);
#include "rng.h"
#include "clock.h"
struct FieldBounds {
    int width, height, x, y;
};
struct Size {
    int width, height;
};
extern "C" {
extern int effect_stop;
extern FieldBounds field_bounds;
extern Size viewport_size;
}

#include "dispose.h"

static_assert(__builtin_offsetof(Anm, filter) == 0x64c0f06 &&
              __builtin_offsetof(Anm, color_current) == 0x8200f74 &&
              __builtin_offsetof(Graphics, field14) == 0xbd0);
