#pragma once
#include "clock.h"
using u8 = unsigned char;
using u32 = unsigned;
#include "wrap.inl"
struct Vec {
    float x, y, z;
    __forceinline Vec &operator+=(const Vec &p) {
        x += p.x;
        y += p.y;
        z += p.z;
        return *this;
    }
    Vec() = default;
    __forceinline Vec(float a, float b, float c) : x(a), y(b), z(c) {}
    __declspec(noinline) Vec support_403b40(float size) const;
    __forceinline Vec operator+(const Vec &b) const { return {x + b.x, y + b.y, z + b.z}; }
    __forceinline Vec operator-(const Vec &b) const { return {x - b.x, y - b.y, z - b.z}; }
    __forceinline Vec operator*(float a) const { return {x * a, y * a, z * a}; }
};
struct Pair {
    float x, y;
    __forceinline Pair operator+(const Pair &b) const { return {x + b.x, y + b.y}; }
    __forceinline Pair operator-(const Pair &b) const { return {x - b.x, y - b.y}; }
    __forceinline Pair operator*(float a) const { return {x * a, y * a}; }
};
struct Channels {
    int b, g, r;
    __forceinline Channels operator+(const Channels &v) const { return {b + v.b, g + v.g, r + v.r}; }
    __forceinline Channels operator-(const Channels &v) const { return {b - v.b, g - v.g, r - v.r}; }
    __forceinline Channels operator*(float a) const { return {int(b * a), int(g * a), int(r * a)}; }
};
struct Angle {
    float value;
    Angle() = default;
    explicit Angle(float v) : value(wrap(v)) {}
    __declspec(noinline) Angle distance(const Angle &other) const;
    __declspec(noinline) Angle support_403c80(float v) const;
    __declspec(dllexport) Angle support_403d00(const Angle &v) const;
    __forceinline Angle operator+(const Angle &v) const { return support_403d00(v); }
    __forceinline Angle operator-(const Angle &v) const { return distance(v); }
    __forceinline Angle operator*(float v) const { return support_403c80(v); }
};
struct StageFog {
 float nearZ,farZ,color[4];union {unsigned packed; unsigned char components[4];};
 StageFog()=default;
 StageFog(float n,float f,float blue,float green,float red,float alpha):color{},packed(0){nearZ=n;farZ=f;color[0]=blue;color[1]=green;color[2]=red;color[3]=alpha;for(int index=0;index<4;++index){components[index]=static_cast<unsigned char>(int(color[index]));}}
 StageFog add_fog(const StageFog&v)const{return StageFog(nearZ+v.nearZ,farZ+v.farZ,color[0]+v.color[0],color[1]+v.color[1],color[2]+v.color[2],color[3]+v.color[3]);}
 StageFog& operator+=(const StageFog&v){*this=StageFog(nearZ+v.nearZ,farZ+v.farZ,color[0]+v.color[0],color[1]+v.color[1],color[2]+v.color[2],color[3]+v.color[3]);return *this;}
 StageFog operator-(const StageFog&v)const{return StageFog(nearZ-v.nearZ,farZ-v.farZ,color[0]-v.color[0],color[1]-v.color[1],color[2]-v.color[2],color[3]-v.color[3]);}
 StageFog scale_fog(float v)const{return StageFog(nearZ*v,farZ*v,color[0]*v,color[1]*v,color[2]*v,color[3]*v);}
 StageFog operator+(const StageFog&v)const{return add_fog(v);}
 StageFog operator*(float s)const{return scale_fog(s);}
};

