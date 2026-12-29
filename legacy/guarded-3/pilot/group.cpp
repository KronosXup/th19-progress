// Independent C++ descriptions for selected TH19 v1.10c routines.
// The translation unit is used for compilation only.

template <class Clock> inline void apply_step(Clock& clock, float delta, float start) {
    clock.current = static_cast<int>(start + delta);
    clock.fraction = start + delta;
}

using u32 = unsigned;
using u8 = unsigned char;

extern "C" void* __cdecl clear_bytes(void*, int, unsigned);
struct Timer {
    void operator++(int);
    int previous, current;
    float fraction;
    unsigned slot, flags;
    void f_402650(int n);
    bool f_402690(int n);
    bool f_402760(int n);
    float f_402770();
};
void Timer::f_402650(int n) {
    if (!(flags & 1)) {
        current = 0;
        fraction = 0;
        slot = 0;
        flags |= 1;
    }
    current = n;
    fraction = static_cast<float>(n);
    previous = int(unsigned(n) - 1u);
}
bool Timer::f_402690(int n) {
    return current <= n;
}
bool Timer::f_402760(int n) {
    return current >= n;
}
float Timer::f_402770() {
    return fraction;
}
struct Vec {
    float x, y, z;
    Vec* f_4026a0(float, float, float);
    Vec* f_402780();
};
Vec* Vec::f_4026a0(float a, float b, float c) {
    x = a;
    y = b;
    z = c;
    return this;
}
Vec* Vec::f_402780() {
    x = 0;
    y = 0;
    z = 0;
    return this;
}

struct Params {
    unsigned v[5];
    Timer timer;
    unsigned tag, reserved;
    void f_402b90(unsigned n);
    void f_402be0(const unsigned* n);
    void f_402ba0();
};
void Params::f_402b90(unsigned n) {
    tag = n;
}
void Params::f_402be0(const unsigned* n) {
    v[3] = *n;
}
void Params::f_402ba0() {
    Timer* t = &timer;
    if (!(t->flags & 1)) {
        t->current = 0;
        t->fraction = 0;
        t->slot = 0;
        t->flags |= 1;
    }
    t->current = 0;
    t->fraction = 0;
    t->previous = -1;
}

// Runtime calls are external. No C++ runtime or game is linked.
struct Lock {
    unsigned state[11];
    int depth;
};
extern "C" {
extern Lock stream_guard;
int __cdecl enter(Lock*);
int __cdecl leave(Lock*);
__declspec(noreturn) void __cdecl raise_error(int);
}

// Hold only a successful acquisition. A saturated count must be rolled
// back before reporting error 6, with no further unlock.
class StreamLock {
    Lock& lock;
    bool owned;

  public:
    explicit StreamLock(Lock& v) : lock(v), owned(enter(&v) == 0) {
        if (owned && lock.depth == 0x7fffffff) {
            --lock.depth;
            raise_error(6);
        }
    }
    bool acquired() const noexcept {
        return owned;
    }
    StreamLock(const StreamLock&) = delete;
    StreamLock& operator=(const StreamLock&) = delete;
    ~StreamLock() noexcept {
        if (owned) {
            leave(&lock);
        }
    }
};

struct Rng {
    u32 reserved, seed, unknown1, unknown2, range, last;
    u32 advance() noexcept {
        const unsigned long long product = static_cast<unsigned long long>(seed) * 0xbc8fu;
        seed = static_cast<u32>(product % 0x7fffffffu);
        return seed;
    }
    u32 f_402540();
    u32 f_402630(u32 n);
    float f_4042b0();
    float f_404b70();
    float f_404bd0(float);
    float f_404c40();
    float f_404c90(float);
};
u32 Rng::f_402540() {
    StreamLock hold(stream_guard);
    if (!hold.acquired()) {
        raise_error(5);
    }
    last = advance();
    const u32 value = last % range;
    return value;
}
u32 Rng::f_402630(u32 n) {
    return n ? f_402540() % n : 0;
}
float Rng::f_4042b0() {
    const float v = float(f_402540());
    float half = float(range) / 2.0f;
    float denom = half - 1.0f;
    return (v / denom - 1.0f) * 3.1415927410125732f;
}
float Rng::f_404b70() {
    const float v = float(f_402540());
    const float denom = float(range) / 2.0f - 1.0f;
    return v / denom - 1.0f;
}
float Rng::f_404bd0(float r) {
    const float v = float(f_402540());
    float half = float(range) / 2.0f;
    float denom = half - 1.0f;
    return (v / denom - 1.0f) * r;
}
float Rng::f_404c40() {
    const float v = float(f_402540());
    return v / (float(range) - 1.0f);
}
float Rng::f_404c90(float r) {
    const float v = float(f_402540());
    return v / (float(range) - 1.0f) * r;
}
// Caller fixtures, excluded from matching.
extern "C" __declspec(dllexport) float angle(Rng* p) {
    return p->f_4042b0();
}
extern "C" __declspec(dllexport) float unit(Rng* p) {
    return p->f_404c40();
}
extern "C" __declspec(dllexport) float semi(Rng* p, float r) {
    return p->f_404c90(r);
}
extern "C" __declspec(dllexport) float symm(Rng* p) {
    return p->f_404b70();
}
extern "C" __declspec(dllexport) float symmr(Rng* p, float r) {
    return p->f_404bd0(r);
}

