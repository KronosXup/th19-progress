// Queue nodes carry their owning sentinel so removal also repairs the tail.
template <class T> struct Queue;
template <class T> struct Link {
    T *item;
    Link *next;
    Link *prev;
    Queue<T> *owner;
    __forceinline void reset() {
        if (next) {
            next->prev = prev;
        }
        if (prev) {
            prev->next = next;
        }
        next = nullptr;
        prev = nullptr;
        owner = nullptr;
    }
    __forceinline void detach() {
        if (owner) {
            owner->erase(this);
        } else {
            reset();
        }
    }
    __forceinline void after(Link *pos) {
        if (pos->next) {
            next = pos->next;
            pos->next->prev = this;
        }
        pos->next = this;
        prev = pos;
    }
};
template <class T> struct Queue {
    Link<T> head;
    Link<T> *tail;
    __forceinline void erase(Link<T> *node) {
        if (tail == node) {
            tail = node->prev;
        }
        node->reset();
    }
    __forceinline void append(Link<T> *node) {
        node->after(tail);
        node->owner = this;
        tail = node;
    }
    __forceinline void prepend(Link<T> *node) {
        auto *first = head.next;
        if (first) {
            node->next = first;
            head.next->prev = node;
        }
        head.next = node;
        node->prev = &head;
        head.owner = this;
        if (tail == &head) {
            tail = node;
        }
    }
};
template <class T> struct List : Queue<T> {
    Link<T> *nexts[4];
    int level;
    __forceinline Link<T> *first() {
        if (nexts[level]) {
            ++level;
            if (level >= 4) {
                level = 3;
            }
        }
        auto *p = this->head.next;
        if (p) {
            nexts[level] = p->next;
        } else {
            nexts[level] = nullptr;
        }
        return p;
    }
    __forceinline Link<T> *next() {
        auto *p = nexts[level];
        if (p) {
            nexts[level] = p->next;
        }
        return p;
    }
    __forceinline void finish() {
        nexts[level] = nullptr;
        if (level > 0) {
            --level;
        }
    }
};
struct Enemy {
    u8 a[0x635c];
    int condition;
    u8 b[0x639c - 0x6360];
    unsigned mask, flags;
    u8 c[0x6858 - 0x63a4];
    unsigned id;
    __declspec(dllexport) void f_40f210() { flags |= 0x200; }
};
struct EnemyManager {
    u8 a[0x4b4c];
    List<Enemy> list;
    __declspec(noinline) Enemy *lookup(u32 key);
    __declspec(dllexport) int f_40f000();
    __declspec(dllexport) bool f_40f3a0(u32 key);
};
Enemy *EnemyManager::lookup(u32 key) {
    if (key) {
        for (auto *node = list.first(); node; node = list.next()) {
            if (node->item->id == key) {
                list.finish();
                return node->item;
            }
        }
        list.finish();
    }
    return nullptr;
}

bool EnemyManager::f_40f3a0(u32 key) {
    if (key) {
        for (auto p = list.first(); p; p = list.next()) {
            if (p->item->id == key) {
                list.finish();
                return true;
            }
        }
        list.finish();
    }
    return false;
}
int EnemyManager::f_40f000() {
    int amount = 0;
    for (auto p = list.first(); p; p = list.next()) {
        auto *o = p->item;
        if (!(o->mask & 0x31) && o->condition <= 0)
            ++amount;
    }
    list.finish();
    return amount;
}
extern "C" __declspec(dllexport) Enemy *get_by_id(EnemyManager *m, unsigned id) { return m->lookup(id); }
static_assert(__builtin_offsetof(Enemy, id) == 0x6858 && __builtin_offsetof(Enemy, flags) == 0x63a0);
