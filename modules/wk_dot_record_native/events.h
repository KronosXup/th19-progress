// Observer boundaries. External callbacks are never run. If no observer is active the image stops.
extern "C" {
void __stdcall capture_event(unsigned size, const void *value);
void *__stdcall reserve_frame(unsigned flags);
}
int __cdecl unavailable();
struct Status {
    virtual void a() = 0;
    virtual void b() = 0;
    virtual void c() = 0;
    virtual void d() = 0;
    virtual void e() = 0;
    virtual int mode() = 0;
};
struct PeerInfo {
    unsigned header, word;
    __declspec(dllexport) __declspec(noinline) unsigned value() { return word; }
};
struct Condition {
    u8 prefix[0x158];
    int status;
    __declspec(dllexport) __declspec(noinline) PeerInfo *metadata();
    __declspec(dllexport) __declspec(noinline) Status *current();
    __declspec(dllexport) __declspec(noinline) bool available();
};
struct Conditions {
    unsigned prefix[4];
    Condition current;
};
struct PairLink : Pair {
    u8 unknowns[0x11fc - 0x109c];
    unsigned side;
    __declspec(dllexport) __declspec(noinline) void f_563600();
    __declspec(dllexport) void support_560b90();
    __declspec(dllexport) __declspec(noinline) int advance_state();
    __declspec(dllexport) __declspec(noinline) int support_560cb0();
    __declspec(dllexport) __declspec(noinline) int support_561130(unsigned unused);
    __declspec(dllexport) __declspec(noinline) int f_5623b0();
    __declspec(dllexport) __declspec(noinline) void drain();
    __declspec(dllexport) __declspec(noinline) void notify();
    __declspec(dllexport) __declspec(noinline) int first_phase();
    __declspec(dllexport) __declspec(noinline) int second_phase();
    __declspec(dllexport) __declspec(noinline) int third_phase();
    __declspec(dllexport) void f_432b00();
    __declspec(dllexport) void support_55eee0();
    __declspec(dllexport) void f_55f070();
    __declspec(dllexport) void f_5633c0();
    __declspec(dllexport) int f_560da0();
    __declspec(dllexport) int f_560e50();
    __declspec(dllexport) __declspec(noinline) int support_560f00();
    __forceinline void record_event(unsigned n, const void *p) {
        capture_event(n, p);
        notify();
    }
    __forceinline void append_event(unsigned id) {
        if (condition_available())
            actions.append(6);
        actions.append(id);
    }
    __forceinline bool condition_available();
};
static_assert(__builtin_offsetof(PairLink, side) == 0x11fc && __builtin_offsetof(PairLink, flags) == 0x70);
static_assert(__builtin_offsetof(PairLink, actions) == 0xf28 &&
              __builtin_offsetof(PairLink, outgoing) == 0xeb4);
static_assert(__builtin_offsetof(PairLink, live) == 0xe48 &&
              __builtin_offsetof(PairLink, previous) == 0xe64);
extern "C" {
PairLink *paired_state;
Conditions *condition_store;
}
__forceinline bool PairLink::condition_available() { return condition_store->current.available(); }
