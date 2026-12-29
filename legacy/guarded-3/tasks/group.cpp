// MSVC byte-comparison unit. Build only with the local linkage fixtures.
#include "chain.h"
#include <mutex>

__forceinline void acquire(Lock& lock) {
    if (enter(&lock) != 0) {
        raise_error(5);
    }
    if (lock.depth == 0x7fffffff) {
        --lock.depth;
        raise_error(6);
    }
}
__forceinline void begin_dispatch() {
    if (synchronize) {
        acquire(chain_lock);
        ++lock_depth;
    }
}
__forceinline void end_dispatch() {
    if (synchronize) {
        --lock_depth;
        leave(&chain_lock);
    }
}
namespace Chain {
// Resource lifetime ends before the callback is attached.
__forceinline Task* create() {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<Task> pool(&resource);
    return pool.new_object<Task>();
}
__declspec(dllexport) Task* __stdcall f_4d5a60(Handler fn) {
    Task* e = create();
    e->flags |= 1;
    e->update = fn;
    e->on_add = nullptr;
    e->auxiliary = nullptr;
    return e;
}
__forceinline int insert(Manager* manager, bool draw, Task* e, int priority) {
    int result = 0;
    if (e->on_add) {
        result = e->on_add(e->argument);
        e->on_add = nullptr;
    }
    acquire(chain_lock);
    e->priority = priority;
    // Equal priorities insert before existing tasks.
    auto* prev = draw ? &manager->draw.link : &manager->update.link;
    while (prev->next && prev->next->task->priority < priority) {
        prev = prev->next;
    }
    prev->add_after(&e->link);
    leave(&chain_lock);
    return result;
}
__declspec(dllexport) int __stdcall f_4d5bb0(Task* e, int priority) {
    return insert(chain_manager, true, e, priority);
}
__declspec(dllexport) int __stdcall f_4d5c70(Task* e, int priority) {
    return insert(chain_manager, false, e, priority);
}
Task* f_4d69f0(int priority, Handler fn, void* arg) {
    Task* e = f_4d5a60(fn);
    e->flags |= 2;
    e->argument = arg;
    f_4d5bb0(e, priority);
    return e;
}
Task* f_4d6a20(int priority, Handler fn, void* arg) {
    Task* e = f_4d5a60(fn);
    e->flags |= 2;
    e->argument = arg;
    f_4d5c70(e, priority);
    return e;
}
Task* f_4d5930(int priority, Handler fn, void* arg) {
    Task* e = f_4d5a60(fn);
    e->flags &= ~2u;
    e->argument = arg;
    f_4d5bb0(e, priority);
    return e;
}
Task* f_4d5960(int priority, Handler fn, void* arg) {
    Task* e = f_4d5a60(fn);
    e->flags &= ~2u;
    e->argument = arg;
    f_4d5c70(e, priority);
    return e;
}
} // namespace Chain
// Optimizer call sites, excluded from the measured set.
extern "C" __declspec(dllexport) Task* add_draw(int p, Handler f, void* a) {
    return Chain::f_4d69f0(p, f, a);
}
extern "C" __declspec(dllexport) Task* add_update(int p, Handler f, void* a) {
    return Chain::f_4d6a20(p, f, a);
}
extern "C" __declspec(dllexport) Task* add_disabled_draw(int p, Handler f, void* a) {
    return Chain::f_4d5930(p, f, a);
}
extern "C" __declspec(dllexport) Task* add_disabled_update(int p, Handler f, void* a) {
    return Chain::f_4d5960(p, f, a);
}