struct View {
    Vec origin;
    Vec target,up,direction,billboard,offset,targetShift;
    float distance;u8 matrices[0x14c-88];Vec jitter[3];StageFog fog;
};
static_assert(__builtin_offsetof(View, direction) == 36 && __builtin_offsetof(View, offset) == 60);
static_assert(sizeof(View)==396);
struct Matrix {
    float m[4][4];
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
struct Credit {
    Vec at;
    union Color {
        unsigned packed;
        struct {
            u8 b, g, r, a;
        } parts;
    } color;
};
static_assert(sizeof(Credit) == 16);
using Position = Credit;
using Color = Credit::Color;
using Timer = Clock;
__forceinline void start(Timer &t, int value = 0) {
    if (!(t.flags & 1)) {
        t.current = 0;
        t.fraction = 0;
        t.slot = 0;
        t.flags |= 1;
    }
    t.current = value;
    t.fraction = float(value);
    t.previous = int(unsigned(value) - 1);
}
__declspec(noinline) float support_4d5e10(int, float, float);
template <typename T> struct Tween {
    T first, last, a, b, current;
    Timer time;
    int frames, method;
    __forceinline T next() {
        if (frames > 0) {
            time++;
            if (time.current >= frames) {
                start(time, frames);
                frames = 0;
            }
        }
        if (!frames) {
            if (method == 7 || method == 17)
                return first;
            return last;
        }
        if (method == 7) {
            first = first + last;
            current = first;
        } else if (method == 17) {
            first = first + b;
            b = b + last;
            current = first;
        } else if (method == 8) {
            float t = time.fraction / float(frames);
            current = first * ((t - 1.f) * (t - 1.f) * (2.f * t + 1.f)) +
                      last * ((3.f - t * 2.f) * (t * t)) + a * ((1.f - t) * (1.f - t) * t) +
                      b * ((t - 1.f) * t * t);
        } else {
            float u = support_4d5e10(method, time.fraction, float(frames));
            current = (last - first) * u + first;
        }
        return current;
    }
};
struct FloatLine : Tween<float> {
    __declspec(dllexport) void support_402bf0(const float &v);
    __declspec(dllexport) void support_402c00(const float &v);
    __declspec(dllexport) void support_402c10(const float &v);
    __declspec(dllexport) void support_402c20(int m);
    __declspec(noinline) float support_402c30();
};
struct SizeLine : Tween<Pair> {
    __declspec(dllexport) Pair support_402dd0();
};
struct RotationLine : Tween<Angle> {
    __declspec(dllexport) Angle support_403000();
};
struct CountLine : Tween<int> {
    __declspec(dllexport) int support_403250();
};
struct ColorLine : Tween<Channels> {
    __declspec(dllexport) Channels support_403410();
};
struct VectorLine : Tween<Vec> {
    __declspec(noinline) void support_407ba0(int n, int, const Vec *p0, const Vec *p1, const Vec *p2,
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

    __declspec(dllexport) Vec support_4037e0();
};
static_assert(sizeof(FloatLine) == 48 && sizeof(SizeLine) == 68 && sizeof(VectorLine) == 88);

struct Timed {
    u8 data[0x1928];
    Timer time;
};
struct Ramp {
    float x, y;
    u8 data[0x200 - 8];
    Color colors[64];
    float angle;
    Timer time;
    int side;
};
struct Contact {
    float x, y;
    u8 data[0xa0 - 8];
    Color colors[20];
    float angle;
    Timer time;
};
struct Trail {
    u8 data[0x300];
    Vec points[16];
    u8 next[0x400 - 0x3c0];
    float angle;
    Timer time;
};
struct Burst {
    u8 data[0x780];
    Vec points[40];
    float velocity, offset;
    u8 next[0xa08 - 0x968];
    float angle;
    Timer time;
    int side;
};
static_assert(sizeof(Timed) == 0x193c && sizeof(Ramp) == 0x31c && sizeof(Contact) == 0x108);
static_assert(sizeof(Trail) == 0x418 && sizeof(Burst) == 0xa24);

struct Bank;
struct Manager;
struct Object;
struct Group;
struct Handle {
    __declspec(noinline) void dispose();
    unsigned v;
    __declspec(dllexport) void support_4cb1e0(int n);
    __declspec(dllexport) void support_4cb500(int code);
    __declspec(dllexport) void signal(int code);
    __declspec(dllexport) int support_4cac70();
    __declspec(dllexport) Vec *support_4caca0(Vec *out);
    __forceinline Object *or_default();
};
template <class T> struct HookQueue;
template <class T> struct Hook {
    T *object;
    struct Neighbors {
        Hook *next;
        Hook *prev;
    };
    Neighbors edges;
    HookQueue<T> *owner;
    __forceinline void initialize(T *target) {
        object = target;
        edges.prev = nullptr;
        edges.next = nullptr;
        owner = nullptr;
    }
    __forceinline void before(Hook *pos) {
        edges.next = pos;
        pos->edges.prev = this;
    }
    __forceinline void reset() {
        if (edges.next) {
            edges.next->edges.prev = edges.prev;
        }
        if (edges.prev) {
            edges.prev->edges.next = edges.next;
        }
        edges.next = nullptr;
        edges.prev = nullptr;
        owner = nullptr;
    }
    __forceinline void detach() {
        if (owner) {
            owner->erase(this);
        } else {
            reset();
        }
    }
    __forceinline void after(Hook *pos) {
        if (pos->edges.next) {
            edges.next = pos->edges.next;
            pos->edges.next->edges.prev = this;
        }
        pos->edges.next = this;
        edges.prev = pos;
    }
};
template <class T> struct HookQueue {
    Hook<T> head;
    Hook<T> *tail;
    __forceinline void erase(Hook<T> *node) {
        if (tail == node) {
            tail = node->edges.prev;
        }
        node->reset();
    }
    __forceinline void append(Hook<T> *node) {
        node->after(tail);
        node->owner = this;
        tail = node;
    }
    __forceinline void prepend(Hook<T> *node) {
        auto *first = head.edges.next;
        if (first) {
            node->edges.next = first;
            head.edges.next->edges.prev = node;
        }
        head.edges.next = node;
        node->edges.prev = &head;
        head.owner = this;
        if (tail == &head) {
            tail = node;
        }
    }
};
using Link = Hook<Object>;
struct LinkPair {
    Link *head;
    Link *tail;
    __forceinline void prepend(Link *n) {
        auto *first = head;
        if (!first)
            tail = n;
        else {
            n->edges.next = first;
            first->edges.prev = n;
        }
        head = n;
    }
    __forceinline void append(Link *n) {
        if (!head)
            head = n;
        else
            n->after(tail);
        // Keep the tail write in the original publication order. This is not a thread synchronization
        // primitive.
        static_cast<Link *volatile &>(tail) = n;
    }
};
struct NumericFields {
    Clock saved;
    int resume;
    int layer, file, other_file, index, script, position;
    Vec pos, angle;
    Vec spin;
    Pair stretch, secondary, grow, pivot;
    float width, height;
    Pair scroll;
    u8 c[12];
    VectorLine path;
    ColorLine color;
    CountLine alpha;
    VectorLine rotate;
    RotationLine phase;
    SizeLine size_a, size_b, slide;
    ColorLine tint;
    CountLine opacity;
    FloatLine pan, tilt;
    float x0, y0, x1, y0_copy;
    float x0_copy, y1, x1_copy, y1_copy;
    float u, v;
    Matrix base, scaled;
    int interrupt;
    int pose_start;
    short script_id;
    u8 e1[2];
    int integers[4];
    float values[4];
    Vec extra;
    int a0, a1;
    float range_0, range_1;
    int modulus;
    Vec offset;
    u8 blue, green, red, alpha_value, blue2, green2, red2, alpha2;
};
struct Switches {
    u8 active, visible, extra_flags, style;
    u8 rotate_dirty, size_dirty, offset_dirty;
    u8 mode;
    u32 flags;
    u8 stop_when_paused;
    u8 style_flags, style_index, flips;
    u8 halted, camera;
    u8 g[0x4cd - 0x4c6];
    u8 viewport, scale;
    u8 other_group;
};
static_assert(sizeof(Switches) == 28);
struct Initial : NumericFields, Switches {
    u8 h0[0x4d8 - 0x4d0];
};
static_assert(sizeof(Initial) == 0x4d8);
struct Object : Initial { __declspec(dllexport) void reset_payload();
    Handle handle;
    unsigned slot;

