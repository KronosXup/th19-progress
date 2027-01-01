#pragma once
struct Vec;
#include "field_types.h"
struct FieldQueue : HookQueue<FieldShot> {
    Hook<FieldShot> *cursor[4];
    int depth;
    void reset(FieldShot *value) {
        head.initialize(value);
        tail=&head;
        depth=0;
        for(auto &slot:cursor) slot=nullptr;
    }
    inline Hook<FieldShot> *first() {
        if (cursor[depth]&&++depth>=4)depth=3;
        auto *node=head.edges.next;
        if(node)cursor[depth]=node->edges.next;
        else cursor[depth]=nullptr;
        return node;
    }
    inline Hook<FieldShot> *next() {
        auto *node=cursor[depth];
        if(node)cursor[depth]=node->edges.next;
        return node;
    }
};
namespace FieldJobs { struct Task; }
struct FieldVolley;
// Original RTTI: TaskInf, with update and draw registrations shared by BulletInf and CardInf.
class TaskInf { public:
    struct FieldOwner {};
    TaskInf() = default;
    explicit TaskInf(FieldOwner);

    virtual ~TaskInf() {}
    virtual void suspend_tasks();
    virtual void resume_tasks();
    unsigned task_flags;
    FieldJobs::Task *update_task, *draw_task;
};
static_assert(sizeof(TaskInf)==16);
struct DropView : TaskInf {
    ~DropView() override;
    __declspec(dllexport) void close();
    __declspec(dllexport) int start_loaded(int seat, Bank *bank);
    FieldShot *current;
    FieldShot *first[6],*last[6];
    int visited;
    float spawn_safe_distance2;
    float bound_width,bound_height;
    u8 to_storage[0x60-0x54];
    std::array<FieldShot,2001> storage;
    inline void fill_free_slots();
    __declspec(dllexport) void reset_field();
    __declspec(dllexport) int emit_volley(const FieldVolley &);
    __declspec(dllexport) int emit_one(const FieldVolley &,int column,int row,float aim);
    std::array<Handle,2001> generations;
    FieldQueue available;
    FieldQueue shots;
    int count,cleared;
    int collected,removed;
    __declspec(noinline) FieldShot *support_40e0d0();
    inline FieldShot *next_shot() {
        auto *node=shots.next();
        return node?node->object:nullptr;
    }
    Bank *items;
    __declspec(dllexport) inline int draw_layer(int layer);
    __declspec(dllexport) inline int draw_layers();
    __declspec(dllexport) int support_4f4c30();
    unsigned bonuses[2];
    int doubled;
    int side;
    DropSide *owner;
    __declspec(dllexport) void support_40e070();
    __declspec(dllexport) FieldShot *support_40e0a0();
    __declspec(noinline) Bank *support_40e210() const;
    __declspec(dllexport) Handle *support_40dd00(Handle *out,int slot) const;
    __declspec(dllexport) void support_40dd20(int slot,unsigned value);
    __declspec(dllexport) FieldShot *erase_star(const Vec *center,float first,float second,float heading,int points,int reward,int limit,int mode);
    __declspec(dllexport) FieldShot *erase_ellipse(const Vec *center,float major,float minor,float heading,int reward,int limit,int mode);
    __declspec(dllexport) FieldShot *erase_sector(const Vec *,float,float,int,int,int,int);
    __declspec(dllexport) FieldShot *erase_at(const Vec *,float,int,int,int);
    __declspec(dllexport) int erase_rect(const Vec *, const Vec *, float heading, int option, int behavior);
};
struct ScreenFlash {
    unsigned header[17];
    int side;
    void initialize();
    void register_tasks(int kind, int frames, int first, int second, int spare, int layer);
};
