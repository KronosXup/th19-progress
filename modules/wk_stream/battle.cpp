#include "state.h"
#include "targets.inl"
template <class T, unsigned N> struct Range {
    T rows[N];
    __forceinline T *at(unsigned index) {
        if (index >= N)
            out_of_range();
        return &rows[index];
    }
};
template <int N> struct Row {
    u8 bytes[N];
};
struct Rules : Range<Row<0x88>, 8> {
    __declspec(dllexport) Row<0x88> *f_40ebb0(unsigned i) { return &rows[i]; }
};
struct Channels : Range<Row<0x488>, 16> {
    __declspec(dllexport) Row<0x488> *f_40ebc0(unsigned i) { return &rows[i]; }
    __declspec(dllexport) Row<0x488> *f_40ebd0(unsigned i) { return at(i); }
};
struct Positions : Range<Vec, 16> {
    __declspec(dllexport) Vec *f_40ee00(unsigned i) { return &rows[i]; }
    __declspec(dllexport) Vec *f_40ee10(unsigned i) { return at(i); }
};
struct Numbers : Range<unsigned, 16> {
    __declspec(dllexport) unsigned *f_40ee30(unsigned i) { return at(i); }
};
struct Actions : Range<Row<44>, 24> {
    __declspec(dllexport) Row<44> *f_40ee50(unsigned i) { return at(i); }
};
struct PairSeries {
    Pair first, last, a, b;
    u8 c[0x3c - 0x20];
    int span, mode;
    __declspec(dllexport) void f_40ebf0() { span = 0; }
    __declspec(dllexport) void f_40ec00(int n) { span = n; }
    __declspec(dllexport) void f_40ec50(const Pair *) { b = zero_pair; }
    __declspec(dllexport) void f_40ec70(const Pair *) { a = zero_pair; }
    __declspec(dllexport) void f_40ec90(const Pair *p) { last = *p; }
    __declspec(dllexport) void f_40ecb0(const Pair *p) { first = *p; }
    __declspec(dllexport) void f_40ecd0(int k) { mode = k; }
};
struct TripleSeries {
    Vec first, last, a, b, current;
    u8 time[20];
    int span;
    int modes[4];
    unsigned flags;
    __declspec(dllexport) void f_40ece0() { span = 0; }
    __declspec(dllexport) void f_40ed30(int n) { span = n; }
    __declspec(dllexport) void f_40ed40(const Vec &p) { current = p; }
    __declspec(dllexport) void f_40ed60(const Vec &p) { b = p; }
    __declspec(dllexport) void f_40ed80(const Vec &p) { a = p; }
    __declspec(dllexport) void f_40eda0(const Vec &p) { last = p; }
    __declspec(dllexport) int f_40edc0(int i, int mode) {
        flags |= 1;
        return modes[i] = mode;
    }
    __declspec(dllexport) void f_40ede0(int mode) {
        flags &= ~1u;
        modes[3] = mode;
    }
};
struct ScalarSeries {
    float first, last, a, b, current;
    struct Time {
        int previous, index;
        float fraction;
        unsigned slot, flags;
        __forceinline void reset() {
            if (!(flags & 1)) {
                index = 0;
                fraction = 0;
                slot = 0;
                flags |= 1;
            }
            index = 0;
            fraction = 0;
            previous = -1;
        }
    };
    Time timer;
    int span, mode;
    __declspec(dllexport) void f_40ee70(int n, int method, const float *start, const float *end) {
        span = n;
        mode = method;
        first = *start;
        last = *end;
        current = *start;
        timer.reset();
    }
};
struct Gauge {
    u8 prefix[0x1a0];
    int value, unknown, max;
    __declspec(dllexport) int f_40ef40() {
        int hi = max;
        const int zero = 0;
        const int &under = value < zero ? zero : value;
        const int &result = (hi < value ? hi : under);
        value = result;
        return value;
    }
};
struct Select {
    u8 prefix[0x54];
    int choice;
    __declspec(dllexport) int f_40f0a0(int n) {
        choice = n;
        return choice = bounds::clamp(choice, -1, 7);
    }
};
struct Cycle {
    u8 a[0x1b4];
    int values[256], indices[256], count;
    __declspec(dllexport) int f_40f110(int i) { return values[indices[i] % count]; }
    __declspec(dllexport) void f_40f130() { count = 0; }
};
struct LargeState {
    u8 space[0xff8e8];
    int id;
    __declspec(dllexport) int f_40f100() { return id; }
    __declspec(dllexport) void f_40f1e0(int n) { id = n; }
};
struct Context {
    u8 a[12];
    float *active;
    u8 b[0x98 - 0x10];
    int value;
    __declspec(noinline) void f_40f490(float n);
    __declspec(dllexport) void f_40f4a0(int n) { value = n; }
};
void Context::f_40f490(float n) { *active -= n; }
struct Parameters {
    u8 a[0x78];
    float first, unknown, second, third;
    u8 b[0x894 - 0x88];
    Vec center;
    float spare, size;
    __declspec(noinline) void f_40f520(float x);
    __declspec(noinline) void f_40f530(float x);
    __declspec(noinline) void f_40f540(float x);
    __declspec(noinline) void f_40f550(float x);
    __declspec(dllexport) void f_40f560(const Vec &v) { center = v; }
};
void Parameters::f_40f520(float x) { size = x; }
void Parameters::f_40f530(float x) { first = x; }
void Parameters::f_40f540(float x) { second = x; }
void Parameters::f_40f550(float x) { third = x; }
extern "C" __declspec(dllexport) void adjust(Context *c, Parameters *p, float delta, float size, float x,
                                             float y, float z) {
    c->f_40f490(delta);
    p->f_40f520(size);
    p->f_40f530(x);
    p->f_40f540(y);
    p->f_40f550(z);
}
struct Trigger {
    u8 bytes[0x1030];
    u8 enabled;
    __declspec(dllexport) void f_40f140(u8 n) { enabled = n; }

    __declspec(dllexport) void f_40f4b0(int n) { scene->selected = n; }
    __declspec(dllexport) void f_40f4d0(int n) {
        round_number = n;
        round_number = bounds::clamp(round_number, 0, 999);
        world->mirror = n;
    }
};
static_assert(__builtin_offsetof(Parameters, size) == 0x8a4 &&
              __builtin_offsetof(TripleSeries, flags) == 0x64);

void CounterTable::f_40f0e0(unsigned i) { ++counts[i]; }
extern "C" __declspec(dllexport) void update_CounterTable(unsigned i) { counter_table->f_40f0e0(i); }

void World::f_40f1f0() { flags |= 0x20000; }
extern "C" __declspec(dllexport) void update_World() { world->f_40f1f0(); }

#include "serializer807.inl"