    Clock main, age;
    Group *list;
    Link node, selected, other_node, children, sibling;
    void *deferred;
    unsigned pending_count;
    Object *parent;
    Object *related;
    float delay;
    void *buffer;
    u32 size;
    unsigned state, options;
    u8 i[0x5b4 - 0x580];
    Matrix rendered;
    unsigned post, update;
    unsigned prepare, on_draw, on_delete, on_signal, on_hit, callback;
    Vec world;
    void *actor_data;
    u8 j2[4];
    Vec combined;
    __forceinline void reset_links() {
        post = 0;
        update = 0;
        prepare = 0;
        on_draw = 0;
        on_delete = 0;
        on_signal = 0;
        on_hit = 0;
        callback = 0;
        state = 0;
        node.initialize(this);
        selected.initialize(this);
        other_node.initialize(this);
        children.initialize(this);
        sibling.initialize(this);
    }
    __declspec(noinline) Vec *screen(Vec *p);
    __declspec(dllexport) Vec *support_404230(Vec *out);

    __declspec(dllexport) __declspec(noinline) void fade(int n, int method, u8 first, u8 last) {
        alpha.frames = n;
        alpha.method = method;
        alpha.first = first;
        alpha.last = last;
        alpha.current = first;
        start(alpha.time);
    }
    template <class T> __forceinline T *create();
    __forceinline void place(const Position *p, int level) {
        world = p->at;
        layer = level;
        viewport = 1;
    }

