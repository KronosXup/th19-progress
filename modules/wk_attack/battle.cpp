#include "timers.h"

// These are views onto independent timer owners. The slot and timer offsets
// vary, while the lazy initialization of the 20-byte timer is shared.
struct State40f920 {
    Byte other[0xb0];
    int state;
    Timer age;
    __declspec(dllexport) void f_40f920(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State413ab0 {
    Byte other[0x1c8];
    Timer age;
    Byte gap[0x310 - 0x1dc];
    int state;
    __declspec(dllexport) void f_413ab0(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State414760 {
    Byte other[0x18c];
    Timer age;
    Byte gap[0x1d8 - 0x1a0];
    int state;
    __declspec(dllexport) void f_414760(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State416830 {
    Byte other[0xec];
    Timer age;
    Byte gap[0x138 - 0x100];
    int state;
    __declspec(dllexport) void f_416830(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State431620 {
    Byte other[0x20];
    int state;
    Byte gap[0x614 - 0x24];
    Timer age;
    __declspec(dllexport) void f_431620(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct Countdown {
    Byte other[0x10];
    Timer age, secondary;
    Byte gap[0x10c - 0x38];
    int counter;
    Byte more[0x1f4 - 0x110];
    int current, previous, phase;
    __declspec(dllexport) void f_416bd0(int next) {
        phase = next;
        assign_time(age, 0);
    }
    __declspec(dllexport) void f_416ca0(int next) {
        previous = current;
        current = next;
        phase = 0;
        assign_time(age, 0);
        assign_time(secondary, 0);
        counter = 0;
    }
};
static_assert(sizeof(Countdown) == 0x200);
struct TimingPair {
    Byte other[0x28];
    Timer first, second;
    __declspec(dllexport) void f_40ec10() { assign_time(first, 0); }
    __declspec(dllexport) void f_40ecf0() { assign_time(second, 0); }
};
struct Change {
    Byte other[0x2c];
    int previous, current, step;
    __forceinline void change(int next) {
        previous = current;
        current = next;
        step = 0;
    }
};
struct State40a770 : Change {
    int extra;
    Timer age;
    __declspec(dllexport) void f_40a770(int next) {
        change(next);
        assign_time(age, 0);
    }
};
struct State431b60 : Change {
    Timer age;
    __declspec(dllexport) void f_431b60(int next) {
        change(next);
        assign_time(age, 0);
    }
};
struct TimedPosition {
    Byte ignored[0x88];
    Timer age;
    Vec3 position;
    __forceinline int start(const Vec3 *at) {
        assign_time(age, 0);
        position = *at;
        return 0;
    }
};
struct Spawn417b10 : TimedPosition {
    __declspec(dllexport) int f_417b10(const Vec3 *at) { return start(at); }
};
struct Spawn53b110 : TimedPosition {
    __declspec(dllexport) int f_53b110(const Vec3 *at) { return start(at); }
};
struct Spawn420300 : TimedPosition {
    Byte other[0x10c - 0xa8];
    int duration;
    __declspec(dllexport) int f_420300(const Vec3 *at) {
        start(at);
        duration = 10;
        return 0;
    }
};
struct FrameOrigin {
    Byte other[0x12800];
    Timer age;
    __declspec(dllexport) void f_430050(int when) { assign_time(age, when); }
};

struct Record {
    Word a, b, c, d, e, f, g, h, i, j, k, l, m, n, o;
    __declspec(dllexport) Record *f_40e5d0() {
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        e = 0;
        f = 0;
        g = 0;
        h = 0;
        i = 0;
        j = 0;
        k = 0;
        l = 0;
        m = 0;
        n = 0;
        o = 0;
        return this;
    }
};
struct LinkRecord {
    Word a, b, c, d, e;
    Word f, g, h, i, j, k;
    Link node;
    __declspec(dllexport) LinkRecord *f_415d20() {
        f = 0;
        g = 0;
        h = 0;
        i = 0;
        j = 0;
        k = 0;
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        e = 0;
        node.item = nullptr;
        node.next = nullptr;
        node.prev = nullptr;
        node.owner = nullptr;
        return this;
    }
};

#include "sprite.inl"
extern "C" void __cdecl release_sized(void *, unsigned) noexcept;
#include "arena.h"
#include "arena.inl"
#include "bounded.h"
#include "motion.inl"
#include "formation_queue.inl"
#include "formations.inl"
#include "clock_family.inl"
struct Settings {
    Word before[15];
    int side;
    Word after[5];
};
struct Configured {
    Word other;
    Settings parameters;
    Timer age;
    Byte a[0x128 - 0x6c];
    Link node;
    Byte b[0x774 - 0x138];
    Identity binding;
    __declspec(dllexport) int f_417710(const Settings *input) {
        parameters = *input;
        assign_time(age, 0);
        node.init(this);
        binding.attach(parameters.side);
        return 0;
    }
};
static_assert(sizeof(Configured) == 0x77c);
struct SideOwner {
    Byte other[0x38];
    Identity binding;
    __declspec(dllexport) void f_4edaf0(int side) { binding.attach(side); }
};
struct FirstNode {
    Byte a[0x94];
    Link node;
    Byte b[0x6e4 - 0xa4];
    Identity binding;
    __declspec(dllexport) int f_51c600(int side) {
        binding.attach(side);
        node.init(this);
        return 0;
    }
};
struct SecondNode {
    Byte a[0x50];
    Link node;
    Byte b[0x70 - 0x60];
    Identity binding;
    __declspec(dllexport) int f_51ce00(int side) {
        binding.attach(side);
        node.init(this);
        return 0;
    }
};
struct PlayerBinding {
    Byte other[0x11c];
    int index;
    Byte *state;
    Side *context;
    __forceinline void init(int side) {
        index = side;
        context = &sides[side];
        state = context->player + 0x22f8;
    }
};
struct FirstBinding : PlayerBinding {
    __declspec(dllexport) void f_54f2c0(int side) { init(side); }
};
struct SecondBinding : PlayerBinding {
    __declspec(dllexport) void f_54f300(int side) { init(side); }
};
struct Phases {
    Timer a, b, c;
    Word first, other, second;
    Byte more[0x64 - 0x48];
    Identity binding;
    __declspec(dllexport) void f_545a90(int side) {
        assign_time(a, 0);
        second = 0;
        first = 0;
        assign_time(c, 0);
        assign_time(b, 0);
        binding.attach(side);
    }
};

struct StartingAttackPool;
struct AttackPoolEntry {
    Node link;
    Word flags;
    Handle display;
    Byte reserved[0x9c-0x18];
    Word phase;
    Byte after_phase[0xdc-0xa0];
    Word region_id;
    Byte after_id[0x118-0xe0];
    Word ownership_mask;
    int side;
    StartingAttackPool *state;
    Side *context;
    __declspec(dllexport) __declspec(noinline) void f_54f020();
    __forceinline void initialize(int n, Side *s, Queue &q) {
        Node *node=&link;
        side=n;
        context=s;
        Byte *p=s->player+0x22f8;
        node->object=reinterpret_cast<Record *>(this);
        state=reinterpret_cast<StartingAttackPool *>(p);
        node->previous=nullptr;
        node->next=nullptr;
        node->owner=nullptr;
        Node *tail=q.tail;
        if (tail->next) {
            node->next=tail->next;
            tail->next->previous=node;
        }
        tail->next=node;
        node->previous=tail;
        node->owner=&q;
        q.tail=node;
    }
};
namespace AttackAngles {
    __forceinline float wrap(float v) {
        float const pi=3.1415927410125732f;
        float const two=2.f;
        if (v>pi) {
            int i=0;
            do {
                v-=pi*two;
                if (i++>32) break;
            } while (v>pi);
        } else if (v< -pi) {
            int i=0;
            do {
                v+=pi*two;
                if (i++>32) break;
            } while(v< -pi);
        }
        return v;
    }
}
__forceinline void ensure_timer(Timer &v) {
    if (!(v.flags&1)) {
        unsigned flags=v.flags|1;
        v.current=0;
        v.fraction=0.f;
        v.slot=0;
        v.flags=flags;
    }
}
struct StartingAttackPool {
    AttackPoolEntry slots[256];
    Timer a,b,c;
    Queue active,free;
    Word serial;
    Word reserved;
    Word progress[30];
    Word player_value, unknown;
    float direction;
    Word phase;
    Timer elapsed;
    Byte pad2[0x12938-0x12930];
    int side;
    Side *context;
    __declspec(dllexport) void f_54f340(int n);
    __declspec(dllexport) void f_54f5e0();
};
static_assert(sizeof(AttackPoolEntry)==0x128 && __builtin_offsetof(StartingAttackPool,a)==0x12800 && __builtin_offsetof(StartingAttackPool,active)==0x1283c && __builtin_offsetof(StartingAttackPool,free)==0x12864 && __builtin_offsetof(StartingAttackPool,serial)==0x1288c && __builtin_offsetof(StartingAttackPool,direction)==0x12914 && __builtin_offsetof(StartingAttackPool,side)==0x12938);
void StartingAttackPool::f_54f340(int n) {
    side=n;
    Side *s=&sides[n];
    context=s;
    player_value=*reinterpret_cast<Word *>(s->player+0x2238);
    active.reset(nullptr);
    free.reset(nullptr);
    for (auto &slot:slots)
        slot.initialize(n,s,free);
    assign_time(a,-1);
    assign_time(b,-1);
    assign_time(c,0);
    float angle=-3.1415927410125732f/2.f;
    direction=AttackAngles::wrap(angle);
    phase=0;
    assign_time(elapsed,0);
    serial=1;
}
extern "C" void *__cdecl pool_clear_memory(void *,int,unsigned);
template <> __forceinline void clear_all<Word>(Word *items,unsigned n) { pool_clear_memory(items,0,n*sizeof(Word)); }

static_assert(__builtin_offsetof(AttackPoolEntry,display)==0x14 &&
              __builtin_offsetof(AttackPoolEntry,phase)==0x9c &&
              __builtin_offsetof(AttackPoolEntry,region_id)==0xdc &&
              __builtin_offsetof(AttackPoolEntry,ownership_mask)==0x118 &&
              __builtin_offsetof(StartingAttackPool,progress)==0x12894);
struct RegionPool;
struct RegionEntry {
    Word flags;
    Node link;
    Word status;
    Byte payload[0x90-0x18];
    Word id;
    Byte rest[0xc4-0x94];
    Side *context;
    __declspec(dllexport) __declspec(noinline) void retire();
};
struct RegionPool {
    Byte storage[0x6414];
    Queue active,free;
    __declspec(dllexport) __declspec(noinline) RegionEntry *find(unsigned id);
};
static_assert(sizeof(RegionEntry)==0xc8 && __builtin_offsetof(RegionEntry,id)==0x90 && __builtin_offsetof(RegionPool,free)==0x643c);
__forceinline Node *scan_start(Queue &q) {
    if (q.nexts[q.level]) {
        if (++q.level>=4) q.level=3;
    }
    Node *p=q.head.next;
    if (p) q.nexts[q.level]=p->next;
    else q.nexts[q.level]=nullptr;
    return p;
}
__forceinline Node *scan_next(Queue &q) {
    Node *p=q.nexts[q.level];
    if (p) q.nexts[q.level]=p->next;
    return p;
}
__forceinline void scan_end(Queue &q) {
    q.nexts[q.level]=nullptr;
    if (q.level>0) --q.level;
}
__forceinline void detach_node(Node *node, Node **previous) {
    auto *owner=static_cast<Queue *>(node->owner);
    if (owner && owner->tail==node)
        owner->tail=*previous;
    if (node->next)
        node->next->previous=*previous;
    if (*previous)
        (*previous)->next=node->next;
    node->next=nullptr;
    *previous=nullptr;
    node->owner=nullptr;
}
__forceinline void push_free(Queue &q,Node *node,Node **previous) {
    Node *head=&q.head;
    if (head->next) {
        node->next=head->next;
        head->next->previous=node;
    }
    head->next=node;
    *previous=head;
    head->owner=&q;
    if (q.tail==head)
        q.tail=node;
}
RegionEntry *RegionPool::find(unsigned key) {
    if (key) {
        for (auto *p=scan_start(active);p;p=scan_next(active)) {
            auto *entry=reinterpret_cast<RegionEntry *>(p->object);
            if (entry->id==key) {
                scan_end(active);
                return entry;
            }
        }
        scan_end(active);
    }
    return nullptr;
}
void RegionEntry::retire() {
    Word old=id;
    if (old) {
        auto *pool=static_cast<RegionPool *>(context->regions);
        Node **previous=&link.previous;
        detach_node(&link,previous);
        if (!(flags&id))
            push_free(pool->free,&link,previous);
        status &= ~1u;
        id=0;
        if (flags&old)
            return_storage(this);
    }
}
void AttackPoolEntry::f_54f020() {
    phase=0;
    display.dispose();
    if (context->regions) {
        auto *pool=static_cast<RegionPool *>(sides[(region_id&0xf0000u)!=0].regions);
        if (auto *entry=pool->find(region_id))
            entry->retire();
    }
    Node **previous=&link.previous;
        detach_node(&link,previous);
    if (!(flags&ownership_mask))
        push_free(state->free,&link,previous);
    Word old=flags;
    flags=0;
    if (old&ownership_mask)
        return_storage(this);
}
void StartingAttackPool::f_54f5e0() {
    for (auto *p=scan_start(active);p;p=scan_next(active))
        reinterpret_cast<AttackPoolEntry *>(p->object)->f_54f020();
    scan_end(active);
    assign_time(a,-1);
    assign_time(b,-1);
    assign_time(c,0);
    fill_slots(progress,0u);
}
