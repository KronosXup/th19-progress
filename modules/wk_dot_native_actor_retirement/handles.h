#pragma once
using u8 = unsigned char;
using u32 = unsigned;
struct Object;
struct Anm;
struct Group;
struct Vec {
    float x, y, z; Vec operator+(const Vec &o)const{return{x+o.x,y+o.y,z+o.z};}
};
struct Handle {
    u32 v;
    __declspec(dllexport) void mark_visible();
    inline Object *resolve(Anm *manager);
    __declspec(dllexport) int f_40e220();
    __declspec(dllexport) Object *f_4cac40();
    __declspec(dllexport) u8 f_4cae60();
    __declspec(dllexport) void f_4cae90(u32 color);
    __declspec(dllexport) Object *f_4caed0(int id, int skip);
    __declspec(dllexport) Handle *f_4cafa0(Handle *out, int id, int mode);
    __declspec(dllexport) Object *f_4d0990();
};
struct Link {
    Object *object;
    Link *next, *prev;
    void *owner;
    __forceinline void initialize(Object *target) {
        object = target;
        prev = nullptr;
        next = nullptr;
        owner = nullptr;
    }
    __forceinline void after(Link *pos) {
        if (pos->next) {
            next = pos->next;
            pos->next->prev = this;
        }
        pos->next = this;
        prev = pos;
    }
    __forceinline void before(Link *pos) {
        next = pos;
        pos->prev = this;
    }
};
struct Pair {
    Link *head;
    Link *tail;
    __forceinline void prepend(Link *n) {
        auto *first = head;
        if (!first)
            tail = n;
        else {
            n->next = first;
            first->prev = n;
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
struct ImageEntry {
    u8 data[0x58];
};
struct VisualBank { Handle *create(Handle*,int,int,const Vec*,float,int,unsigned,Object**); };
struct Resource {
    u8 data[0x220];
    ImageEntry *entries;
};
struct Object {
    u8 a[0x18];
    int layer;
    int parent_file, file, item;
    int script, pc;
    Vec pos;
    u8 c[8];
    float heading;
    u8 d[0xc];
    float offset_x,offset_y,scale_x,scale_y;
    u8 before_extra[0x74-0x64]; float extra_x,extra_y; u8 e[0x45c-0x7c];
    short identifier;
    u8 f[0x4ac - 0x45e];
    unsigned color;
    u8 meta[4];
    u8 enabled;
    bool visible;
    u8 g[2];
    bool changed;
    bool scale_dirty;
    u8 before_flags[2]; unsigned visual_flags; u8 h[0x4cc-0x4c0];
    u8 attachment_mode;
    u8 layer_info[0x4d8 - 0x4cd];
    Handle handle;
    unsigned short slot;
    u8 i[0x508 - 0x4de];
    Group *list;
    Link node;
    Link selected;
    u8 j[0x53c - 0x52c];
    Link children;
    u8 before_visual_parent[0x564-0x54c]; Object *visual_parent; void *other_parent;
    float host_slowdown;
    Handle *attached;
    int other;
    int state;
    u8 l[0x614 - 0x57c];
    Vec vector;
    u8 m[0x644 - 0x620];
    unsigned char active;
    u8 tail[7];
    void retire_tree(); float world_scale_x()const; float world_scale_y()const;
    __declspec(dllexport) Object *child(int id, int skip);
    void f_4caec0(float angle);
};
static_assert(sizeof(Object) == 0x64c && __builtin_offsetof(Object, slot) == 0x4dc);
static_assert(__builtin_offsetof(Object, heading) == 0x44 && __builtin_offsetof(Object, children) == 0x53c);
struct Group {
    Pair first, second;
    Link selected;
    __declspec(dllexport) int f_4cc840(int layer);
    __declspec(dllexport) int f_4cc8e0(int layer);
};
struct Anm {
    __declspec(dllexport) void mark_tree_state(Object *);
    u8 a[0x710];
    int pool;
    Group sets[2];
    Object slots[65536];
    __declspec(noinline) Object *lookup(Handle h);
    __forceinline Object *resolve(Handle h);
};
extern "C" Anm *animation;
static_assert(__builtin_offsetof(Object, color) == 0x4ac && __builtin_offsetof(Object, pc) == 0x2c);
static_assert(__builtin_offsetof(Object, attached) == 0x570 && __builtin_offsetof(Anm, slots) == 0x754);

static_assert(__builtin_offsetof(Object, host_slowdown) == 0x56c &&
              __builtin_offsetof(Object, attachment_mode) == 0x4cc);
