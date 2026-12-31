#pragma once
#include <memory_resource>
using Byte = unsigned char;
union Value {
    int i;
    float f;
};
struct Tagged {
    char type;
    Byte unused[3];
    Value value;
};
struct Instruction {
    int time;
    unsigned short id, size, mask;
    Byte detail[6];
    inline Value *args() { return reinterpret_cast<Value *>(this + 1); }
    inline bool resolves(int n) { return (mask & (1u << n)) != 0; }
};
struct Section {
    Byte prefix[16];
};
struct Entry {
    const char *name;
    Section *section;
};
struct Context;
struct SpawnContext;
struct Archive {
    int format, files, count;
    void *objects[128];
    Entry *items;
    __forceinline int find(const char *name);
    __declspec(dllexport) int f_56bab0(const char *name);
    __declspec(dllexport) int f_56beb0(Context *o, const char *name);
};
struct Stack {
    inline int consume(Value *out, char kind);
    Value storage[1024];
    Stack();
    int top, base;
    inline Byte *at(int bytes) { return reinterpret_cast<Byte *>(storage) + bytes; }
    inline Value *local(int offset) { return reinterpret_cast<Value *>(at(base + offset)); }
    inline Tagged *cell(int offset) { return reinterpret_cast<Tagged *>(at(top + offset)); }
    __declspec(dllexport) int f_56bc00(int bytes);
    inline int copy(int off, Value *out, char type);
    __declspec(dllexport) int f_56bc50(int offset, Value *out, char type);
};
struct Frame {
    float time;
    int section, position;
    Stack stack;
    int unknown;
    Context *owner;
    int auxiliary;
    Byte rank;
    Byte padding[3];
    struct Line {
        float first, last, a, b, current;
        struct Timer {
            int previous, current;
            float fraction;
            unsigned slot, flags;
            Timer() : previous(0), current(0), fraction(0.f), slot(0) {}
        } clock;
        int frames, mode;
        Line() {
            first = 0.f;
            last = 0.f;
            a = 0.f;
            b = 0.f;
            current = 0.f;
            clock.flags = 0;
            frames = 0;
            mode = 0;
        }
    };
    Line lines[8];
    int bases[8];
    struct Site {
        int section, position;
        Site() : section(0), position(0) {}
    };
    Site sites[8];
    Frame() noexcept;
    __declspec(dllexport) int enter_section(Frame *, int, void *);
    unsigned reserved;
    __declspec(noinline) int step(float delta);
    inline Instruction *instruction();
    __declspec(noinline) float *f_5683f0(Instruction *p, int base, int n);
    __declspec(noinline) float f_568440(int n, float value);
    __declspec(dllexport) int f_568540(int n, int value);
    __declspec(noinline) float f_568600(int n);
    __declspec(noinline) int f_568710(int n);
    __declspec(dllexport) Instruction *f_56bef0();
    __declspec(dllexport) int f_56b650(int index);
    __declspec(noinline) int *f_56b700(int index);
    __declspec(noinline) float f_56b770(int index);
    __declspec(dllexport) float *f_56b870(int index);
    __declspec(dllexport) int f_56b900(int index, int value);
};
template <class T> struct FrameQueueT;
template <class T> struct FrameLinkT {
    T *item;
    FrameLinkT *next;
    FrameLinkT *prev;
    FrameQueueT<T> *owner;
    FrameLinkT() : item(nullptr), next(nullptr), prev(nullptr), owner(nullptr) {}
    inline void reset() {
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
    inline void after(FrameLinkT *pos) {
        if (pos->next) {
            next = pos->next;
            pos->next->prev = this;
        }
        pos->next = this;
        prev = pos;
    }
};
template <class T> struct FrameQueueT {
    FrameLinkT<T> head;
    FrameLinkT<T> *tail;
    __forceinline void erase(FrameLinkT<T> *node) {
        if (tail == node) {
            tail = node->prev;
        }
        node->reset();
    }
    __forceinline void append(FrameLinkT<T> *node) {
        node->after(tail);
        node->owner = this;
        tail = node;
    }
    __forceinline void prepend(FrameLinkT<T> *node) {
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
using FrameLink = FrameLinkT<Frame>;
// The base of the script-bearing actor owns its primary frame and linked frames.
struct ScriptHost {
    __declspec(dllexport) ScriptHost();
    virtual ~ScriptHost() noexcept(false);
    virtual int status() { return 0; }
    virtual int resolve_int(int) { return 0; }
    virtual int *resolve_idst(int) { return nullptr; }
    virtual float resolve_float(int) { return 0.f; }
    virtual float *resolve_fdst(int) { return nullptr; }
    unsigned state, current_id;
    Frame *active;
    Frame primary;
    Archive *archive;
    FrameLink head;
    __declspec(dllexport) void f_40f2f0();
};
static_assert(sizeof(ScriptHost)==0x122c);
struct Context : ScriptHost {
    int resolve_int(int) override = 0;
    int *resolve_idst(int) override = 0;
    float resolve_float(int) override = 0;
    float *resolve_fdst(int) override = 0;
    int f_5682d0(int id, int first);
    __declspec(dllexport) FrameLink *f_5682a0(int key);
    unsigned flags=0;
    __declspec(dllexport) void f_40f220();
    __declspec(dllexport) Byte *f_40f390();
    __declspec(noinline) int f_56b4e0(float delta);
    __declspec(noinline) void f_436a40(const char *name);
    __declspec(dllexport) int f_56bf30(const char *name);
};
#include "motion.h"
static_assert(sizeof(Instruction) == 16 && sizeof(Tagged) == 8);
static_assert(__builtin_offsetof(Context, archive) == 0x1218 &&
              __builtin_offsetof(Archive, items) == 0x20c);
static_assert(__builtin_offsetof(Frame, owner) == 0x1018 && __builtin_offsetof(Frame, stack) == 12);

static_assert(sizeof(Frame) == 0x1208 && __builtin_offsetof(Frame, rank) == 0x1020 &&
              __builtin_offsetof(Frame, lines) == 0x1024 && __builtin_offsetof(Context, head) == 0x121c);
extern "C" __declspec(noreturn) void __fastfail(unsigned);
struct Lock {
    unsigned state[11];
    int depth;
    inline void lock();
    inline void unlock() noexcept;
};
struct StorageLock : Lock {
    inline void lock();
};
class debug_memory_resource final : public std::pmr::memory_resource {
  public:
    ~debug_memory_resource() override {}
    void *do_allocate(unsigned, unsigned) override;
    void do_deallocate(void *, unsigned, unsigned) override;
    bool do_is_equal(const std::pmr::memory_resource &) const noexcept override { return true; }
};
extern "C" {
extern StorageLock allocation_guard;
void *__cdecl clear_bytes(void *, int, unsigned);
void __cdecl report_missing(const char8_t *, ...);
int __cdecl enter(Lock *) noexcept;
int __cdecl leave(Lock *) noexcept;
__declspec(noreturn) void __cdecl raise_error(int);
}

// Hold only a successful acquisition. A saturated count must be rolled
// back before reporting error 6, with no further unlock.
class StreamLock {
    Lock &lock;
    bool owned;

  public:
    explicit StreamLock(Lock &v) : lock(v), owned(enter(&v) == 0) {
        if (owned && lock.depth == 0x7fffffff) {
            --lock.depth;
            raise_error(6);
        }
    }
    bool acquired() const noexcept { return owned; }
    StreamLock(const StreamLock &) = delete;
    StreamLock &operator=(const StreamLock &) = delete;
    ~StreamLock() noexcept {
        if (owned) {
            leave(&lock);
        }
    }
};

extern "C" void __cdecl free_frame(void *) noexcept;

static_assert(sizeof(Context) == 0x1230);