    __declspec(noinline) float ancestor_delay();
    __declspec(dllexport) int advance();
    __forceinline int execute();
    __declspec(dllexport) Vec *support_405560(Vec *out);
    __declspec(noinline) void support_404cf0();
    __forceinline void signal(int code);
    __declspec(dllexport) void support_403fa0(int code);
    __declspec(dllexport) void support_40b7e0();
    __declspec(dllexport) void support_40b810();
    __declspec(dllexport) void support_40b840();
    __declspec(dllexport) void support_4cb260(Bank *source, int index);
    __declspec(dllexport) void support_4cb280(int index);
    __declspec(dllexport) void support_4bc9a0();
    __declspec(dllexport) void support_4bd4b0();
    __declspec(noinline) float support_404990();
    __declspec(dllexport) Bank *support_4049c0();
    __declspec(noinline) Vec *support_404ae0();
    __declspec(noinline) int *support_4c1400(int *value, unsigned short mask, unsigned index);
    __declspec(dllexport) float *support_4c14c0(float *value, unsigned short mask, unsigned index);
    __declspec(dllexport) int support_4c1600(int code);
    __declspec(noinline) float support_4c1760(float value);
    __declspec(dllexport) void support_4d0b30(int id);
};
static_assert(sizeof(Object) == 0x634);
static_assert(__builtin_offsetof(Object, integers) == 0x460 && __builtin_offsetof(Object, parent) == 0x564);
static_assert(__builtin_offsetof(Object, modulus) == 0x49c &&
              __builtin_offsetof(Object, rendered) == 0x5b4);
struct ResourceChunk {
    unsigned version;unsigned short sprite_count,script_count,reserved,width,height,format;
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

struct ViewRect {unsigned x,y,width,height;float near_z,far_z;};
struct ScreenRegions {ViewRect active;int layer,x,y;ViewRect main,left,right;};
struct GraphicsSystem {u8 before[8];RenderDevice *device;u8 parts[0xec-12];unsigned format;u8 toRegions[0x6cc-0xf0];ScreenRegions regions;};
static_assert(__builtin_offsetof(GraphicsSystem,regions)==0x6cc);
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
struct Bank {
    __declspec(dllexport) int open_archive(const char *name);
    void prepare_template_slot(int id);
    inline void install(Object *o, int id);
    __declspec(dllexport) void support_403f70(Object *o, int id);
    int number;
    char key_name[260], key_stem[260];
    union {int count;ResourceChunk *archive;};
    Object *originals;
    int texture_count,template_count,reserved;
    Entry *entries;
    __declspec(dllexport) void support_4cd7b0(int index, const Entry *value);
    u8 **scripts;
    Surface *targets;
    unsigned blocked;unsigned unknown230,material_bytes;
    __declspec(dllexport) __declspec(noinline) void instantiate_overlay(Object *, int);
    unsigned issued,tail23c;
    __declspec(dllexport) Handle *support_4d0770(Handle *out, int id, Object *origin, unsigned flags);
    __declspec(dllexport) Handle *support_4d09b0(Handle *out, int id, Object *origin, unsigned flags);
    __declspec(dllexport) int support_4c1b10(Object *o, int id);
    void support_403d90(Object *o, int id);
    __declspec(noinline) Handle *support_4cb960(Handle *out, int resource, int id, const Vec *at, float angle,
                                          int layer, unsigned flags, Object **direct);
    __declspec(dllexport) Handle *support_405530(Handle *out, int resource, int id, int layer, int unused);

