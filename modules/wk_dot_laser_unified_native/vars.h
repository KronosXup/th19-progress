#pragma once
#include "clock.h"
using u8 = unsigned char;
using u32 = unsigned;
#include "wrap.inl"
struct Vec {
    static const Vec origin;
    Vec *clear();
    __declspec(dllexport) float __vectorcall length_xy() const;
    __declspec(dllexport) float __vectorcall angle_xy() const;
    float x, y, z;
    inline Vec &operator+=(const Vec &p) {
        x += p.x;
        y += p.y;
        z += p.z;
        return *this;
    }
    Vec() = default;
    inline Vec(float a, float b, float c) : x(a), y(b), z(c) {}
    __declspec(noinline) int support_4edf20(float horizontal,float vertical) const;
    int beyond_sprite(float width,float height) const;
    int beyond_spawn(float width,float height) const;
    static int beyond_field(const Vec &point,float margin_x,float margin_y,float width,float height);
    void support_413d10(float width,float height);
    __declspec(noinline) Vec support_403b40(float size) const;
    __declspec(noinline) Vec support_407350(float divisor) const;
    __declspec(noinline) float support_4073b0() const;
    __declspec(dllexport) Vec support_404a20(const Vec &v);
    __declspec(noinline) float __fastcall squared_range(const Vec &) const;
    inline Vec operator+(const Vec &b) const { return {x + b.x, y + b.y, z + b.z}; }
    inline Vec operator-(const Vec &b) const { return {x - b.x, y - b.y, z - b.z}; }
    inline Vec operator*(float a) const { return {x * a, y * a, z * a}; }
};
struct Pair {
    float x, y;
    __declspec(dllexport) static float __vectorcall dot(const Pair &direction,const Pair &offset);
    __declspec(dllexport) float __vectorcall cross(const Pair &other) const;
    __declspec(dllexport) void __vectorcall normalized_from(const Pair &other);
    __declspec(noinline) float __fastcall bearing_to(const Pair &other) const;
    inline Pair operator+(const Pair &b) const { return {x + b.x, y + b.y}; }
    inline Pair operator-(const Pair &b) const { return {x - b.x, y - b.y}; }
    inline Pair operator*(float a) const { return {x * a, y * a}; }
};
struct Channels {
    int b, g, r;
    Channels() = default;
    inline Channels(int blue, int green, int red) : b(blue), g(green), r(red) {}
    inline Channels operator+(Channels v) const { return {b + v.b, g + v.g, r + v.r}; }
    friend inline Channels operator-(Channels a, const Channels &v) { return {a.b - v.b, a.g - v.g, a.r - v.r}; }
    friend inline Channels operator*(Channels v, float scale) { return {int(v.b * scale), int(v.g * scale), int(v.r * scale)}; }
};
struct Angle {
    float value;
    Angle() = default;
    Angle* add(float delta) {value=wrap(value+delta);return this;}
    explicit Angle(float v) : value(wrap(v)) {}
    __declspec(noinline) Angle distance(const Angle &other) const;
    __declspec(noinline) Angle support_403c80(float v) const;
    __declspec(dllexport) Angle support_403d00(const Angle &v) const;
    inline Angle operator+(const Angle &v) const { return support_403d00(v); }
    inline Angle operator-(const Angle &v) const { return distance(v); }
    inline Angle operator*(float v) const { return support_403c80(v); }
};
struct View {
    Vec origin;
    u8 a[24];
    Vec direction;
    u8 b[12];
    Vec offset;
};
static_assert(__builtin_offsetof(View, direction) == 36 && __builtin_offsetof(View, offset) == 60);
struct Matrix {
    float m[4][4];
};
struct Entry {
    u8 a[8]; int texture_id; u8 texture_tail[16];
    float height, width;
    u8 b[20];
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
    static inline T shifted(T pos, const T &delta) {
        return pos + delta;
    }
    __forceinline T next() {
        if (frames > 0) {
            time++;
            if (time.current >= frames) {
                start(time, frames);
                frames = 0;
                return method == 7 || method == 17 ? first : last;
            }
        } else if (!frames) {
            return method == 7 || method == 17 ? first : last;
        }
        if (method == 7) {
            first = shifted(first, last);
            current = first;
        } else if (method == 17) {
            first = shifted(first, b);
            b = b + last;
            current = first;
        } else if (method == 8) {
            float t = time.fraction / float(frames);
            const float from_weight = ((t - 1.f) * (t - 1.f) * (2.f * t + 1.f));
            const float to_weight = ((3.f - t * 2.f) * (t * t));
            const float first_slope = ((1.f - t) * (1.f - t) * t);
            const float last_slope = ((t - 1.f) * t * t);
            current = first * from_weight + last * to_weight + a * first_slope + b * last_slope;
        } else {
            float u = support_4d5e10(method, time.fraction, float(frames));
            current = (last - first) * u + first;
        }
        return current;
    }
};

struct FloatLine : Tween<float> {
    void start_growing(int frames,float from,float target);
    void begin_range(const int& duration,float from,float target) {
        frames=duration;
        method=4;
        first=from;
        current=first;
        last=target;
    }

