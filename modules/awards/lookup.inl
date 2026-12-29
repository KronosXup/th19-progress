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
    u8 first[0x48];
    Vec position;
    u8 work[0x5008 - 0x54];
    SwitchWord setting;
    u8 other[0x639c - 0x5024];
    unsigned policy, conditions;
    u8 rest_before[0x63b8 - 0x63a4];
    __declspec(dllexport) int f_42fc50() { return (policy & 0x21) || (conditions & 0xc00); }
    Interrupt rule[8];
    u8 tail[0x6858 - 0x67f8];
    u32 id;
    __declspec(dllexport) Vec *f_410030() { return &position; }
    __declspec(dllexport) Ref *f_40f7f0(Ref *out) const {
        out->id = id;
        return out;
    }
    __declspec(dllexport) void f_50d080(unsigned i, int threshold, unsigned arg, const char *label);
    __declspec(dllexport) void f_50d0f0(unsigned i, const char *label);
};
struct EnemyManager {
    u8 a[0x44];
    int signal;
    u8 b[12];
    Ref keys[16];
    unsigned focus : 1;
    unsigned other : 31;
    u8 c[0x4ad0 - 0x98];
    int user_fields[30];
    u8 rest[4];
    List<Enemy> list;
    u8 to_side[0x4c84 - 0x4b4c - sizeof(List<Enemy>)];
    Side *side;
    __declspec(noinline) Enemy *lookup(u32 key);
    __declspec(dllexport) void f_40f810(unsigned i, const Enemy *source);
    __declspec(dllexport) void f_4100e0(unsigned n) { focus = n; }
    __declspec(dllexport) int f_50d380(unsigned i) const;
};
static_assert(__builtin_offsetof(Enemy, id) == 0x6858 && __builtin_offsetof(Enemy, rule) == 0x63b8);
static_assert(__builtin_offsetof(EnemyManager, side) == 0x4c84 &&
              __builtin_offsetof(EnemyManager, user_fields) == 0x4ad0);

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

static_assert(__builtin_offsetof(EnemyManager, list) == 0x4b4c &&
              __builtin_offsetof(EnemyManager, keys) == 0x54);
