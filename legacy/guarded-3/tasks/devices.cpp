#include "inputs.h"
Input* Input::reset() noexcept {
    prev_raw = 0;
    mask_a = 0;
    mask_b = 0;
    pressed = 0;
    released = 0;
    memset(count_a, 0, sizeof(count_a));
    memset(count_b, 0, sizeof(count_b));
    memset(low_repeat, 0, sizeof(low_repeat));
    memset(count_c, 0, sizeof(count_c));
    memset(low_held, 0, sizeof(low_held));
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

void Input::update() {
    count_keys();
}

extern "C" {
Calibration joy_settings[2];
}
// The compiler must see that the live states and their backups share storage.
extern "C" {
Input device_input[8];
}
#include "input_frame.inl"

#include "input_devices.inl"

#include "input_manager.inl"

namespace Platform {
__declspec(dllexport) u32 __fastcall poll(int index) {
    Input* device = &device_input[index];
    Joystick joy{};
    joy.size = sizeof(joy);
    joy.flags = 255;
    // A failed read returns zero without overwriting the stored input.
    if (joyGetPosEx(index != 0, &joy)) {
        return 0;
    }
    // The first button supplies bit zero. The next three also confirm.
    DWORD buttons = joy.buttons;
    u32 mask = buttons & 1u;
    for (int bit = 1; bit < 4; ++bit) {
        mask |= (buttons >> bit) & 1u;
    }
    // The two independent tests use the same unsigned arithmetic on both axes.
    const auto& settings = joy_settings[index];
    for (int axis = 0; axis < 2; ++axis) {
        u32 high = axis ? settings.y_max : settings.x_max;
        u32 low = axis ? settings.y_min : settings.x_min;
        DWORD position = axis ? joy.y : joy.x;
        u32 radius = (high - low) >> 2;
        u32 center = (high + low) >> 1;
        mask |= (position > center + radius) * (axis ? 0x20 : 0x80);
        mask |= (position < center - radius) * (axis ? 0x10 : 0x40);
    }
    device->prev_raw = device->raw;
    device->raw = mask;
    device->update();
    return mask;
}
__declspec(noinline) u32 menu_buttons() {
    auto& menu = device_input[2];
    menu.prev_raw = menu.raw;
    poll(0);
    poll(1);
    u32 buttons = 0;
    for (int i = 0; i < 4; ++i) {
        Gamepad pad;
        if (XInputGetState(i, &pad) != 0) {
            continue;
        }
        u32 flags = pad.buttons;
        if (pad.trigger_left >= 30) {
            flags |= 0x10000;
        }
        if (pad.trigger_right >= 30) {
            flags |= 0x20000;
        }
        if (pad.y >= 7849) {
            flags |= 1;
        }
        if (pad.y <= -7849) {
            flags |= 2;
        }
        if (pad.x >= 7849) {
            flags |= 8;
        }
        if (pad.x <= -7849) {
            flags |= 4;
        }
        if (flags & 1) {
            buttons |= 0x10;
        }
        if (flags & 2) {
            buttons |= 0x20;
        }
        if (flags & 4) {
            buttons |= 0x40;
        }
        if (flags & 8) {
            buttons |= 0x80;
        }
        if (flags & 0xf000) {
            buttons |= 1;
        }
    }
    menu.raw = device_input[0].raw | device_input[1].raw | buttons;
    menu.update();
    return menu.raw;
}

} // namespace Platform

#include "input_aux.inl"

namespace Platform {
// Verification harness for repeated input. This caller has no reference address
// and does not count toward the match. Stop on the first nonzero menu sample.
__declspec(dllexport) u32 sample_until_input(u32 limit) {
    for (u32 i = 0; i < limit; ++i) {
        u32 keys = menu_buttons();
        if (keys != 0) {
            return keys;
        }
    }
    return 0;
}
} // namespace Platform