    void prepare_new() {
        time.previous=0; time.current=0; time.fraction=0; time.slot=0;
        first=0; last=0; a=0; b=0; current=0; time.flags=0; frames=0; method=0;
    }
    __declspec(dllexport) void support_402bf0(const float &v);
    __declspec(dllexport) void support_402c00(const float &v);
    __declspec(dllexport) void support_402c10(const float &v);
    __declspec(dllexport) void support_402c20(int m);
    float support_402c30();
};
struct BombScale : FloatLine {
    BombScale() { prepare_new(); }
};
static_assert(sizeof(BombScale)==sizeof(FloatLine));
struct SizeLine : Tween<Pair> {
    __declspec(dllexport) void begin_transition(int n,int mode,const Pair *src,const Pair *dst);
    __declspec(dllexport) Pair support_402dd0();
};
struct RotationLine : Tween<Angle> {
    __declspec(dllexport) Angle support_403000();
};
struct CountLine : Tween<int> {
    __declspec(dllexport) int support_403250();
};
struct ColorLine : Tween<Channels> {
    __declspec(noinline) ColorLine *reset_channels() {
        first.b = 0;  first.g = 0;  first.r = 0;
        last.b = 0;   last.g = 0;   last.r = 0;
        a.b = 0;      a.g = 0;      a.r = 0;
        b.b = 0;      b.g = 0;      b.r = 0;
        current.b = 0; current.g = 0; current.r = 0;
        time.previous = 0; time.current = 0; time.fraction = 0;
        time.slot = 0; time.flags = 0; frames = 0; method = 0;
        return this;
    }

