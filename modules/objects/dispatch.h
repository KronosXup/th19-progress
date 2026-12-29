#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Object;
struct Panel;
struct Matrix {
    float m[4][4];
};
struct Entry {
    u8 a[28];
    float height, width;
    u8 b[20];
    float x0, y0, x1, y1, h, w, scale_u, scale_v;
};
static_assert(sizeof(Entry) == 0x58);
struct Bank;
struct Vec;

struct Handle {
    __declspec(dllexport) void set_pose(int index);
    __declspec(dllexport) void set_position(const Vec *point);
    __declspec(dllexport) void f_4cb500(int code);
    __declspec(dllexport) void signal(int code);
    u32 v;
};
struct Link {
    Object *object;
    Link *next, *previous;
    void *owner;
    __forceinline void reset(Object *p) {
        object = p;
        previous = nullptr;
        next = nullptr;
        owner = nullptr;
    }
};
struct Timer {
    int previous, current;
    float fraction;
    unsigned slot, flags;
    __forceinline void add(float amount);
};
struct Vec {
    float x, y, z;
    Vec() = default;
    __forceinline Vec(float a, float b, float c) : x(a), y(b), z(c) {}
};
struct Initial {
    u8 a[0x18];
    int layer, file, other_file, index, script, cursor;
    Vec pos, angle;
    u8 b[0x74 - 0x48];
    float width, height;
    u8 c[0x3ac - 0x7c];
    float x0, y0, x1, y0_copy;
    float x0_copy, y1, x1_copy, y1_copy;
    u8 pre_matrix[8];
    Matrix base, scaled;
    int interrupt;
    u8 d[0x4bc - 0x458];
    u32 flags;
    u8 e[0x4cd - 0x4c0];
    u8 viewport, scale_class;
    u8 f[9];
};
static_assert(sizeof(Initial) == 0x4d8);
struct Object {
    Initial initial;
    Handle handle;
    u32 slot;
    Timer first, second;
    void *group;
    Link links[5];
    u8 more[8];
    Object *parent, *related;
    float delay;
    Panel *panel;
    u8 other[4];
    int state;
    u8 extra[0x5b4 - 0x57c];
    Matrix rendered;
    struct Callbacks {
        unsigned a, update, c, d, action, f, g, h;
    } callbacks;
    Vec vector;
    u8 tail[0x14];
    __forceinline void reset_links() {
        callbacks.a = 0;
        callbacks.update = 0;
        callbacks.c = 0;
        callbacks.d = 0;
        callbacks.action = 0;
        callbacks.f = 0;
        callbacks.g = 0;
        callbacks.h = 0;
        state = 0;
        links[0].reset(this);
        links[1].reset(this);
        links[2].reset(this);
        links[3].reset(this);
        links[4].reset(this);
    }
    __declspec(dllexport) void f_4cb260(Bank *, int index);
    __declspec(dllexport) void f_4cb280(int index);
    __forceinline void signal(int code);
    __declspec(dllexport) void f_403fa0(int code);
    __declspec(noinline) float inherited_delay();
    __declspec(noinline) int advance();
};
static_assert(sizeof(Object) == 0x634 && __builtin_offsetof(Object, links) == 0x50c);
static_assert(__builtin_offsetof(Object, delay) == 0x56c && __builtin_offsetof(Object, callbacks) == 0x5f4);
struct Panel {
    Object objects[4];
    u8 a[0x1928 - 4 * 0x634];
    Timer timer;
    u8 b[0x1f04 - 0x193c];
    int layout, frame, active;
};
struct Scripts {
    u8 reserved[0x210];
    const Object *originals;
    __declspec(noinline) void copy(Object *o, int index);
    __forceinline void install(Object *o, int index);
    __declspec(dllexport) void f_403f70(Object *o, int index);
};
struct PanelOwner {
    u8 a[0x18];
    Scripts *scripts;
};
struct Slot : Object {
    Link pool;
    u8 active;
    u8 extra_byte[3];
    unsigned number;
};
struct List {
    Link *head, *tail;
};
struct Group {
    List first, second;
    u8 extra[16];
};
struct Bank {
    int id;
    u8 header[0x208];
    int count;
    u8 mid[16];
    const Entry *entries;
    __declspec(noinline) __declspec(dllexport) int f_4c1c20(Object *o, int n);
};
extern "C" const Matrix identity;
static_assert(__builtin_offsetof(Bank, entries) == 0x220);
struct Anm {
    u8 prefix[0x714];
    Group sets[2];
    Slot slots[65536];
    u8 between[44];
    Bank *resources[256];
    __declspec(noinline) Object *lookup(Handle h);
    __declspec(noinline) void f_4cb830(Handle h, int code);
    __declspec(noinline) void f_4cb7a0(Handle h, int code);
};
static_assert(sizeof(Slot) == 0x64c && __builtin_offsetof(Anm, slots) == 0x754);
using Action = int(__cdecl *)(Object *, int);
__declspec(dllexport) int __cdecl f_4dbe90(Object *o, int code);
__declspec(dllexport) int __cdecl f_4da890(Object *o, int code);
extern "C" {
extern float *speed_slots[];
extern float speed_rate;
extern PanelOwner *panel_owner;
extern Anm *animation;
extern Action const actions[6];
__declspec(noreturn) void __cdecl unsupported_script();
}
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

static_assert(__builtin_offsetof(Anm, resources) == 0x64c0780);
