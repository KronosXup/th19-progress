template <class T,unsigned N> inline void fill_slots(T (&items)[N],const T &value);
class LaserInf;
class LaserDataInf;using Laser=LaserDataInf;using Node=Hook<LaserDataInf>;
#include "laser_motion.h"
extern "C" void *__cdecl memcpy(void *, const void *, unsigned);
struct LaserCommandMask {
    unsigned low,high;
    unsigned long long get() const { unsigned long long v;memcpy(&v,this,8);return v; }
    void toggle(unsigned long long b){auto v=get()^b;memcpy(this,&v,8);}
    void enable(unsigned long long bits){auto v=get()|bits;memcpy(this,&v,sizeof(v));}
    void clear(unsigned long long bits) {
        unsigned long long active;
        memcpy(&active,this,sizeof(active));
        active &= ~bits;
        memcpy(this,&active,sizeof(active));
    }
};
struct LaserHitbox {
    LaserHitbox(){clear_bytes(this,0,sizeof(*this));}
 Vec center,axis;
 float reach,width,depth,heading,previous_heading,pace;
 unsigned group,layer,flags;
};
static_assert(sizeof(LaserHitbox)==60);
class LaserDataInf { public:
    virtual void place(const Vec& p) { location=p; }
    virtual void offset_position(float,Vec*) {}
    virtual void update() {}
    virtual void persistent(unsigned) {}
    virtual int refresh_contact(LaserHitbox*) {return 0;}
    virtual int initialize(void*) {return 0;}
    virtual int advance_field_motion(){return 0;}
    virtual int step(){return 0;}
    virtual int draw(){return 0;}
    virtual int detach() {link.detach();return 0;}
    virtual int reserved10(int,int,int,int,int,int){return 0;}
    virtual int contact11(const Vec*,const Vec*,float,int,int){return 0;}
    virtual int contact(const Vec*,float,int,int){return 0;}
    virtual int contact13(const Vec*,float,float,int,int,int){return 0;}
    virtual int reserved14(int,int){return 0;}
    virtual int contact15(const Vec*,float,float,float,int,int){return 0;}
    virtual int contact16(const Vec*,float,float,float,int,int,int){return 0;}
    virtual int cancel(int,int){return 0;}
    virtual int reserved18(int,int,int,int){return 0;}
    virtual int reserved19(int,int){return 0;}
    virtual int suspend(int){return 0;}
    virtual int reserved21(){return 0;}
    virtual int accelerate(){return 0;}
    virtual int accelerate_alternate(){return 0;}
    virtual int reserved24(){return 0;}
    virtual int turn_in_steps(){return 0;}
    virtual int reserved26(){return 0;}
    virtual int reserved27(){return 0;}
    virtual int reflect_at_field_edges(){return 0;}
    virtual int reserved29(){return 0;}
    virtual int reserved30(){return 0;}
    virtual int reserved31(){return 0;}
    virtual int reserved32(){return 0;}
    virtual int reserved33(){return 0;}
    virtual ~LaserDataInf();
    unsigned category;
    Hook<LaserDataInf> link;
    void advance_on(LaserInf &owner);
    union { unsigned field; struct FieldBits {unsigned contacted:1,phase:2,sleeping:1,rest:28;} bits; };
    int state, task_frame; Clock age;
    Clock spawn_clock;Clock display_clock;Vec location,velocity;float heading,extent;
    float beam_width,pace,end_only,field_scale,speed_scale;int serial;LaserMotionProgram command;
    int command_cursor; unsigned script_phase;LaserCommandMask enabled_commands;
    unsigned timing_flags,shot_flags;int command_repeats; Clock outside_grace,inside_grace; int command_budget; unsigned field_tint,contact_option;void *storage;int storage_count,storage_phase;int appearance,variant,field_side;DropSide *arena;u8 suffix[4];
};
static_assert(sizeof(LaserDataInf)==0x888);
#include <mutex>
// std::mutex::lock uses std::_Throw_Cpp_error in the stock headers.
// As in the rest of the harness, OS exception transport is an observation boundary.
inline void acquire_laser_storage(Lock &m) {
    if(enter(&m))std::_Throw_Cpp_error(5);
    if(m.depth==0x7fffffff){--m.depth;std::_Throw_Cpp_error(6);}
}
LaserDataInf::~LaserDataInf(){
    if(void *p=storage){acquire_laser_storage(allocation_guard);::operator delete(p);leave(&allocation_guard);storage=nullptr;}
}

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
    void remove_manager(LaserInf *manager);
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
extern "C" __declspec(dllexport) int laser_rectangle(LaserInf *list, const Vec *p, const Vec *size, float angle) {
    return list->rectangle(p, size, angle, 0, 1);
}

extern "C" __declspec(dllexport) int laser_contact(LaserInf *controller, const Vec *point,
                                                   float radius, int arg) {
    return controller->support_530c60(point, radius, 0, arg);
}

// Mirror the observed client domains. No linked entry point is supplied by a probe.
extern "C" __declspec(dllexport) int laser_contact15(LaserInf *list, const Vec *p, float a, float b, float c) {
    return list->support_530180(p, a, b, c, 0, 1);
}
extern "C" __declspec(dllexport) int laser_contact16(LaserInf *list, const Vec *p, float a, float b, float c) {
    return list->support_530250(p, a, b, c, 5, 0, 1);
}
extern "C" __declspec(dllexport) int laser_contact13(LaserInf *list, const Vec *p, float a, float b, int count) {
    return list->support_530320(p, a, b, count, 0, 1);
}

static_assert(__builtin_offsetof(LaserDataInf,command)==0x98 && __builtin_offsetof(LaserDataInf,enabled_commands)==0x820 && __builtin_offsetof(LaserDataInf,arena)==0x880);
