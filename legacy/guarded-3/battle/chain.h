#pragma once
#include <memory_resource>
using u32 = unsigned;
using u8 = unsigned char;
using Handler = int(__cdecl*)(void*);
struct Task;
struct LinkOwner;
struct ChainLink {
    Task* task;
    ChainLink *next, *prev;
    LinkOwner* owner;
    void unlink();
    __forceinline void detach();
    __forceinline ChainLink* find(Task* value) {
        for (auto* p = this; p; p = p->next) {
            if (p->task == value) {
                return p;
            }
        }
        return nullptr;
    }
    __forceinline void add_after(ChainLink* value) {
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
    ChainLink* tail;
    __forceinline void erase(ChainLink* node);
};
static_assert(offsetof(LinkOwner, tail) == 0x10);
struct Task {
    int priority;
    u32 flags;
    Handler update, on_add;
    void(__cdecl* auxiliary)(void*);
    ChainLink link;
    void* argument;
    __forceinline Task() {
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
    __forceinline void remove_guarded(Task*);
    ChainLink* current;
    u32 paused;
    __declspec(dllexport) void f_4d5990(Task*);
    __declspec(dllexport) void f_4d5b00(Task*);
    __declspec(dllexport) void f_4d6a50(Task*);
    __declspec(dllexport) int f_4d7000();
    __declspec(dllexport) void f_4d73e0();
};
struct Lock {
    unsigned state[11];
    int depth;
    __forceinline void lock();
    __forceinline void unlock() noexcept;
};
struct StorageLock : Lock {
    __forceinline void lock();
};
static_assert(sizeof(StorageLock) == sizeof(Lock));
static_assert(sizeof(Task) == 0x28 && sizeof(Manager) == 0x58 && sizeof(Lock) == 0x30,
              "i386 layout");
static_assert(offsetof(Task, link) == 0x14 && offsetof(Task, argument) == 0x24);
static_assert(offsetof(Manager, draw) == 0x28 && offsetof(Manager, current) == 0x50);
static_assert(offsetof(Manager, paused) == 0x54 && offsetof(Lock, depth) == 0x2c);
class debug_memory_resource final : public std::pmr::memory_resource {
  public:
    ~debug_memory_resource() override {}
    void* do_allocate(unsigned, unsigned) override;
    void do_deallocate(void*, unsigned, unsigned) override;
    bool do_is_equal(const std::pmr::memory_resource&) const noexcept override {
        return true;
    }
};
extern "C" {
extern Manager* chain_manager;
extern Lock chain_lock;
extern StorageLock memory_lock;
extern u8 lock_depth, synchronize;
int __cdecl enter(Lock*) noexcept;
int __cdecl leave(Lock*) noexcept;
__declspec(noreturn) void __cdecl raise_error(int);
}

struct Service {
    void* handle;
    u32 thread_id;
    int stopping;
    void drop_handle();
    void join();
    void detach();
    void prepare();
    void finish();
};
static_assert(sizeof(Service) == 12 && offsetof(Service, stopping) == 8);
extern "C" Service service;