    __declspec(dllexport) int support_4c1c20(Object *o, int n);
};

struct Slot : Object {
    Link available;
    unsigned char occupied;
    u8 spare[3];
    unsigned original_index;
};
static_assert(sizeof(Slot) == 0x64c && __builtin_offsetof(Slot, available) == 0x634);
struct Group {
    __declspec(dllexport) void support_4cccc0();
    __declspec(dllexport) void support_4cce00();
    LinkPair first, second;
    u8 more[0x10];
    __forceinline void attach(Object *o, LinkPair &p, bool back);
    __declspec(dllexport) Handle *support_4cbd70(Handle *out, Object *o);
    __declspec(dllexport) Handle *support_4cbe00(Handle *out, Object *o);
    __declspec(dllexport) Handle *support_4cbea0(Handle *out, Object *o);
    __declspec(dllexport) Handle *support_4cbf30(Handle *out, Object *o);
};
static_assert(sizeof(Bank)==0x240);
struct Manager {
    __declspec(dllexport) Bank *open_bank(int,const char *);
    __declspec(dllexport) Bank *open_synchronous_bank(int,int);
    __declspec(dllexport) int preload_texture(Bank*,int,ResourceChunk*);
    __declspec(dllexport) int load_chunk(Bank*,int,int,int,ResourceChunk*);
    void repair_transparent_neighbors(Texture*);
    __declspec(dllexport) Bank *pump_resources(Bank *);
    void choose_layer(int layer, int player);
    void draw_reward(Object *);
    __declspec(noinline) void flag_tree(Object *);
    u8 head[0xb4];
    unsigned installs;
    u8 more_head[0xd4 - 0xb8];
    unsigned submitted;
    Object fallback;
    int cached;
    __declspec(noinline) void support_4cb830(Handle h, int code);
    __declspec(noinline) void support_4cb7a0(Handle h, int code);
    __declspec(dllexport) int support_4ccc10();
    __declspec(dllexport) int support_4ccd60();
    int pool;
    Group sets[2];
    Slot slots[65536];
    u8 gap[0x18];
    Link available;
    u8 pad[4];
    __declspec(dllexport) void support_4ccaf0(Object *o, Link *retired);
    Bank *resources[256];
    u8 tail[0x8200f7c - 0x64c0b80];
    unsigned epoch;
    __declspec(dllexport) Bank *support_4049a0(int n);
    __declspec(noinline) Object *lookup(Handle h);
    __forceinline Object *find_now(Handle h);
    __forceinline Handle *issue(Handle *out, Object *o);
    __declspec(noinline) Object *take();
};
extern "C" {
extern float magnification;
extern int view_offsets[4];
}
static_assert(__builtin_offsetof(Manager, resources) == 0x64c0780 &&
              __builtin_offsetof(Manager, available) == 0x64c076c);
static_assert(__builtin_offsetof(Manager, epoch) == 0x8200f7c && __builtin_offsetof(Bank, issued) == 0x238);
static_assert(__builtin_offsetof(Object, node) == 0x50c && __builtin_offsetof(Object, children) == 0x53c);

extern "C" {
extern const Matrix identity;
extern Manager *animation;
extern View view;
}

static_assert(__builtin_offsetof(Object, saved) == 0 && __builtin_offsetof(Object, position) == 0x2c);
static_assert(__builtin_offsetof(Object, interrupt) == 0x454 &&
              __builtin_offsetof(Object, active) == 0x4b4);
static_assert(__builtin_offsetof(Object, flags) == 0x4bc && __builtin_offsetof(Object, halted) == 0x4c4);
static_assert(__builtin_offsetof(Object, main) == 0x4e0 && __builtin_offsetof(Object, age) == 0x4f4);
static_assert(__builtin_offsetof(Object, delay) == 0x56c && __builtin_offsetof(Object, update) == 0x5f8);
static_assert(__builtin_offsetof(Bank, scripts) == 0x224);

static_assert(__builtin_offsetof(Object, buffer) == 0x570 && __builtin_offsetof(Object, world) == 0x614 &&
              __builtin_offsetof(Object, alpha) == 0x140);

struct SecondaryResources {
    u8 prefix[0x197b8];
    Bank *defaultBank;
};
extern "C" SecondaryResources *secondary_resources;
static_assert(__builtin_offsetof(Object, path) == 0x90 && __builtin_offsetof(Object, phase) == 0x1c8 &&
              __builtin_offsetof(Object, pan) == 0x34c && __builtin_offsetof(Object, u) == 0x3cc &&
              __builtin_offsetof(Object, callback) == 0x610);

static_assert(__builtin_offsetof(Object, script_id) == 0x45c);

static_assert(__builtin_offsetof(Object, pose_start) == 0x458);
struct Panel {
    Object objects[4];
    u8 a[0x1928 - 4 * 0x634];
    Clock timer;
    u8 b[0x1f04 - 0x193c];
    int layout, frame, active;
};
struct PanelOwner {
    u8 data[16];
    Bank *effects;
    int context;
    Bank *scripts;
};
using Action = int(__cdecl *)(Object *, int);
__declspec(dllexport) int __cdecl support_4dbe90(Object *o, int code);
__declspec(dllexport) int __cdecl support_4da890(Object *o, int code);
extern "C" {

extern Action const actions[6];
}
static_assert(__builtin_offsetof(Manager, fallback) == 0xd8 &&
              __builtin_offsetof(Object, on_delete) == 0x604);

#include "loot.h"
