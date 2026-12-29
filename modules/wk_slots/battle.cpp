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

struct SpriteEffects {
    Handle first[7],second[7],third[3],last[2];
    __declspec(dllexport) void f_513e10();
};
static_assert(__builtin_offsetof(SpriteEffects,second)==0x1c && __builtin_offsetof(SpriteEffects,third)==0x38 && __builtin_offsetof(SpriteEffects,last)==0x44);
__forceinline void retire_effects(Anm *pool,Handle *handle,int count) {
    for (int i=0;i<count;++i,++handle) {
        if (Object *obj=pool->lookup(*handle)) {
            obj->state=1;
            for (SpriteLink *child=obj->children;child;child=child->next)
                pool->mark(child->object);
        }
        handle->v=0;
    }
}
void SpriteEffects::f_513e10() {
    Anm *pool=animation;
    retire_effects(pool,first,7);
    retire_effects(pool,second,7);
    retire_effects(pool,last,2);
    retire_effects(pool,third,3);
}

struct PanelSpriteEffects {
    u8 prefix[0x40];
    Handle first[8],center,second[8],tail[2];
    __declspec(dllexport) void f_4128a0() noexcept;
};
static_assert(__builtin_offsetof(PanelSpriteEffects,first)==0x40&&__builtin_offsetof(PanelSpriteEffects,center)==0x60&&__builtin_offsetof(PanelSpriteEffects,second)==0x64&&__builtin_offsetof(PanelSpriteEffects,tail)==0x84);
__forceinline void retire_panel_one(Anm *pool,Handle &handle) {
    if (Object *obj=pool->lookup(handle)) {
        obj->state=1;
        for (SpriteLink *child=obj->children;child;child=child->next)pool->mark(child->object);
    }
    handle.v=0;
}
__forceinline void retire_panel_pair(Anm *pool,Handle *right) {
    for (int i=0;i<4;++i) {
        retire_panel_one(pool,right[i-4]);
        retire_panel_one(pool,right[i]);
    }
}
void PanelSpriteEffects::f_4128a0() noexcept {
    Anm *pool=animation;
    retire_panel_pair(pool,first+4);
    retire_panel_one(pool,center);
    retire_panel_pair(pool,second+4);
    retire_panel_one(pool,tail[0]);
    retire_panel_one(pool,tail[1]);
}

struct RegionTarget {
    Byte pad[0x88];
    Timer age;
    Vec3 target;
    __forceinline void initialize(const Vec3 *p) noexcept {
        assign_time(age,0);
        target=*p;
    }
};
struct TriggerA : RegionTarget {
    Byte reserved[0x10c-0xa8];
    Word wait,active;
    __declspec(dllexport) int f_41e550(const Vec3 *p);
};
struct TriggerB : RegionTarget {
    Byte reserved[0x118-0xa8];
    Word wait,active;
    __declspec(dllexport) int f_42e630(const Vec3 *p);
};
static_assert(__builtin_offsetof(RegionTarget,age)==0x88 && __builtin_offsetof(RegionTarget,target)==0x9c);
static_assert(__builtin_offsetof(TriggerA,wait)==0x10c && __builtin_offsetof(TriggerA,active)==0x110 && __builtin_offsetof(TriggerB,wait)==0x118 && __builtin_offsetof(TriggerB,active)==0x11c);
int TriggerA::f_41e550(const Vec3 *p) {
    if (!active) {
        initialize(p);
        wait=10;
    }
    return 0;
}
int TriggerB::f_42e630(const Vec3 *p) {
    if (!active && age.current<0) {
        initialize(p);
        wait=10;
    }
    return 0;
}
