#pragma once
using u8=unsigned char;
struct Pair {float x,y;}; struct Px {int x,y;};
struct View {unsigned x,y,width,height;float nearZ,farZ;};
struct Mat {float e[16];};struct Vec3{float x,y,z;};
struct Camera {u8 head[0x54];float fov;u8 before[8];Mat look,projection;View activeView;int pad;Px offset;View main;View view[2];Px clip[2];Px wholeSize;u8 tail[0x18c-0x164];};
using u32=unsigned;struct Texture;struct Matrix;using ViewRect=View;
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
    virtual int __stdcall acquire_surface(unsigned chain, unsigned index, int type, void **out) = 0;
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
    virtual int __stdcall SetTransform(u32, const Mat *) = 0;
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
    virtual int __stdcall SetTextureStageState(u32, u32, u32) = 0;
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
struct Graphics {u8 head[8];Device*device;u8 toViews[0x2d4-12];Camera cameras[4];Camera *active;int side;u8 toFog[0xbcc-0x90c];int fog,depth;void mode(int);__declspec(dllexport) int refresh();__declspec(dllexport) int stage(unsigned,unsigned);};
using Byte = unsigned char;
struct Object;
struct Lock {
    unsigned state[11];
    int depth;
};
extern "C" {
extern Lock creation_guard;
int __cdecl enter(Lock *) noexcept;
int __cdecl leave(Lock *) noexcept;
__declspec(noreturn) void __cdecl raise_error(int);
}
struct Link {
    void *object;
    Link *next, *prev;
    void *owner;
    inline void initialize(void *p) {
        object = p;
        prev = nullptr;
        next = nullptr;
        owner = nullptr;
    }
    inline void after(Link *other) {
        if (other->next) {
            next = other->next;
            other->next->prev = this;
        }
        other->next = this;
        prev = other;
    }
};
struct Object {
    Byte prefix[0x18];
    int layer;
    Byte content[0x50c - 0x1c];
    Link node, selected;
    Byte details[0x578 - 0x52c];
    int state;
};
struct Ends {
    Link *head, *tail;
};
struct Group {
    Ends first, second;
    Link check;
    
    __declspec(dllexport) int f_4cc840(int layer);
    __declspec(dllexport) int f_4cc8e0(int layer);
    __declspec(dllexport) inline void submit_all();
};

struct Manager {
 u8 head[0xc0];unsigned submitted;Px clip;Pair offset;unsigned count;u8 toCache[0x70c-0xd8];int cached;unsigned pool;Group groups[2];u8 toBatch[0x64c0f64-0x754];unsigned batchCount;u8 buffer[0x80c0f68-0x64c0f68];void *current,*begin;
 __declspec(dllexport) void flush();__declspec(dllexport) void f_4cc030(int layer,int side); __declspec(dllexport) int route(int);void submit(Object*);
};
extern "C" {extern Graphics graphics;extern float game_scale;extern const float play_width,half_unit,left_x,right_x,center_x;extern Manager* animation;
__declspec(dllexport) void __stdcall apply_view(Camera*);}
static_assert(__builtin_offsetof(Camera,clip)==0x14c&&__builtin_offsetof(Graphics,device)==8&&__builtin_offsetof(Manager,cached)==0x70c);

__declspec(dllexport) void __stdcall f_405690(int,int);
static_assert(sizeof(Camera)==0x18c && __builtin_offsetof(Graphics,active)==0x904 && __builtin_offsetof(Graphics,fog)==0xbcc);

__declspec(dllexport) void __stdcall project_camera(Camera*,View*);
float tangent(float);
extern "C" {extern Mat* (__stdcall *matrix_look)(Mat*,const Vec3*,const Vec3*,const Vec3*);extern Mat*(__stdcall*matrix_persp)(Mat*,float,float,float,float);}
