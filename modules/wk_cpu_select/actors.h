#pragma once
#include "bounded.h"
using u8 = unsigned char;
using u32 = unsigned;
struct Point {
    float x, y;
};
struct Vec {
    float x, y, z;
};
struct Timer {
    int previous, current;
    float fraction;
    unsigned slot, flags;
    inline void restart() {
        if (!(flags & 1)) {
            current = 0;
            fraction = 0;
            slot = 0;
            flags |= 1;
        }
        current = 0;
        fraction = 0;
        previous = -1;
    }
};
struct Player {
    u8 other[0x68c];
    Vec position;
};
struct Counters {
    u8 a[0x24];
    int strength;
    u8 b[0x68 - 0x28];
    int remaining;
    u8 c[0x7c - 0x6c];
    int total;
    u8 d[0x90 - 0x80];
    int multiplier;
    __forceinline void award(int add) {
        total = int(unsigned(total) + unsigned(add));
        total = bounds::clamp(total, 0, 999999);
    }
    inline int value() { return strength = bounds::clamp(strength, 0, 2500); }
};
struct Mode {
    u8 a[0x18];
    int value;
};
struct StatusChain {
    u8 a[0x1c];
    Mode *mode;
};
struct Status {
    u8 a[0x28];
    int frames;
    u8 b[0x7c - 0x2c];
    unsigned flags;
    int progress;
    u8 c[0xc0 - 0x84];
    StatusChain *owner;
    __forceinline void expire() {
        if (flags & 1) {
            if (frames >= 60) {
                progress = 0;
                flags &= ~0x22u;
            } else if (owner->mode->value == 1)
                flags |= 0x20;
        }
    }
};
struct EnemyManager;
struct Side {
    int index;
    Player *player;
    EnemyManager *enemies;
    void *extra;
    Status *status;
    u8 a[0x2c - 0x14];
    Counters *stats;
    u8 b[12];
};
struct ClockFace {
    int seconds, hundredths;
    u8 pad[0x6c - 8];
};
struct Scene {
    u8 a[0x68];
    ClockFace clocks[2];
    u8 b[0x310 - 0x68 - 2 * 0x6c];
    void *screen;
};
static_assert(sizeof(Side) == 60 && __builtin_offsetof(Scene, screen) == 0x310);
extern "C" {
extern int viewport[2], round_number;
extern Scene *scene;
extern Side sides[2];
}
// Eight threshold records per entity. Names and high-level roles are inferred from the consumers.
struct Phase {
    int hp, time;
    char health_action[64], timeout_action[64];
};
static_assert(sizeof(Phase) == 0x88);
template <class T> struct List;
template <class T> struct Node {
    T *item;
    Node *next, *prev;
    List<T> *owner;
    __forceinline void unlink() {
        if (owner)
            owner->erase(this);
        else
            reset();
    }
    __forceinline void reset() {
        if (next)
            next->prev = prev;
        if (prev)
            prev->next = next;
        next = nullptr;
        prev = nullptr;
        owner = nullptr;
    }
};
template <class T> struct List {
    Node<T> head;
    Node<T> *tail;
    Node<T> *nexts[4];
    int level;
    __forceinline void erase(Node<T> *entry) {
        if (tail == entry)
            tail = entry->prev;
        entry->reset();
    }
    __forceinline Node<T> *first() {
        if (nexts[level]) {
            ++level;
            if (level >= 4)
                level = 3;
        }
        auto *p = head.next;
        if (p)
            nexts[level] = p->next;
        else
            nexts[level] = nullptr;
        return p;
    }
    __forceinline Node<T> *next() {
        auto *p = nexts[level];
        if (p)
            nexts[level] = p->next;
        return p;
    }
    __forceinline void finish() {
        nexts[level] = nullptr;
        if (level > 0)
            --level;
    }
};
struct Enemy {
    inline bool skips_primary_targeting() const {
        return ((flags >> 20) & 7) && ((flags >> 19) & 1);
    }
    u8 a[0x1278];
    Vec pos;
    u8 b[0x14fc - 0x1284];
    Timer timer;
    u8 c[0x152c - 0x1510];
    Node<Enemy> link;
    u8 c2[0x6238 - 0x153c];
    int hp, base, remaining, reserved, limit;
    u8 d[0x639c - 0x624c];
    unsigned mask, flags;
    u8 e[0x63ac - 0x63a4];
    int pause;
    u8 e2[0x63b8 - 0x63b0];
    Phase phases[8];
    u8 f[0x6858 - 0x67f8];
    unsigned id, other;
    int round, bonus;
    u8 g[0x68dc - 0x6868];
    int index;
    Side *side;
    __declspec(dllexport) const char *f_508630();
    __declspec(dllexport) const char *f_508850();
};
static_assert(__builtin_offsetof(Enemy, id) == 0x6858 && __builtin_offsetof(Enemy, phases) == 0x63b8);
static_assert(__builtin_offsetof(Enemy, flags) == 0x63a0 && sizeof(Enemy) == 0x68e4);
struct Ref {
    unsigned id;
};
struct Named {
    u8 a[0x94];
    unsigned id;
};
struct Index {
    u8 header[16];
    List<Named> nodes;
    __declspec(dllexport) Named *f_40f580(unsigned id, int);
};
struct EnemyManager {
    u8 a[0x4c];
    int count, delay;
    u8 b[0x4b4c - 0x54];
    List<Enemy> nodes;
    __declspec(dllexport) Enemy *f_40eab0();
    __declspec(dllexport) void f_40ea60();
    Node<Enemy> *current;
    int active;
    __declspec(dllexport) void f_50bdb0(Enemy *e);
    template <bool Special> __forceinline Ref *nearest(Ref *, const Point *, float);
    __declspec(noinline) Ref *f_508420(Ref *, const Point *, float);
    __declspec(noinline) Ref *f_508530(Ref *, const Point *, float);
};
static_assert(__builtin_offsetof(EnemyManager, active) == 0x4b78 && sizeof(List<Enemy>) == 40);
struct Instance {
    int head, amount;
    Timer age;
    u8 a[0x30 - 0x1c];
    Vec position;
    u8 b[0x88 - 0x3c];
    struct ChargeLine {
        int strength, start;
        u8 c[12];
        Timer elapsed;
        int initial, pending;
    } charge;
    int mode, flags;
    int side_index;
    Side *side;
    __declspec(dllexport) void f_4ed3d0(int minimum, int factor, int);
    __declspec(dllexport) int f_4ed4a0(int which);
    __declspec(dllexport) int f_4ed580();
};
struct Gate {
    u8 a[0x18];
    int state;
    u8 b[0x3c - 0x1c];
    Side *side;
    __declspec(dllexport) bool f_4ed6d0();
};
static_assert(sizeof(Instance) == 0xc8 && __builtin_offsetof(Instance, charge) + __builtin_offsetof(Instance::ChargeLine, elapsed) == 0x9c);

struct Item {
    u8 prefix[0xc80];
    Vec at;
    u8 extra[0xcc8 - 0xc8c];
    unsigned active;
};
struct PickupList {
    u8 prefix[0xff858];
    List<Item> nodes;
    __declspec(noinline) Item *f_521b70(const Point *p, float radius);
};
struct EffectRef {
    u8 prefix[16];
    unsigned id;
};
struct EffectList {
    u8 prefix[0x1283c];
    List<EffectRef> nodes;
    __declspec(dllexport) EffectRef *f_54fad0(unsigned id);
};
static_assert(__builtin_offsetof(Enemy, link) == 0x152c &&
              __builtin_offsetof(EnemyManager, current) == 0x4b74);
