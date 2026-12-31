#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Matrix {
    float cell[4][4];
};
extern "C" const Matrix identity;
struct Vec {
    float x, y, z;
    Vec() = default;
    __forceinline Vec(float u, float v, float w) : x(u), y(v), z(w) {}
    __declspec(dllexport) Vec f_403b00(const Vec &b) const;
    __declspec(dllexport) Vec f_404010(const Vec &b) const;
    __declspec(dllexport) Vec f_404a20(const Vec &b);
};
struct Pair {
    float x, y;
};
struct Timer {
    int previous, current;
    float fraction;
    unsigned slot, flags;
};
__forceinline void start(Timer &t, int value = 0) {
    if (!(t.flags & 1)) {
        t.current = 0;
        t.fraction = 0.0f;
        t.slot = 0;
        t.flags |= 1;
    }
    t.current = value;
    t.fraction = float(value);
    t.previous = int(unsigned(value) - 1u);
}
struct Record;
struct Node {
    Record *object;
    Node *next, *previous;
    void *owner;
    __forceinline void reset(Record *p) {
        object = p;
        previous = nullptr;
        next = nullptr;
        owner = nullptr;
    }
};
struct Flags {
    bool active, visible;
    u8 a[6];
    unsigned inheritance;
    u8 enabled;
    u8 style_flags,style_index,flips; u8 rest[12];
};
struct RGB {
    int r, g, b;
};
template <class T> struct Transition {
    T first, last, a, b, current;
    Timer time;
    int frames, method;
    __forceinline void initialize(int length, int mode, const T *begin, const T *end) {
        frames = length;
        method = mode;
        first = *begin;
        last = *end;
        current = *begin;
        start(time);
    }
};
struct Tween2 : Transition<Pair> {
    __declspec(dllexport) __declspec(noinline) Tween2 *f_4069a0();
    __declspec(dllexport) void f_4044b0(int n, int mode, const Pair *src, const Pair *dst) {
        initialize(n, mode, src, dst);
    }
};
struct Curve : Transition<Vec> {
    __declspec(dllexport) void f_407ba0(int n, int, const Vec *p0, const Vec *p1, const Vec *p2,
                                        const Vec *p3) {
        frames = n;
        method = 8;
        first = *p0;
        last = *p1;
        a = *p2;
        b = *p3;
        current = *p0;
        start(time);
    }
    __declspec(dllexport) __declspec(noinline) Curve *f_405100() {
        first.x = 0;
        first.y = 0;
        first.z = 0;
        last.x = 0;
        last.y = 0;
        last.z = 0;
        a.x = 0;
        a.y = 0;
        a.z = 0;
        b.x = 0;
        b.y = 0;
        b.z = 0;
        current.x = 0;
        current.y = 0;
        current.z = 0;
        time.previous = 0;
        time.current = 0;
        time.fraction = 0;
        time.slot = 0;
        time.flags = 0;
        frames = 0;
        method = 0;
        return this;
    }
};
static_assert(sizeof(Curve) == 88);
extern "C" void *__cdecl clear_bytes(void *, int, unsigned);
struct ScalarFade : Transition<float> {};
struct MakeInitial {};
// Cold construction of a record is distinct from loading a script or applying live defaults.
// Scalar transitions get their flags, duration and mode from their owning state.
struct FreshTimer : Timer {
    FreshTimer() = default;
    __forceinline FreshTimer(MakeInitial) {
        previous = 0;
        current = 0;
        fraction = 0;
        slot = 0;
        flags = 0;
    }
};
struct Alpha : ScalarFade {
    Alpha() = default;
    __forceinline Alpha(MakeInitial) {
        time.previous = 0;
        time.current = 0;
        time.fraction = 0;
        time.slot = 0;
        first = 0;
        last = 0;
        a = 0;
        b = 0;
        current = 0;
    }
};
struct Rotation : ScalarFade {
    Rotation() = default;
    __forceinline Rotation(MakeInitial) {
        first = 0;
        last = 0;
        a = 0;
        b = 0;
        current = 0;
        time.previous = 0;
        time.current = 0;
        time.fraction = 0;
        time.slot = 0;
    }
};
struct UvTop {
    float x0, y0, x1, y0_copy;
    UvTop() = default;
    __forceinline UvTop(MakeInitial) {
        x0 = 0;
        x1 = 0;
        y0 = 0;
        y0_copy = 0;
    }
};
struct UvPoint {
    float x, y;
    UvPoint() = default;
    __forceinline UvPoint(MakeInitial) : x(0), y(0) {}
};
struct Initial {
    Initial() = default;
    __forceinline Initial(MakeInitial) { f_406a30(); }
    FreshTimer saved;
    int resume, layer, file, other_file, entry, script, position;
    Vec pos, angle3, spin;
    float x, y, x2, y2;
    Pair growth;
    float base_x, base_y, extra_x, extra_y;
    Pair scroll;
    Vec aux;
    Curve path, color;
    Alpha alpha;
    Curve rotation;
    Rotation phase;
    Tween2 size_a, size_b, slide;
    Curve tint;
    ScalarFade opacity;
    ScalarFade pan;
    ScalarFade tilt;
    UvTop top_edge;
    UvPoint bottom_left;
    UvPoint bottom_right;
    UvPoint texture_offset;
    Matrix transform, scaled;
    int interrupt, pose_start;
    short script_id;
    int i0, i1, i2, i3;
    float f0, f1, f2, f3;
    Vec scratch;
    int a0, a1;
    float scale, angle;
    int fixed;
    Vec offset;
    int index, reserved;
    Flags flags;
    unsigned extra0, extra1;
    __declspec(noinline) __declspec(dllexport) Initial *f_406a30();
};
static_assert(__builtin_offsetof(Initial, path) == 0x90 &&
              __builtin_offsetof(Initial, transform) == 0x3d4 &&
              __builtin_offsetof(Initial, flags) == 0x4b4);
