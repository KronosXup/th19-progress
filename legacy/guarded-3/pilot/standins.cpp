// No entry point. Offline speed, byte-fill, locking and task services for the pilot group.
struct Global {
    float rate;
    void f_404a10(float speed);
};
struct Lock {
    unsigned state[11];
    int depth;
};
extern "C" {
Global game_speed = {1.0f};
float* speed_slots[1] = {&game_speed.rate};
Lock stream_guard;
int _fltused = 0;
void* __cdecl clear_bytes(void* dst, int value, unsigned count) {
    auto* bytes = static_cast<volatile unsigned char*>(dst);
    for (unsigned i = 0; i < count; ++i) {
        bytes[i] = static_cast<unsigned char>(value);
    }
    return dst;
}
// x86 Win32 thread token and a private interlocked lock word. This is local to
// these images and is not intended for interchange with a native SRWLOCK.
unsigned long __readfsdword(unsigned long);
long _InterlockedCompareExchange(long volatile*, long, long);
long _InterlockedExchange(long volatile*, long);
int __cdecl enter(Lock* lock) {
    const unsigned id = __readfsdword(0x24);
    const long key = id ? static_cast<long>(id) : -1;
    volatile long* word = reinterpret_cast<volatile long*>(&lock->state[2]);
    for (;;) {
        const long before = _InterlockedCompareExchange(word, key, 0);
        if (!before) {
            lock->state[10] = id;
            lock->depth = 1;
            return 0;
        }
        if (before == key) {
            if (lock->state[0] != 1 && !(lock->state[0] & 0x100)) return 3;
            if (lock->depth == 0x7fffffff) return 3;
            ++lock->depth;
            return 0;
        }
    }
}
int __cdecl leave(Lock* lock) {
    if (lock->depth <= 0) return 3;
    if (--lock->depth == 0) {
        lock->state[10] = ~0u;
        _InterlockedExchange(reinterpret_cast<volatile long*>(&lock->state[2]),0);
    }
    return 0;
}
__declspec(noreturn) void __cdecl raise_error(int) {
    for (;;) {
    }
}
}
using Handler = int(__cdecl*)(void*);
struct Task {
    int priority;
    unsigned flags;
    Handler update, on_add;
    void(__cdecl* aux)(void*);
    Task* self;
    void *next, *prev;
    unsigned reserved;
    void* argument;
};

// Isolated copies of the pilot wrappers do not link the task module. Their runtime
// owns two sentinel-headed lists and a bounded pool, with the same link offsets.
namespace pilot_queue {
constexpr unsigned count = 4096;
Task storage[count];
Task draw, update;
unsigned next_slot;
Lock gate;

Task* from_link(void* node) {
    return node ? *static_cast<Task**>(node) : nullptr;
}

int insert(Task& head, Task* task, int priority) {
    int result = 0;
    if (task->on_add) {
        result = task->on_add(task->argument);
        task->on_add = nullptr;
    }
    if (enter(&gate)) raise_error(5);
    task->priority = priority;
    Task* previous = &head;
    Task* after = from_link(previous->next);
    while (after && after->priority < priority) {
        previous = after;
        after = from_link(previous->next);
    }
    task->next = previous->next;
    if (after) after->prev = &task->self;
    previous->next = &task->self;
    task->prev = &previous->self;
    head.self = &head;
    leave(&gate);
    return result;
}
} // namespace pilot_queue

extern "C" Task* __stdcall make_task(Handler fn) {
    using namespace pilot_queue;
    if (enter(&gate)) raise_error(5);
    unsigned i = next_slot;
    unsigned scanned = 0;
    while (storage[i].self && scanned < count) {
        i = (i+1) % count;
        ++scanned;
    }
    if (scanned == count) {
        leave(&gate);
        raise_error(6);
    }
    next_slot = (i+1) % count;
    Task* task = storage+i;
    task->priority = 0;
    task->flags = 1;
    task->update = fn;
    task->on_add = nullptr;
    task->aux = nullptr;
    task->self = task;
    task->next = task->prev = nullptr;
    task->reserved = 0;
    task->argument = nullptr;
    leave(&gate);
    return task;
}
extern "C" int __stdcall attach_draw(Task* task, int priority) {
    return pilot_queue::insert(pilot_queue::draw, task, priority);
}
extern "C" int __stdcall attach_update(Task* task, int priority) {
    return pilot_queue::insert(pilot_queue::update, task, priority);
}
extern "C" void __stdcall release_task(Task* task) {
    if (!task) return;
    using namespace pilot_queue;
    if (enter(&gate)) raise_error(5);
    Task* prev = from_link(task->prev);
    Task* next = from_link(task->next);
    if (prev) prev->next = task->next;
    if (next) next->prev = task->prev;
    task->prev = task->next = nullptr;
    task->self = nullptr;
    leave(&gate);
}