// After locking, deletion and release cannot throw. Both callers share this path.
__forceinline void return_storage(void* p) {
    acquire(memory_lock);
    ::operator delete(p);
    leave(&memory_lock);
}
void Manager::f_4d5990(Task* e) {
    if (!e) {
        return;
    }
    ChainLink* item = update.link.find(e);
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
// Save the successor before a callback can remove or relink tasks.
int Manager::f_4d7000() {
    begin_dispatch();
restart:
    int count = 0;
    for (ChainLink* p = update.link.next; p; p = current) {
        current = p->next;
        Task* e = p->task;
        if (!e->update) {
            continue;
        }
        while (e->flags & 2) {
            if (paused) {
                goto call_auxiliary;
            }
            end_dispatch();
            int r = e->update(e->argument);
            begin_dispatch();
            switch (r) {
            case 0:
                f_4d5990(e);
                break;
            case 1:
                break;
            case 2:
                continue;
            case 4:
            case 8:
                count = 0;
                goto done;
            case 3:
                count = 1;
                goto done;
            case 5:
                count = -1;
                goto done;
            case 6:
                goto restart;
            case 7:
                goto call_auxiliary;
            default:
                break;
            }
            break;
        }
        goto counted;
    call_auxiliary:
        if (e->auxiliary) {
            e->auxiliary(e->argument);
        }
    counted:
        ++count;
    }
done:
    end_dispatch();
    return count;
}
namespace Chain {
__declspec(dllexport) int f_4d71a0() {
    Manager* m = chain_manager;
    begin_dispatch();
    int count = 0;
    for (ChainLink* p = m->draw.link.next; p; p = m->current) {
        m->current = p->next;
        Task* e = p->task;
        if (!e->update) {
            continue;
        }
        while (e->flags & 2) {
            end_dispatch();
            int r = e->update(e->argument);
            begin_dispatch();
            switch (r) {
            case 0:
                m->f_4d5990(e);
                break;
            case 1:
                break;
            case 2:
                continue;
            case 4:
                count = 0;
                goto done;
            case 3:
                count = 1;
                goto done;
            case 5:
                count = -1;
                goto done;
            default:
                break;
            }
            break;
        }
        ++count;
    }
done:
    end_dispatch();
    return count;
}
} // namespace Chain
__forceinline void Lock::lock() {
    acquire(*this);
}
__forceinline void Lock::unlock() noexcept {
    leave(this);
}
__forceinline bool validate_depth(Lock& lock) noexcept {
    const int depth = lock.depth;
    const bool ok = depth != 0x7fffffff;
    if (!ok) {
        lock.depth = depth - 1;
    }
    return ok;
}
__forceinline void StorageLock::lock() {
    if (enter(this) != 0) {
        raise_error(5);
    }
    if (!validate_depth(*this)) {
        raise_error(6);
    }
}
// The guards share one release operation. Both lock kinds use the same
// underlying runtime. Only the validation expression differs.
class ScopedLock {
    Lock& value;

  public:
    template <class Kind> __forceinline explicit ScopedLock(Kind& lock) : value(lock) {
        lock.lock();
    }
    __forceinline ~ScopedLock() noexcept {
        value.unlock();
    }
    ScopedLock(const ScopedLock&) = delete;
    ScopedLock& operator=(const ScopedLock&) = delete;
};
__forceinline void Manager::remove_guarded(Task* e) {
    if (e) {
        ScopedLock guard(chain_lock);
        f_4d5990(e);
    }
}
void Manager::f_4d5b00(Task* head) {
    auto* p = head->link.next;
    while (p) {
        // Save the next link before removal can release this task.
        auto* next = p->next;
        remove_guarded(p->task);
        p = next;
    }
}
void Manager::f_4d6a50(Task* e) {
    remove_guarded(e);
}
void Manager::f_4d73e0() {
    service.prepare();
    service.finish();
    paused = 1;
    f_4d7000();
    f_4d5b00(&update);
    f_4d5b00(&draw);
}

// The old function inventory includes a separate zeroing operation after
// shutdown. Keep it as a boundary witness, never count it as a chain method.
struct Neighbor {
    unsigned prefix[2], fields[3];
    __declspec(dllexport) void reset();
};
void Neighbor::reset() {
    fields[0] = 0;
    fields[1] = 0;
    fields[2] = 0;
}

void* debug_memory_resource::do_allocate(unsigned bytes, unsigned) {
    ScopedLock guard(memory_lock);
    return ::operator new(bytes);
}
void debug_memory_resource::do_deallocate(void* p, unsigned, unsigned) {
    return_storage(p);
}

#include "clock.inl"