static_assert(sizeof(Initial) == 0x4d8 && sizeof(Flags) == 28);
struct ResetNode : Node {
    __forceinline ResetNode() {
        object = nullptr;
        next = nullptr;
        previous = nullptr;
        owner = nullptr;
    }
};
struct Record {
    __forceinline Record();
    __declspec(dllexport) int advance();
    float ancestor_delay() const;
    Initial initial;
    unsigned handle, slot;
    struct ActiveTimer : Timer {
        __forceinline ActiveTimer() {
            previous = 0;
            current = 0;
            fraction = 0;
            slot = 0;
            flags = 0;
        }
    };
    ActiveTimer first, second;
    void *owner;
    ResetNode main, other;
    ResetNode linked[2];
    ResetNode sibling;
    void *deferred;
    unsigned pending;
    Record *parent, *related;
    float delay;
    void *storage;
    unsigned bytes;
    int state;
    unsigned options;
    unsigned short kind;
    Vec dimensions;
    unsigned layer;
    Vec center;
    Vec offset;
    Pair span;
    Matrix rendered;
    struct Callbacks {
        unsigned a, b, c, d, e, f, g, h;
    } actions;
    Vec world;
    Pair anchor;
    Vec related_position;
    __declspec(dllexport) __declspec(noinline) Record *f_406f30() noexcept;
    __forceinline void reset_links() {
        actions.a = 0;
        actions.b = 0;
        actions.c = 0;
        actions.d = 0;
        actions.e = 0;
        actions.f = 0;
        actions.g = 0;
        actions.h = 0;
        state = 0;
        main.reset(this);
        other.reset(this);
        linked[0].reset(this);
        linked[1].reset(this);
        sibling.reset(this);
    }
    __declspec(noinline) void f_404cf0();
    __declspec(noinline) float f_404f10() const;
    __declspec(noinline) float f_404f40() const;
    __declspec(noinline) float f_404fa0() const;
    float f_404f70() const;
    float f_404fd0() const;
};
static_assert(sizeof(Record) == 0x634 && __builtin_offsetof(Record, main) == 0x50c);
static_assert(__builtin_offsetof(Record, parent) == 0x564 && __builtin_offsetof(Record, actions) == 0x5f4);
// A file owns both the script templates and the per-image surfaces.
struct ResourceChunk {
    unsigned version;unsigned short sprites,scripts,reserved,width,height,format;
    unsigned name_offset;short x,y;unsigned unused,texture_offset;u8 has_image,unused21,scale_content,unused23;
    unsigned next_offset;unsigned short clip_w,clip_h;u8 reserved2c[0x40-0x2c];
};
struct Texture;
struct RenderDevice {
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
};

struct GraphicsSystem {u8 before[8];RenderDevice *device;u8 parts[0xec-12];unsigned format;};
struct ScreenSize {int width,height;};extern "C" {extern GraphicsSystem graphics;extern ScreenSize viewport_size;extern float magnification;}
struct Surface {
    Surface();

    Texture *texture;
    union { unsigned char *encoded;u32 unknown; }; unsigned encoded_bytes;
    int bytes_per_pixel;
    const ResourceChunk *info;
    unsigned flags;
    inline void create(u32 w, u32 h);
};
struct Entry {
    __declspec(dllexport) Entry();
    int bank_id,image,texture;
    float left, top, right, bottom;
    float height, width;
    float x,y,sx,sy,rotation;
    float x0, y0, x1, y1, h, w, scale_u, scale_v;
};
static_assert(sizeof(Entry) == 0x58);

struct Scripts {
    __declspec(dllexport) int open_archive(const char*);
    int file;char key_name[260],key_stem[260];ResourceChunk *archive;
    Record *originals;
    int texture_count,template_count,sprite_count;
    Entry *entries; u8 **programs; Surface *targets;
    unsigned blocked,load_flags,material_bytes,issued,release_state;
    void prepare_template_slot(int);
    __declspec(dllexport) void f_403d90(Record *instance, int id);
};

static_assert(sizeof(ResourceChunk)==64 && sizeof(Surface)==24 && __builtin_offsetof(Scripts,targets)==0x228);
struct Manager {void repair_transparent_neighbors(Texture*);
    __declspec(dllexport) int load_chunk(Scripts*,int,int,int,ResourceChunk*);
    __declspec(dllexport) Scripts* f_4ce490(Scripts*);
__declspec(dllexport) int f_4ce770(Scripts*,int,ResourceChunk*);};
