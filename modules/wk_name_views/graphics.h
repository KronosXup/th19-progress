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
// Only the six invoked device methods have a declared parameter list.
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
    virtual void __stdcall reserved65() = 0;
    virtual void __stdcall reserved66() = 0;
    virtual void __stdcall reserved67() = 0;
    virtual void __stdcall reserved68() = 0;
    virtual void __stdcall reserved69() = 0;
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
struct Bank {
    u8 prefix[0x214];
    int count;
    u8 rest[0x10];
    Surface *targets;
};
static_assert(sizeof(Surface) == 24 && __builtin_offsetof(Bank, targets) == 0x228);
struct Anm {
    u8 prefix[0xc0];
    unsigned submitted;
    int width, height;
    float offset_x, offset_y;
    u8 to_entries[0x64c0780 - 0xd4];
    Bank *resources[256];
    u8 before_count[0x64c0f64 - 0x64c0b80];
    unsigned count;
    u8 buffer[0x80c0f68 - 0x64c0f68];
    void *current, *begin;
    __forceinline void flush();
    __declspec(dllexport) void f_4ca360();
};
struct Transforms {
    u8 a[0x60];
    Matrix world, view;
    ViewRect active;
    int field_z, field_x, field_y;
    ViewRect main, alt, third;
    int width, height;
    int extra[2];
    int sub_width, sub_height;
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
    unsigned view_index, screen_mode;
    u8 c[0xbcc - 0x914];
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
