struct Node {
    void *object;
    Node *next, *previous;
    void *owner;
};
// Intrusive link owners and the shared twenty-byte timer follow the live projectile layout.
struct Laser {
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
    unsigned category;
    Node link;
    int field, state;
    u8 to_serial[0x94-0x20];
    int serial;
};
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
struct LaserPool {
    __declspec(noinline) Laser *infinite(const char *description);
};
struct LaserController;
extern "C" {
    extern LaserPool *field_laser_pool;
    extern const char field_infinite_label[];
    Laser *__stdcall field_new_line(LaserController *);
}
struct LaserController {
    u8 prefix[16];
    Chain active;
    int count, serial;
    Vec position, dimensions;
    void attach(Laser *p) {
        auto &node=p->link;
        node.object=p;node.previous=nullptr;node.next=nullptr;node.owner=nullptr;
        auto &head=active.root;
        if (head.next) {node.next=head.next;head.next->previous=&node;}
        head.next=&node;node.previous=&head;head.owner=&head;
        if (active.last==&head)active.last=&node;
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
extern "C" __declspec(dllexport) int laser_rectangle(LaserController *list, const Vec *p, const Vec *size, float angle) {
    return list->rectangle(p, size, angle, 0, 1);
}

extern "C" __declspec(dllexport) int laser_contact(LaserController *controller, const Vec *point,
                                                   float radius, int arg) {
    return controller->support_530c60(point, radius, 0, arg);
}

// Mirror the observed client domains. No linked entry point is supplied by a probe.
extern "C" __declspec(dllexport) int laser_contact15(LaserController *list, const Vec *p, float a, float b, float c) {
    return list->support_530180(p, a, b, c, 0, 1);
}
extern "C" __declspec(dllexport) int laser_contact16(LaserController *list, const Vec *p, float a, float b, float c) {
    return list->support_530250(p, a, b, c, 5, 0, 1);
}
extern "C" __declspec(dllexport) int laser_contact13(LaserController *list, const Vec *p, float a, float b, int count) {
    return list->support_530320(p, a, b, count, 0, 1);
}
