#pragma once
#include "chain.h"
// Shared task owner. Its first three virtual entries are checked in both class tables.
struct TaskOwner {
    unsigned flags;
    Task *tick, *paint;
    TaskOwner() {
        memset(&flags, 0, sizeof(flags));
        flags |= 2;
        tick = nullptr;
        paint = nullptr;
    }
    virtual ~TaskOwner() {}
    virtual void disable() {
        if (tick) {
            tick->flags |= 2;
        }
        if (paint) {
            paint->flags |= 2;
        }
    }
    virtual void enable() {
        if (tick) {
            tick->flags &= ~2u;
        }
        if (paint) {
            paint->flags &= ~2u;
        }
    }
};
namespace Chain {
__declspec(dllexport) int __stdcall f_4d5c70(Task*, int);
}
// Device input. Only the service boundary is simulated in the execution tests.
// First four entries are live. The next four retain the pre-poll state.
struct Input {
    u32 raw, prev_raw, mask_a, mask_b, pressed, released;
    u32 count_a[32], count_b[32], low_repeat[32], count_c[32], low_held[32];
    u32 more[6], mask_ac, tail[3];
    Input* reset() noexcept;
    void update();
    __forceinline void count_keys();
};

using WORD = unsigned short;
using UINT = unsigned int;
using DWORD = unsigned long;
struct Joystick {
    DWORD size, flags, x, y, z, r, u, v, buttons, button_count, pov, reserved1, reserved2;
};
struct Calibration {
    WORD manufacturer, product;
    wchar_t product_name[32];
    UINT x_min, x_max, y_min, y_max, z_min, z_max, buttons, period_min, period_max;
    UINT r_min, r_max, u_min, u_max, v_min, v_max, capabilities, max_axes, axes, max_buttons;
    wchar_t registry_key[32];
    wchar_t driver[260];
};
struct Gamepad {
    DWORD packet;
    WORD buttons;
    u8 trigger_left, trigger_right;
    short x, y, rx, ry;
};
extern "C" {
extern Input device_input[8];
extern Calibration joy_settings[2];
__declspec(dllimport) UINT __stdcall joyGetPosEx(UINT, Joystick*) noexcept;
__declspec(dllimport) DWORD __stdcall XInputGetState(DWORD, Gamepad*) noexcept;
}
static_assert(sizeof(Input) == 0x2c0 && sizeof(Calibration) == 0x2d8);
static_assert(sizeof(Joystick) == 0x34 && sizeof(Gamepad) == 0x10);
static_assert(__builtin_offsetof(Calibration, x_min) == 0x44);
static_assert(__builtin_offsetof(Calibration, y_max) == 0x50);
using i16 = short;
using u16 = unsigned short;
struct Hardware;
struct Direct;
struct PadInfo {
    unsigned size;
    unsigned rest[10];
};
struct AxisInfo {
    unsigned size;
    unsigned offset[5];
    unsigned type;
};
struct AxisRange {
    unsigned size, headerSize, object, how;
    int low, high;
};
struct Guid {
    unsigned a, b, c, d;
};
struct DeviceInstance {
    u32 size;
    Guid instance, product;
};
// Only the called COM slots have typed argument lists. No interface is activated in tests.
struct Hardware {
    virtual int __stdcall query() = 0;
    virtual int __stdcall retain() = 0;
    virtual int __stdcall release() = 0;
    virtual int __stdcall getCaps(PadInfo*) = 0;
    virtual int __stdcall enumObjects(int(__stdcall*)(const AxisInfo*, void*), void*,
                                      unsigned) = 0;
    virtual int __stdcall getProperty() = 0;
    virtual int __stdcall setProperty(unsigned, const AxisRange*) = 0;
    virtual int __stdcall acquire() = 0;
    virtual int __stdcall unacquire() = 0;
    virtual int __stdcall getState(unsigned, void*) = 0;
    virtual int __stdcall getData() = 0;
    virtual int __stdcall setFormat(const void*) = 0;
    virtual int __stdcall setNotify() = 0;
    virtual int __stdcall setCooperative(void*, unsigned) = 0;
    virtual int __stdcall v14() = 0;
    virtual int __stdcall v15() = 0;
    virtual int __stdcall v16() = 0;
    virtual int __stdcall v17() = 0;
    virtual int __stdcall v18() = 0;
    virtual int __stdcall v19() = 0;
    virtual int __stdcall v20() = 0;
    virtual int __stdcall v21() = 0;
    virtual int __stdcall v22() = 0;
    virtual int __stdcall v23() = 0;
    virtual int __stdcall v24() = 0;
    virtual int __stdcall poll() = 0;
};
struct Direct {
    virtual int __stdcall query() = 0;
    virtual int __stdcall retain() = 0;
    virtual int __stdcall release() = 0;
    virtual int __stdcall create(const Guid&, Hardware**, void*) = 0;
    virtual int __stdcall enumerate(unsigned, int(__stdcall*)(const DeviceInstance*, void*), void*,
                                    unsigned) = 0;
};
// Types 0, 3 and 4 are keyboard profiles. 1 is DirectInput and 2 is XInput.
struct Slot {
    __forceinline Slot() noexcept;
    __forceinline void configure_joystick(int index, int number);
    int type, id;
    Hardware* device;
    int padIndex;
    Input input;
    u8 key[256];
    int extra;
};
// Four actions, menu, then up / down / left / right. Use validated key indices.
struct Bindings {
    i16 key[9];
};
struct Controller : TaskOwner {
    Controller() noexcept;
    __forceinline ~Controller() override;
    int frame, count, focus;
    Direct* direct;
    Slot slots[12];
    Hardware* keyboard;
    Hardware* pad[4];
    int selection[2];
    int wasFocused;
    int playerOrder[2];
    Bindings layout[4][5];
};
struct Pair {
    u8 unknown[0x40];
    int frame, last, wait;
    u8 more[0x98 - 0x4c];
    Input players[2];
};
static_assert(sizeof(Slot) == 0x3d4 && __builtin_offsetof(Controller, keyboard) == 0x2e10);
static_assert(__builtin_offsetof(Controller, layout) == 0x2e38 && sizeof(Controller) == 0x2fa0);
using Mutex = Lock;
extern "C" {
extern Controller* manager;
extern Pair* pair;
extern Input* input_view[4];
extern u32 system_flags;
extern Mutex input_lock;
extern void* app_handle;
extern void* window_handle;
extern Hardware* axis_target;
extern PadInfo caps;
extern u32 format_keys[6], format_pad[6];
extern u8 logger;
extern Guid di_guid, kb_guid;
extern char input_note[], di_absent[], kb_absent[], kb_invalid[], kb_error[], di_ok[];
extern char* key_names[];
extern char* pad_names[];
extern char button_text[], button_buf[10];
extern int controller_assignment[2];
extern Bindings key_layouts[2][5];
void __cdecl report(void*, const char*, ...);
int __cdecl short_text(char*, unsigned, const char*, ...);

__declspec(dllimport) int __stdcall GetKeyboardState(u8*) noexcept;
__declspec(dllimport) int __stdcall SetKeyboardState(u8*) noexcept;
__declspec(dllimport) UINT __stdcall joyGetDevCapsW(UINT, Calibration*, UINT) noexcept;
__declspec(dllimport) int __stdcall DirectInput8Create(void*, u32, const Guid&, Direct**, void*);
}
// Lock acquisition failures take different runtime error paths.
struct Hold {
    Mutex& m;
    __forceinline explicit Hold(Mutex& mm) : m(mm) {
        if (enter(&m) != 0) {
            raise_error(5);
        }
        if (m.depth == 0x7fffffff) {
            --m.depth;
            raise_error(6);
        }
    }
    __forceinline ~Hold() noexcept {
        leave(&m);
    }
};

