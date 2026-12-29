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
    u8 reserved[0x6858];
    u32 id;
};
struct EnemyManager {
    u8 a[0x44];
    int signal;
    u8 b[12];
    Ref keys[16];
    u8 c[0x4b4c - 0x94];
    List<Enemy> list;
    __declspec(noinline) Enemy *lookup(u32 key);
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

static_assert(__builtin_offsetof(EnemyManager, list) == 0x4b4c &&
              __builtin_offsetof(EnemyManager, keys) == 0x54);
