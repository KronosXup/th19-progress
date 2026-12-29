#pragma once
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
    __forceinline Value *args() { return reinterpret_cast<Value *>(this + 1); }
    __forceinline bool resolves(int n) { return (mask & (1u << n)) != 0; }
};
struct Section {
    Byte prefix[16];
};
struct Entry {
    const char *name;
    Section *section;
};
struct Context;
struct Archive {
    int format, files, count;
    void *objects[128];
    Entry *items;
    __forceinline int find(const char *name);
    __declspec(dllexport) int f_56bab0(const char *name);
    __declspec(dllexport) int f_56beb0(Context *o, const char *name);
};
struct Stack {
    __forceinline int consume(Value *out, char kind);
    Value storage[1024];
    int top, base;
    __forceinline Byte *at(int bytes) { return reinterpret_cast<Byte *>(storage) + bytes; }
    __forceinline Value *local(int offset) { return reinterpret_cast<Value *>(at(base + offset)); }
    __forceinline Tagged *cell(int offset) { return reinterpret_cast<Tagged *>(at(top + offset)); }
    __declspec(dllexport) int f_56bc00(int bytes);
    __forceinline int copy(int off, Value *out, char type);
    __declspec(dllexport) int f_56bc50(int offset, Value *out, char type);
};
struct Frame {
    float time;
    int section, position;
    Stack stack;
    int unknown;
    Context *owner;
    int auxiliary;
    unsigned rank;
    struct Line {
        Byte state[40];
        int frames;
        int mode;
    };
    Line lines[8];
    int bases[8], sources[16];
    unsigned reserved;
    __declspec(noinline) int step(float delta);
    __forceinline Instruction *instruction();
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
using FrameLink = Link<Frame>;
struct Context {
    virtual void first() = 0;
    virtual void second() = 0;
    virtual int resolve_int(int) = 0;
    virtual int *resolve_idst(int) = 0;
    virtual float resolve_float(int) = 0;
    virtual float *resolve_fdst(int) = 0;
    unsigned prefix[2];
    Frame *active;
    Frame primary;
    Archive *archive;
    FrameLink head;
    __declspec(dllexport) FrameLink *f_5682a0(int key);
    unsigned flags;
    Byte payload[1];
    __declspec(dllexport) void f_40f220();
    __declspec(dllexport) void f_40f2f0();
    __declspec(dllexport) Byte *f_40f390();
    __declspec(noinline) int f_56b4e0(float delta);
    __declspec(noinline) void f_436a40(const char *name);
    __declspec(dllexport) int f_56bf30(const char *name);
};
struct Enemy {
    Byte fields[0x5170];
    unsigned flags;
    Byte other[0x55c8 - 0x5174];
    Context *context;
    __declspec(dllexport) int f_50c1b0(int index);
    __declspec(noinline) float f_50c1d0(int index);
    __declspec(dllexport) int *f_50d050(int index);
    __declspec(dllexport) float *f_50d060(int index);
};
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
};
extern "C" {
extern Lock allocation_guard;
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

static_assert(__builtin_offsetof(Context, payload) == 0x1230);
