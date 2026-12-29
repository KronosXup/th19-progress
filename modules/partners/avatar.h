// The two iteration starts are 700 and 1290. Each step is 128h. The second
// loop stops at the player's focus selector. The same two handles take both
// reset and recall signals.
struct GridPoint {
    int x, y;
    __forceinline GridPoint operator+(GridPoint b) const {
        return {int(unsigned(x) + unsigned(b.x)), int(unsigned(y) + unsigned(b.y))};
    }
};
struct Satellite {
    int enabled;
    u8 before_target[0x70 - 4];
    GridPoint goal, current, offset[2];
    u8 to_handles[0xdc - 0x90];
    Handle first, second;
    u8 to_state[0x100 - 0xe4];
    int reset;
    unsigned control;
    u8 to_callback[0x11c - 0x108];
    void(__fastcall *step)(Satellite *);
    u8 other[8];
};
static_assert(sizeof(Satellite) == 0x128 && __builtin_offsetof(Satellite, first) == 0xdc &&
              __builtin_offsetof(Satellite, reset) == 0x100 &&
              __builtin_offsetof(Satellite, step) == 0x11c);
struct AvatarMotion {
    u8 early[0x10];
    int mode;
    unsigned flags;
    u8 to_display[0x50 - 0x18];
    Object display;
    u8 after_display[8];
    Vec center;
    int grid_x, grid_y;
    u8 gap[0x6f8 - 0x6a0];
    int remember, spare;
    Satellite a[10], b[12];
    int focused;
    u8 after_focus[0x20f4 - 0x2074];
    Vec delta, previous_delta;
    int change_x, change_y;
    int approach, age;
    __declspec(dllexport) void f_42fce0(int dx, int dy);
    __declspec(dllexport) void f_42fe80();
    __declspec(noinline) void f_42fef0(int mode);
    __declspec(noinline) void f_42ff80(float x, float y);
    __declspec(dllexport) void f_412b30();
    __declspec(dllexport) void f_412ba0();
    __declspec(dllexport) int f_546d10(Satellite *s);
};
static_assert(__builtin_offsetof(AvatarMotion, a) == 0x700 &&
              __builtin_offsetof(AvatarMotion, b) == 0x1290 &&
              __builtin_offsetof(AvatarMotion, focused) == 0x2070 &&
              __builtin_offsetof(AvatarMotion, delta) == 0x20f4 &&
              __builtin_offsetof(AvatarMotion, age) == 0x2118);
struct TurnState {
    u8 other[0x24];
    Angle heading;
    __declspec(noinline) void f_42ffe0(float n);
};