using Bstr = wchar_t*;
// Automation variant used only for type VT_BSTR.
struct Variant {
    u16 type, reserved[3];
    union {
        Bstr text;
        double real;
    };
};
static_assert(sizeof(Variant) == 16);
struct Unknown {
    virtual int __stdcall query() = 0;
    virtual int __stdcall addRef() = 0;
    virtual int __stdcall release() = 0;
};
struct Row : Unknown {
    virtual int __stdcall qualifier() = 0;
    virtual int __stdcall get(const wchar_t*, long, Variant*, int*, long*) = 0;
};
struct Iterator : Unknown {
    virtual int __stdcall reset() = 0;
    virtual int __stdcall next(long, DWORD, Row**, DWORD*) = 0;
};
struct Services : Unknown {
    virtual int __stdcall v03() = 0;
    virtual int __stdcall v04() = 0;
    virtual int __stdcall v05() = 0;
    virtual int __stdcall v06() = 0;
    virtual int __stdcall v07() = 0;
    virtual int __stdcall v08() = 0;
    virtual int __stdcall v09() = 0;
    virtual int __stdcall v10() = 0;
    virtual int __stdcall v11() = 0;
    virtual int __stdcall v12() = 0;
    virtual int __stdcall v13() = 0;
    virtual int __stdcall v14() = 0;
    virtual int __stdcall v15() = 0;
    virtual int __stdcall v16() = 0;
    virtual int __stdcall v17() = 0;
    virtual int __stdcall enumerate(Bstr, long, void*, Iterator**) = 0;
};
struct Locator : Unknown {
    virtual int __stdcall connect(Bstr, Bstr, Bstr, Bstr, long, Bstr, void*, Services**) = 0;
};
extern "C" {
extern Guid locator_cls, locator_iid;
extern const wchar_t ns_text[], class_text[], property_text[], interface_mark[], vendor_mark[],
    vendor_format[], product_mark[], product_format[];
__declspec(dllimport) int __stdcall CoInitialize(void*);
__declspec(dllimport) int __stdcall CoCreateInstance(const Guid&, Unknown*, u32, const Guid&,
                                                     void**);
__declspec(dllimport) void __stdcall CoUninitialize();
__declspec(dllimport) int __stdcall CoSetProxyBlanket(Unknown*, u32, u32, wchar_t*, u32, u32,
                                                      void*, u32);
__declspec(dllimport) Bstr __stdcall SysAllocString(const wchar_t*);
__declspec(dllimport) void __stdcall SysFreeString(Bstr);
__declspec(dllimport) void __stdcall VariantInit(Variant*);
int __cdecl read_hex(const wchar_t*, const wchar_t*, ...);
const wchar_t* __cdecl find_text(const wchar_t*, const wchar_t*);
}
struct DirectState {
    int x, y, z, rx, ry, rz, slide[2];
    u32 pov[4];
    u8 buttons[128];
    int velocity[8], acceleration[8], force[8];
};
static_assert(sizeof(DirectState) == 272);
extern "C" {
extern short dead_x, dead_y;
extern u8 is_active;
extern u32 pad_buttons[12];
}
__forceinline void Input::count_keys() {
    // Save raw before clearing repeat masks, as in the inlined frame loop.
    u32 bits = raw;
    mask_a = 0;
    mask_b = 0;
    mask_ac = 0;
    u32 bit = 1;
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

static_assert(sizeof(Pair) == 0x618 && __builtin_offsetof(Pair, players) == 0x98);
static_assert(sizeof(Guid) == 16 && sizeof(Bindings) == 18 && sizeof(PadInfo) == 44);
static_assert(__builtin_offsetof(Controller, selection) == 0x2e24 &&
              __builtin_offsetof(Slot, key) == 0x2d0);
static_assert(__builtin_offsetof(DirectState, buttons) == 48 &&
              __builtin_offsetof(AxisInfo, type) == 24);
