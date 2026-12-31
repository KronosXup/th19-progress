struct Node {
    void *object;
    Node *next, *previous;
    void *owner;
};
// Intrusive link owners and the shared twenty-byte timer follow the live projectile layout.
class LaserDataInf { public:
    virtual void reserved0() = 0;
    virtual void reserved1() = 0;
    virtual void reserved2() = 0;
    virtual void reserved3() = 0;
    virtual void reserved4() = 0;
    virtual int initialize(void *params) = 0;
    virtual void reserved6() = 0;
    virtual void reserved7() = 0;
    virtual void reserved8() = 0;
    virtual void reserved9() = 0;
    virtual void reserved10() = 0;
    virtual int contact11(const Vec *, const Vec *, float, int, int) = 0;
    virtual int contact(const Vec *pt, float radius, int mode, int arg) = 0;
    virtual int contact13(const Vec *, float, float, int, int, int) = 0;
    virtual void reserved14() = 0;
    virtual int contact15(const Vec *, float, float, float, int, int) = 0;
    virtual int contact16(const Vec *, float, float, float, int, int, int) = 0;
    virtual void cancel(int mode, int option) = 0;
    virtual void reserved18() = 0;
    virtual void reserved19() = 0;
    virtual void reserved20() = 0;
    virtual void reserved21() = 0;
    virtual void reserved22() = 0;
    virtual void reserved23() = 0;
    virtual void reserved24() = 0;
    virtual void reserved25() = 0;
    virtual void reserved26() = 0;
    virtual void reserved27() = 0;
    virtual void reserved28() = 0;
    virtual void reserved29() = 0;
    virtual void reserved30() = 0;
    virtual void reserved31() = 0;
    virtual void reserved32() = 0;
    virtual void reserved33() = 0;
    virtual ~LaserDataInf();
    unsigned category;
    Node link;
    int field, state;
    u8 to_storage[0x868-0x20]; void *storage; u8 rest[0x888-0x86c];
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
struct Chain {
    Node root;
    Node *last;
    Node *next[4];
    int depth;
    inline Node *begin() {
        if (next[depth] && ++depth >= 4)
            depth = 3;
        int index = depth;
        Node *first = root.next;
        if (first)
            next[index] = first->next;
        else
            next[index] = nullptr;
        return first;
    }
    inline Node *advance() {
        int index = depth;
        Node *p = next[index];
        if (p)
            next[index] = p->next;
        return p;
    }
    inline void finish() {
        next[depth] = nullptr;
        if (depth > 0)
            --depth;
    }
};
struct LaserController {
    u8 prefix[16];
    Chain active;
    int count, serial;
    Vec position, dimensions;
    __declspec(dllexport) void reset_round();
    __declspec(noinline) int support_530c60(const Vec *pt, float radius, int mode, int arg) {
        Node *p = active.begin();

        int total = 0;
        position = *pt;
        while (p) {
            auto *l = static_cast<LaserDataInf *>(p->object);
            if (l->state != 1)
                total += l->contact(pt, radius, mode, arg);
            p = active.advance();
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
            auto *laser = static_cast<LaserDataInf *>(node->object);
            if (laser->state != 1 && (laser->field & 1))
                total += laser->contact11(point, size, angle, mode, arg);
            node = active.advance();
        }
        active.finish();
        return total;
    }
};
extern "C" __declspec(dllexport) int laser_rectangle(LaserController *list, const Vec *p, const Vec *size, float angle) {
    return list->rectangle(p, size, angle, 0, 1);
}

extern "C" __declspec(dllexport) int laser_contact(LaserController *controller, const Vec *point,
                                                   float radius, int arg) {
    return controller->support_530c60(point, radius, 0, arg);
}

void LaserController::reset_round(){
    for(Node* node=active.begin();node;node=active.advance()){
        auto* laser=static_cast<LaserDataInf*>(node->object);
        auto& link=laser->link;
        if(auto *owner=static_cast<Chain*>(link.owner))
            if(owner->last==&link)owner->last=link.previous;
        if(link.next)link.next->previous=link.previous;
        if(link.previous)link.previous->next=link.next;
        link.next=link.previous=nullptr; link.owner=nullptr;
        if(auto *object=static_cast<LaserDataInf*>(node->object)){
            object->~LaserDataInf();
            acquire(allocation_guard);release_actor_record(object);leave(&allocation_guard);
        }
    }
    active.finish();count=0;
}

extern "C" __declspec(dllexport) void laser_base_shutdown(LaserDataInf* laser){laser->LaserDataInf::~LaserDataInf();}