struct Node {
    u8 pad1[0x4bc];
    u32 flags;
    u8 pad2[0x564 - 0x4c0];
    Node* parent;
    u32 other;
    float value;
    float f_4049d0();
};
float Node::f_4049d0() {
    if (parent && !(flags & 256)) {
        return parent->f_4049d0();
    }
    return value;
}

struct Global {
    float rate;
    void f_404a10(float speed);
};
extern "C" Global game_speed;
void Global::f_404a10(float speed) {
    rate = speed;
}

extern "C" float* speed_slots[];
void Timer::operator++(int) {
    if (slot >= 1) {
        slot = 0;
    }
    float* s = speed_slots[slot];
    previous = current;
    if (s) {
        if (*s > 0.99f && *s < 1.01f) {
            current = int(unsigned(current) + 1u);
            fraction += 1.0f;
        } else {
            apply_step(*this, *s, fraction);
        }
        return;
    }
    current = int(unsigned(current) + 1u);
    fraction += 1.0f;
}
struct AnimTimer {
    int previous, current;
    float fraction;
    unsigned slot;
    void operator--(int);
    void f_4d5d30(float n);
    void f_4d5d50(float d);
    void f_4d6970();
};
void AnimTimer::f_4d5d30(float n) {
    previous = current;
    fraction += n;
    current = static_cast<int>(fraction);
}

void AnimTimer::operator--(int) {
    if (slot >= 1) {
        slot = 0;
    }
    float* s = speed_slots[slot];
    previous = current;
    if (s && !(*s > 0.99f && *s < 1.01f)) {
        float d = *s * -1.0f;
        fraction = d + fraction;
        current = int(fraction);
    } else {
        fraction -= 1.0f;
        current = int(fraction);
    }
}
void AnimTimer::f_4d5d50(float d) {
    if (slot >= 1) {
        slot = 0;
    }
    float* s = speed_slots[slot];
    previous = current;
    if (s && !(*s > 0.99f && *s < 1.01f)) {
        d *= *s;
    }
    fraction += d;
    current = int(fraction);
}
void AnimTimer::f_4d6970() {
    if (slot >= 1) {
        slot = 0;
    }
    float* s = speed_slots[slot];
    previous = current;
    if (s && !(*s > 0.99f && *s < 1.01f)) {
        apply_step(*this, *s, fraction);
    } else {
        current = int(unsigned(current) + 1u);
        fraction += 1.0f;
    }
}
extern "C" __declspec(dllexport) void scale_step(AnimTimer* t, float d) {
    t->f_4d5d50(d);
}

struct Input {
    u32 raw, prev_raw, mask_a, mask_b, pressed, released;
    u32 count_a[32], count_b[32], unk_118[32], count_c[32], unk_218[32];
    u32 more[6], mask_ac, tail[3];
    Input* f_402310();
    void f_402260();
};
Input* Input::f_402310() {
    prev_raw = 0;
    mask_a = 0;
    mask_b = 0;
    pressed = 0;
    released = 0;
    clear_bytes(count_a, 0, sizeof(count_a));
    clear_bytes(count_b, 0, sizeof(count_b));
    clear_bytes(unk_118, 0, sizeof(unk_118));
    clear_bytes(count_c, 0, sizeof(count_c));
    clear_bytes(unk_218, 0, sizeof(unk_218));
    more[0] = 0;
    more[1] = 0;
    more[2] = 0;
    more[3] = 0;
    more[4] = 0;
    more[5] = 0;
    mask_ac = 0;
    tail[0] = 0;
    tail[1] = 0;
    tail[2] = 0;
    raw = 0;
    return this;
}

// Only the accessed offsets are constrained. The array is a model for all
// non-sentinel low words, not a claim about the pool capacity.
struct Handle {
    u32 v;
};

struct Object {
    u8 prefix[0x4d8];
    Handle handle;
    u8 more[0x644 - 0x4dc];
    unsigned char active;
    u8 tail[7];
};