    __declspec(dllexport) Channels support_403410();
};
struct VectorLine : Tween<Vec> {
    __declspec(dllexport) VectorLine *support_405100() {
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
    unsigned v;
    __declspec(dllexport) void support_4cb1e0(int n);
    __declspec(dllexport) void support_40a460();
    __declspec(dllexport) void support_4080e0();
    __declspec(dllexport) int support_40e220();
    __declspec(dllexport) Object *support_4d0990();
    __declspec(dllexport) void support_4cb3d0();
    __declspec(dllexport) void support_4cb500(int code);
    __declspec(dllexport) void signal(int code);
    __declspec(dllexport) int support_4cac70();
    __declspec(dllexport) Vec *support_4caca0(Vec *out);
    inline Object *or_default();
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
    inline void initialize(T *target) {
        object = target;
        edges.prev = nullptr;
        edges.next = nullptr;
        owner = nullptr;
    }
    __forceinline void before(Hook *pos) {
        edges.next = pos;
        pos->edges.prev = this;
    }
    inline void reset() {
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
    inline void detach() {
        if (owner) {
            owner->erase(this);
        } else {
            reset();
        }
    }
    inline void after(Hook *pos) {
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
    inline void erase(Hook<T> *node) {
        if (tail == node) {
            tail = node->edges.prev;
        }
        node->reset();
    }
    inline void append(Hook<T> *node) {
        node->after(tail);
        node->owner = this;
        tail = node;
    }
    inline void prepend(Hook<T> *node) {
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
    Vec auxiliary;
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
    u8 contact_flag;
    u8 g[0x4cc - 0x4c7];
    u8 orient_to_path;
    u8 viewport, scale;
    u8 other_group;
};
static_assert(sizeof(Switches) == 28);
struct Initial : NumericFields, Switches {
    Initial *initialize_fields();
    unsigned extra0, extra1;
    Initial();
};
static_assert(sizeof(Initial) == 0x4d8);
struct Object : Initial {
    Object();
    void reset_animation_state();
    __declspec(noinline) void release_vm_storage() noexcept;
    Handle handle;
    unsigned slot;

    Clock main, age;
    Group *list;
    Link node, selected, relations[2], sibling;
    void *deferred;
    unsigned pending_count;
    Object *parent;
    Object *related;
    float delay;
    void *buffer;
    u32 size;
    unsigned state, options;
    unsigned short kind;
    Vec corners[4];
    Matrix rendered;
    unsigned post, update;
    unsigned prepare, on_draw, on_delete, on_signal, on_hit, callback;
    Vec world;
    union { Pair anchor; void *actor_data; };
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
        relations[0].initialize(this);
        relations[1].initialize(this);
        sibling.initialize(this);
    }
    Vec *support_404050(Vec *p);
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
    __declspec(dllexport) Vec *support_405560(Vec *out);
    __declspec(noinline) void support_404cf0();
    inline void set_rotation(float radians) {
        angle.z = radians;
        rotate_dirty = 1;
    }
    inline void signal(int code);
    __declspec(dllexport) inline void support_40cdb0(int code);
    __declspec(dllexport) void support_403fa0(int code);
    __declspec(dllexport) void support_40b7e0();
    __declspec(dllexport) void support_40b810();
    __declspec(dllexport) void support_40e160(int frames,int mode,const Vec *from,const Vec *to);
    __declspec(dllexport) void support_40b840();
    __declspec(dllexport) void support_4cb260(Bank *source, int index);
    __declspec(dllexport) void support_4cb280(int index);
    void support_4bc9a0();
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
struct Bank {
    inline void install(Object *o, int id);
    __declspec(dllexport) void support_403f70(Object *o, int id);
    int number;
    u8 prefix[0x20c - 4];
    int count;
    const Object *originals;
    u8 mid[12];
    const Entry *entries;
    u8 **scripts;
    struct TextureTarget; TextureTarget *targets;
    unsigned blocked;
    u8 rest[8];
    __declspec(dllexport) void support_4c19c0(Object *, int);
    unsigned issued;
    __declspec(dllexport) Handle *support_4d0770(Handle *out, int id, Object *origin, unsigned flags);
    __declspec(dllexport) Handle *support_4d09b0(Handle *out, int id, Object *origin, unsigned flags);
    __declspec(dllexport) int support_4c1b10(Object *o, int id);
    void support_403d90(Object *o, int id);
    __declspec(noinline) Handle *support_4cb960(Handle *out, int resource, int id, const Vec *at, float angle,
                                          int layer, unsigned flags, Object **direct);
    __declspec(dllexport) Handle support_40a490(const char *resource,int id,const Vec *at,float angle,int layer,Object **direct);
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
struct CurveVertex { Vec position; float rhw; unsigned color; float u,v; };
static_assert(sizeof(CurveVertex)==28);
struct Manager {
    int render_object(Object *object);
    int render_strip(Object *,CurveVertex *,int);
    void bind_curve_texture(Object *);
    void prepare_curve_material(Object *);
    void apply_curve_stage(u8);
    u8 material_stage_mode; u8 head[0xb4-1];
    unsigned installs;
    u8 before_material_prepared[4];unsigned material_prepared;unsigned rendered;struct Extent {int x,y;} clip;float offset_x,offset_y;
    unsigned submitted;
    Object fallback;
    int cached;
    __declspec(noinline) void support_4cb710(Object *object);
    __declspec(dllexport) void support_40a6e0(int side);
    __declspec(noinline) void support_4cb830(Handle h, int code);
    __declspec(noinline) void support_4cb7a0(Handle h, int code);
    __declspec(dllexport) int support_4ccc10();
    __declspec(dllexport) int support_4ccd60();
    void invalidate_bank(const Bank *);
    int pool;
    Group sets[2];
    Slot slots[65536];
    u8 gap[0x18];
    Link available;
    u8 pad[4];
    __declspec(dllexport) void support_4ccaf0(Object *o, Link *retired);
    Bank *resources[256];
    u8 to_material_cache[0x64c0efc-0x64c0b80]; int cached_texture_id;
    u8 material_state,material_stage1,material_stage2,material_stage3; u8 material_reserved[2];
    u8 material_filter,material_wrap_u,material_wrap_v;u8 material_cache_end[3];void *material_cached_texture;
    u8 before_primitives[0x64c0f64-0x64c0f10];unsigned primitives;u8 to_cursor[0x80c0f68-0x64c0f68];void *write_cursor,*draw_start;u8 to_epoch[0x8200f7c-0x80c0f70];__declspec(dllexport) void flush_vertices();
    unsigned epoch;
    __declspec(dllexport) Bank *support_4049a0(int n);
    __declspec(noinline) Object *lookup(Handle h);
    __forceinline Object *find_now(Handle h);
    __forceinline Handle *issue(Handle *out, Object *o);
    Object *support_4cacd0();
};
extern "C" {
extern float magnification;
extern int view_offsets[4];
}
static_assert(__builtin_offsetof(Manager, resources) == 0x64c0780 &&
              __builtin_offsetof(Manager, available) == 0x64c076c);
static_assert(__builtin_offsetof(Manager, epoch) == 0x8200f7c && __builtin_offsetof(Bank, issued) == 0x238);
static_assert(__builtin_offsetof(Object, node) == 0x50c && __builtin_offsetof(Object, relations) + sizeof(Link) == 0x53c);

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
    Bank *banks[3];
    inline Bank *effects() const { return banks[0]; }
    inline Bank *scripts() const { return banks[2]; }
};
using Action = int(__cdecl *)(Object *, int);
__declspec(dllexport) int __cdecl support_4dbe90(Object *o, int code);
__declspec(dllexport) int __cdecl support_4da890(Object *o, int code);
extern "C" {

extern Action const actions[6];
}
static_assert(__builtin_offsetof(Manager, fallback) == 0xd8 &&
              __builtin_offsetof(Object, on_delete) == 0x604);

static_assert(__builtin_offsetof(PanelOwner,banks)==16 && sizeof(PanelOwner)==0x1c);

static_assert(__builtin_offsetof(Object,kind)==0x580 && __builtin_offsetof(Object,corners)==0x584);
static_assert(__builtin_offsetof(Object,rendered)==0x5b4 && __builtin_offsetof(Object,anchor)==0x620);
