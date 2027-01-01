#pragma once
#include "laser_base.h"
#include "area_platform.h"
struct Chain:HookQueue<Laser> {
    Chain() {head.object=nullptr;head.edges.next=nullptr;head.edges.prev=nullptr;head.owner=nullptr;reset_for(nullptr);}
    Node *next[4];
    int depth;
    inline Node *begin() {
        if (next[depth] && ++depth >= 4)
            depth = 3;
        int index = depth;
        Node *first = head.edges.next;
        if (first)
            next[index] = first->edges.next;
        else
            next[index] = nullptr;
        return first;
    }
    inline Node *advance() {
        int index = depth;
        Node *p = next[index];
        if (p)
            next[index] = p->edges.next;
        return p;
    }
    __declspec(dllexport) void reset_for(LaserInf *controller) {
        head.initialize(reinterpret_cast<LaserDataInf *>(controller));tail=&head;depth=0;
        fill_slots(next,static_cast<Node *>(nullptr));
    }
    inline void finish() {
        next[depth] = nullptr;
        if (depth > 0)
            --depth;
    }
};
struct LaserPool {
    LaserHitbox *allocate_hitbox(const char* description);
    LaserInf *allocate_manager(const char *diagnostic);
    void remove_task(TaskInf *task);
    __declspec(noinline) Laser *infinite(const char *description);
    Laser *curve(const char *description);
    Laser *beam(const char *description);
};
class LaserInf;
extern "C" {
    extern LaserPool *field_laser_pool;
    extern const char field_infinite_label[], field_curve_label[], field_beam_label[];
    Laser *__stdcall field_new_line(LaserInf *);
}
class LaserInf : public TaskInf { public:
    __declspec(dllexport) LaserInf();
    ~LaserInf() override;
    __declspec(dllexport) void reset_round();
    __declspec(dllexport) int enter_field(int seat);
    __declspec(dllexport) static LaserInf* __fastcall create_field(int seat);
    Chain active;
    int count, serial;
    Vec position, dimensions;
    Bank *images; int grid_y,side; DropSide *field_side;
    __declspec(dllexport) int draw_lasers();
    __declspec(dllexport) int update_lasers();
    __declspec(dllexport) void detach(Laser *obj);
    void register_tasks();
    int __declspec(dllexport) create(int type, void *parameters);
    void __declspec(dllexport) attach(Laser *p) {
        auto &node=p->link;
        node.object=p;node.edges.prev=nullptr;node.edges.next=nullptr;node.owner=nullptr;
        active.prepend(&node);
        ++count;
    }
    template<class Parameters> void create_from(bool infinite,Parameters &params) {
        if (count>=512)return;
        serial=int(unsigned(serial)+1u);
        if (serial<0x10000)serial=0x10000;
        Laser *p=infinite?field_laser_pool->infinite(field_infinite_label):field_new_line(this);
        if (p) {
            p->serial=serial;
            if(p->initialize(&params)>=0)attach(p);
        }
    }
    __declspec(noinline) int support_530c60(const Vec *pt, float radius, int mode, int arg) {
        Node *p = active.begin();

        int total = 0;
        position = *pt;
        while (p) {
            auto *l = static_cast<Laser *>(p->object);
            if (l->state != 1)
                total += l->contact(pt, radius, mode, arg);
            p = active.advance();
        }
        active.finish();
        return total;
    }

    __declspec(noinline) int support_530180(const Vec *point, float a, float b, float c, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        while (node) {
            auto *laser = static_cast<Laser *>(node->object);
            if (laser->state != 1)
                total += laser->contact15(point, a, b, c, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
    __declspec(noinline) int support_530250(const Vec *point, float a, float b, float c, int n, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        while (node) {
            auto *laser = static_cast<Laser *>(node->object);
            if (laser->state != 1)
                total += laser->contact16(point, a, b, c, n, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
    __declspec(noinline) int support_530320(const Vec *point, float a, float b, int n, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        while (node) {
            auto *laser = static_cast<Laser *>(node->object);
            if (laser->state != 1)
                total += laser->contact13(point, a, b, n, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
    __declspec(noinline) int rectangle(const Vec *point, const Vec *size, float angle, int mode, int arg) {
        Node *node = active.begin();
        int total = 0;
        position = *point;
        dimensions = *size;
        while (node) {
            auto *laser = static_cast<Laser *>(node->object);
            if (laser->state != 1 && (laser->field & 1))
                total += laser->contact11(point, size, angle, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
};
