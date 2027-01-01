namespace role_tasks {
struct Disposable;
using Handler = int(__cdecl *)(ExtraAttackInf *);
struct Task;
struct LinkOwner;
struct ChainLink {
    Task *task;
    ChainLink *next, *prev;
    LinkOwner *owner;
    __declspec(noinline) void unlink();
    inline void detach();
    inline ChainLink *find(Task *value) {
        for (auto *p = this; p; p = p->next) {
            if (p->task == value) {
                return p;
            }
        }
        return nullptr;
    }
    inline void add_after(ChainLink *value) {
        if (next) {
            value->next = next;
            next->prev = value;
        }
        next = value;
        value->prev = this;
    }
};
struct LinkOwner {
    ChainLink head;
    ChainLink *tail;
    inline void erase(ChainLink *node);
};
static_assert(offsetof(LinkOwner, tail) == 0x10);
struct Task {
    int priority;
    u32 flags;
    Handler update, on_add;
    int(__cdecl *auxiliary)(Disposable *);
    ChainLink link;
    ExtraAttackInf *argument;
    inline Task() {
        priority = 0;
        flags = 0;
        argument = nullptr;
        link.task = this;
        link.prev = nullptr;
        link.next = nullptr;
        link.owner = nullptr;
    }
};
// The two sentinels have the same link offsets as regular nodes.
struct Manager {
    Task update, draw;
    inline void remove_guarded(Task *);
    ChainLink *current;
    u32 paused;
    __declspec(dllexport) __declspec(noinline) void remove(Task *);
};
static_assert(sizeof(Task) == 0x28 && sizeof(Manager) == 0x58);
extern "C" Manager *chain_manager;
inline void ChainLink::detach() {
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
inline void LinkOwner::erase(ChainLink *node) {
    if (tail == node) {
        tail = node->prev;
    }
    node->detach();
}
void ChainLink::unlink() {
    if (owner) {
        owner->erase(this);
    } else {
        detach();
    }
}
namespace Chain {
// Resource lifetime ends before the callback is attached.
inline Task *create() {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<Task> pool(&resource);
    return pool.new_object<Task>();
}
__declspec(dllexport) __declspec(noinline) Task *__stdcall create_entry(Handler fn) {
    Task *e = create();
    e->flags |= 1;
    e->update = fn;
    e->on_add = nullptr;
    e->auxiliary = nullptr;
    return e;
}
inline int insert(Manager *manager, bool draw, Task *e, int priority) {
    int result = 0;
    if (e->on_add) {
        result = e->on_add(e->argument);
        e->on_add = nullptr;
    }
    acquire(chain_lock);
    e->priority = priority;
    // Equal priorities insert before existing tasks.
    auto *prev = draw ? &manager->draw.link : &manager->update.link;
    while (prev->next && prev->next->task->priority < priority) {
        prev = prev->next;
    }
    prev->add_after(&e->link);
    leave(&chain_lock);
    return result;
}
__declspec(dllexport) __declspec(noinline) int __stdcall insert_draw(Task *e, int priority) {
    return insert(chain_manager, true, e, priority);
}
__declspec(dllexport) __declspec(noinline) int __stdcall insert_update(Task *e, int priority) {
    return insert(chain_manager, false, e, priority);
}
} // namespace Chain
void Manager::remove(Task *e) {
    if (!e) {
        return;
    }
    ChainLink *item = update.link.find(e);
    if (!item) {
        item = draw.link.find(e);
    }
    if (!item) {
        return;
    }
    if (current == item) {
        current = item->next;
    }
    if (!item->prev) {
        return;
    }
    item->unlink();
    e->update = nullptr;
    if (e->flags & 1) {
        e->on_add = nullptr;
        e->auxiliary = nullptr;
        return_storage(e);
    }
}

extern "C" { Manager *chain_manager; }
}
extern "C" { Lock chain_lock; }