struct Link {
    Object* object;
    Link* next;
};

struct Lists {
    Link* head;
    u32 spare;
    Link* other;
    u8 rest[20];
};

struct Anm {
    u8 first[0x714];
    Lists sets[2];
    Object slots[65535];
    Object* f_4cb8b0(Handle);
};
static_assert(sizeof(Timer) == 0x14 && sizeof(AnimTimer) == 0x10, "timer model");
static_assert(sizeof(Rng) == 0x18 && sizeof(Lock) == 0x30 && sizeof(Input) == 0x2c0,
              "field models");
static_assert(sizeof(Object) == 0x64c && sizeof(Lists) == 32, "layout");
Object* Anm::f_4cb8b0(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object* result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link* p = sets[g].head; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link* p = sets[g].other; p; p = p->next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].active) {
            result = nullptr;
        } else {
            result = slots[index].handle.v == h.v ? &slots[index] : nullptr;
            return result;
        }
    }
    return result;
}

namespace Math {
float f_404a70(float v) {
    float const pi = 3.1415927410125732f;
    float const two = 2.0f;
    if (v > pi) {
        int i = 0;
        do {
            v -= pi * two;
            if (i++ > 32) {
                break;
            }
        } while (v > pi);
    } else if (v < -pi) {
        int i = 0;
        do {
            v += pi * two;
            if (i++ > 32) {
                break;
            }
        } while (v < -pi);
    }
    return v;
}
} // namespace Math
extern "C" __declspec(dllexport) float normalize_angle(float value) {
    return Math::f_404a70(value);
}
using Handler = int(__cdecl*)(void*);
// Typed offsets from the recovered callback queue. Allocation and insertion are external.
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

static_assert(sizeof(Task) == 0x28, "task model");
extern "C" Task* __stdcall make_task(Handler);
extern "C" int __stdcall attach_draw(Task*, int);
extern "C" int __stdcall attach_update(Task*, int);
namespace Chain {
Task* f_4d69f0(int priority, Handler update, void* arg) {
    Task* e = make_task(update);
    e->flags |= 2u;
    e->argument = arg;
    attach_draw(e, priority);
    return e;
}
Task* f_4d6a20(int priority, Handler update, void* arg) {
    Task* e = make_task(update);
    e->flags |= 2u;
    e->argument = arg;
    attach_update(e, priority);
    return e;
}
} // namespace Chain
extern "C" __declspec(dllexport) Task* add_draw(int p, Handler f, void* a) {
    return Chain::f_4d69f0(p, f, a);
}
extern "C" __declspec(dllexport) Task* add_update(int p, Handler f, void* a) {
    return Chain::f_4d6a20(p, f, a);
}

// Call-site fixtures for the optimizer. Not part of the measured functions.
extern "C" __declspec(dllexport) void advance(AnimTimer* t, int n) {
    t->f_4d5d30(float(int(0u - unsigned(n))));
}
extern "C" __declspec(dllexport) void store(float f) {
    game_speed.f_404a10(f);
}
extern "C" __declspec(dllexport) Vec* set_vec(Vec* d, const float* p) {
    return d->f_4026a0(p[0], p[1], p[2]);
}

extern "C" __declspec(dllexport) void zero(Params* p) {
    p->f_402ba0();
}
extern "C" __declspec(dllexport) float value(Node* p) {
    return p->f_4049d0();
}
extern "C" __declspec(dllexport) void* find(Anm* p, unsigned h) {
    return p->f_4cb8b0(Handle{h});
}

void Input::f_402260() {
    mask_a = 0;
    mask_b = 0;
    mask_ac = 0;
    u32 bit = 1;
    u32 bits = raw;
    for (int i = 0; i < 32; ++i, bits >>= 1, bit *= 2) {
        if (bits & 1) {
            count_a[i] += 1;
            count_b[i] += 1;
            count_c[i] += 1;
            if (count_a[i] >= 8) {
                mask_ac |= bit;
            }
            if (count_a[i] >= 0x1a) {
                mask_a |= bit;
                count_a[i] -= 8;
            }
            if (count_b[i] >= 0x1a) {
                mask_b |= bit;
                count_b[i] -= 0xc;
            }
        } else {
            count_a[i] = 0;
            count_b[i] = 0;
            count_c[i] = 0;
        }
    }
    pressed = (prev_raw ^ raw) & raw;
    released = ~raw & (prev_raw ^ raw);
}

// Batch caller for the compilation and execution probes, outside the scored set.
extern "C" __declspec(dllexport) void sample_stream(Rng* source, u32* out, u32 count) {
    for (u32 i = 0; i < count; ++i) {
        out[i] = source->f_402540();
    }
}
