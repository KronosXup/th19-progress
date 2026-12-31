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
    u8 before_visuals[0x44 - 0x18];
    Bank *visuals;
    u8 to_display[8];
    Object display;
    Handle focus_effect;
    u32 other_effect;
    Vec center;
    int grid_x, grid_y;
    u8 gap[0x6cc - 0x6a0];
    int focus_delay;
    u8 movement_misc[0x6f0 - 0x6d0];
    int input_x, input_y;
    int remember, spare;
    Satellite a[10], b[12];
    int focused;
    u8 after_focus[0x209c - 0x2074];
    Clock crossing;
    u8 to_rates[0x20e4 - 0x20b0];
    int normal, slow, normal_diagonal, slow_diagonal;
    Vec delta, previous_delta;
    int change_x, change_y;
    int approach, age;
    float speed_factor;
    Vec drift;
    GridPoint trail[33];
    u8 to_scale[0x226c - 0x2234];
    float focus_scale;
    u8 to_turn[0x22e8 - 0x2270];
    int turn_left, leave_left, turn_right, leave_right;
    u8 to_side[0x14c40 - 0x22f8];
    int side_number;
    DropSide *side_data;
    __declspec(noinline) void reset_rear(int);
    __declspec(dllexport) void support_546ed0();
    __declspec(dllexport) void support_42fce0(int dx, int dy);
    __declspec(dllexport) void support_42fe80();
    __declspec(noinline) void support_42fef0(int mode);
    __declspec(noinline) void support_42ff80(float x, float y);
    __declspec(dllexport) void support_412b30();
    __declspec(dllexport) void support_412ba0();
    __declspec(dllexport) int support_546d10(Satellite *s);
};
static_assert(__builtin_offsetof(AvatarMotion, a) == 0x700 &&
              __builtin_offsetof(AvatarMotion, b) == 0x1290 &&
              __builtin_offsetof(AvatarMotion, focused) == 0x2070 &&
              __builtin_offsetof(AvatarMotion, delta) == 0x20f4 &&
              __builtin_offsetof(AvatarMotion, age) == 0x2118);
struct TurnState {
    u8 other[0x24];
    Angle heading;
    __declspec(noinline) void support_42ffe0(float n);
};

static_assert(__builtin_offsetof(AvatarMotion, focus_effect) == 0x684 &&
              __builtin_offsetof(AvatarMotion, normal) == 0x20e4 &&
              __builtin_offsetof(AvatarMotion, trail) == 0x212c &&
              __builtin_offsetof(AvatarMotion, side_data) == 0x14c44 &&
              __builtin_offsetof(Object, secondary) == 0x5c &&
              __builtin_offsetof(Object, size_dirty) == 0x4b9);