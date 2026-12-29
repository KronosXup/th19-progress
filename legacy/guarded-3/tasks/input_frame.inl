// 432CE0. Suppress input during the first eleven ticks of the pair countdown.
struct PairStep : Pair {
    void submit_pair(unsigned a, unsigned b);
};
void PairStep::submit_pair(unsigned a, unsigned b) {
    if (wait > 10) {
        players[0].prev_raw = players[0].raw;
        players[0].raw = a;
        players[0].update();
        players[1].prev_raw = players[1].raw;
        players[1].raw = b;
        players[1].update();
    } else {
        memset(&players[0], 0, sizeof(Input));
        memset(&players[1], 0, sizeof(Input));
    }
    last = frame;
    ++frame;
}

// Select either the saved frame or the paired input buffers.
void __cdecl use_backup(int player) {
    for (int i = 0; i < 4; i++) {
        input_view[i] = &device_input[4 + i];
    }
    if (pair) {
        input_view[0] = &pair->players[0];
        input_view[2] = player ? &pair->players[1] : input_view[0];
        input_view[1] = &pair->players[1];
    }
}
void use_live() {
    for (int i = 0; i < 4; i++) {
        input_view[i] = &device_input[i];
    }
}

// Button indices are in [0, 31]. The third argument does not change the confirm bit.
void __cdecl map_button(u32* mask, u8 bit, u32 /*tag*/, u32 buttons) {
    *mask |= (buttons & (1u << bit)) ? 1 : 0;
}

// 4B7E60. Use a per-slot history, even for the three keyboard profiles.
unsigned __fastcall poll_slot(Slot* s) {
    u32 mask = 0;

    memset(s->key, 0, 256);
    Hold lock(input_lock);
    // The second assignment wins when both players share a device.
    int player = manager->selection[1] == s->id ? 1 : 0;
    Bindings* bindings = manager->layout[player];
    switch (s->type) {
    case 0:
    case 3:
    case 4:
        if (is_active) {
            GetKeyboardState(s->key);
            switch (s->type) {
            case 0: {
                mask |= (s->key[bindings[2].key[0]] & 128) ? 1 : 0;
                mask |= (s->key[bindings[2].key[1]] & 128) ? 2 : 0;
                mask |= (s->key[bindings[2].key[2]] & 128) ? 4 : 0;
                mask |= (s->key[bindings[2].key[3]] & 128) ? 8 : 0;
                mask |= (s->key[bindings[2].key[4]] & 128) ? 256 : 0;
                mask |= (s->key[bindings[2].key[5]] & 128) ? 16 : 0;
                mask |= (s->key[bindings[2].key[6]] & 128) ? 32 : 0;
                mask |= (s->key[bindings[2].key[7]] & 128) ? 64 : 0;
                mask |= (s->key[bindings[2].key[8]] & 128) ? 128 : 0;
                // Numpad directions and the fixed restart, pause and confirm shortcuts.
                mask |= (s->key[104] & 128) ? 16 : 0;
                mask |= (s->key[98] & 128) ? 32 : 0;
                mask |= (s->key[100] & 128) ? 64 : 0;
                mask |= (s->key[102] & 128) ? 128 : 0;
                mask |= (s->key[105] & 128) ? 144 : 0;
                mask |= (s->key[99] & 128) ? 160 : 0;
                mask |= (s->key[97] & 128) ? 96 : 0;
                mask |= (s->key[103] & 128) ? 80 : 0;
                mask |= (s->key[82] & 128) ? 2097152 : 0;
                mask |= (s->key[35] & 128) ? 2097152 : 0;
                mask |= (s->key[80] & 128) ? 262144 : 0;
                mask |= (s->key[36] & 128) ? 262144 : 0;
                mask |= (s->key[13] & 128) ? 524288 : 0;
                break;
            }
            case 3: {
                mask |= (s->key[bindings[3].key[0]] & 128) ? 1 : 0;
                mask |= (s->key[bindings[3].key[1]] & 128) ? 2 : 0;
                mask |= (s->key[bindings[3].key[2]] & 128) ? 4 : 0;
                mask |= (s->key[bindings[3].key[3]] & 128) ? 8 : 0;
                mask |= (s->key[bindings[3].key[4]] & 128) ? 256 : 0;
                mask |= (s->key[bindings[3].key[5]] & 128) ? 16 : 0;
                mask |= (s->key[bindings[3].key[6]] & 128) ? 32 : 0;
                mask |= (s->key[bindings[3].key[7]] & 128) ? 64 : 0;
                mask |= (s->key[bindings[3].key[8]] & 128) ? 128 : 0;
                break;
            }
            case 4: {
                mask |= (s->key[bindings[4].key[0]] & 128) ? 1 : 0;
                mask |= (s->key[bindings[4].key[1]] & 128) ? 2 : 0;
                mask |= (s->key[bindings[4].key[2]] & 128) ? 4 : 0;
                mask |= (s->key[bindings[4].key[3]] & 128) ? 8 : 0;
                mask |= (s->key[bindings[4].key[4]] & 128) ? 256 : 0;
                mask |= (s->key[bindings[4].key[5]] & 128) ? 16 : 0;
                mask |= (s->key[bindings[4].key[6]] & 128) ? 32 : 0;
                mask |= (s->key[bindings[4].key[7]] & 128) ? 64 : 0;
                mask |= (s->key[bindings[4].key[8]] & 128) ? 128 : 0;
                break;
            }
            }
        }
        break;
    case 2: {
        Gamepad state{};
        if (XInputGetState(s->padIndex, &state) == 0) {
            u32 flags = state.buttons;
            if (state.trigger_left >= 30) {
                flags |= 0x10000;
            }
            if (state.trigger_right >= 30) {
                flags |= 0x20000;
            }
            if (state.y >= 7849) {
                flags |= 1;
            }
            if (state.y <= -7849) {
                flags |= 2;
            }
            if (state.x >= 7849) {
                flags |= 8;
            }
            if (state.x <= -7849) {
                flags |= 4;
            }
            if (flags & 1) {
                mask |= 16;
            }
            if (flags & 2) {
                mask |= 32;
            }
            if (flags & 4) {
                mask |= 64;
            }
            if (flags & 8) {
                mask |= 128;
            }
            if (flags & pad_buttons[bindings[1].key[0]]) {
                mask |= 1;
            }
            if (flags & pad_buttons[bindings[1].key[1]]) {
                mask |= 2;
            }
            if (flags & pad_buttons[bindings[1].key[2]]) {
                mask |= 4;
            }
            if (flags & pad_buttons[bindings[1].key[3]]) {
                mask |= 8;
            }
            if (flags & pad_buttons[bindings[1].key[4]]) {
                mask |= 256;
            }
            if (state.buttons & 4096) {
                s->key[0] = 128;
            }
            if (state.buttons & 8192) {
                s->key[1] = 128;
            }
            if (state.buttons & 16384) {
                s->key[2] = 128;
            }
            if (state.buttons & 32768) {
                s->key[3] = 128;
            }
            if (state.buttons & 64) {
                s->key[8] = 128;
            }
            if (state.buttons & 128) {
                s->key[9] = 128;
            }
            if (state.buttons & 256) {
                s->key[4] = 128;
            }
            if (state.buttons & 512) {
                s->key[5] = 128;
            }
            if (state.buttons & 16) {
                s->key[10] = 128;
            }
            if (state.buttons & 32) {
                s->key[11] = 128;
            }
            if (state.trigger_left >= 30) {
                s->key[6] = 128;
            }
            if (state.trigger_right >= 30) {
                s->key[7] = 128;
            }
            if (mask) {
                manager->focus = s->type;
            }
        }
        break;
    }
    case 1: {
        // A lost device skips this update. The retry loop is bounded, including the last attempt.
        if (s->device->poll() < 0) {
            int tries = 0;
            int status = s->device->acquire();
            while (status == int(0x8007001eu)) {
                status = s->device->acquire();
                if (++tries >= 400) {
                    return 0;
                }
            }
            return 0;
        }
        DirectState value{};
        if (s->device->getState(sizeof(value), &value) < 0) {
            return 0;
        }
        if (bindings[0].key[0] >= 0) {
            mask |= (value.buttons[bindings[0].key[0]] & 128) ? 1 : 0;
        }
        if (bindings[0].key[1] >= 0) {
            mask |= (value.buttons[bindings[0].key[1]] & 128) ? 2 : 0;
        }
        if (bindings[0].key[2] >= 0) {
            mask |= (value.buttons[bindings[0].key[2]] & 128) ? 4 : 0;
        }
        if (bindings[0].key[4] >= 0) {
            mask |= (value.buttons[bindings[0].key[4]] & 128) ? 256 : 0;
        }
        if (bindings[0].key[3] >= 0) {
            mask |= (value.buttons[bindings[0].key[3]] & 128) ? 8 : 0;
        }
        u32 dirs = 0;
        dirs |= value.x < -dead_x ? 64 : 0;
        dirs |= value.y < -dead_y ? 16 : 0;
        dirs |= value.x > dead_x ? 128 : 0;
        dirs |= value.y > dead_y ? 32 : 0;
        mask |= dirs;
        for (DWORD i = 0; int(i) < 32; ++i) {
            if (value.buttons[i]) {
                s->key[i] = 128;
            }
        }
        if (mask) {
            manager->focus = s->type;
        }
        break;
    }
    }
    s->input.prev_raw = s->input.raw;
    s->input.raw = mask;
    s->input.update();
    return mask;
}

u32 __cdecl map_key(u32* mask, short key, u32 flag, const signed char* keys) {
    if (key < 0) {
        return 0;
    }
    *mask |= keys[key] < 0 ? flag : 0;
    return keys[key] < 0 ? flag : 0;
}

const char* __fastcall key_name(int type, int index) {
    Hold lock(input_lock);
    switch (type) {
    case 2:
        if (index < 12) {
            return pad_names[index];
        }
    case 0:
    case 3:
    case 4:
        if (index < 256) {
            return key_names[index];
        }
    default:
        short_text(button_buf, 10, button_text, index);
        return button_buf;
    }
}

int task_callback(void*) {
    return 0;
}

// 4B8760. Save all four histories before polling anything.
int sample_frame() {
    Controller* p = manager;
    Hold g(input_lock);
    for (int j = 0; j < 4; j++) {
        device_input[j + 4] = device_input[j];
    }
    for (int n = 0; n < p->count; ++n) {
        poll_slot(p->slots + n);
    }
    const unsigned filter = 0x3ef0300;
    Input* v = device_input;
    {
        if (v[0].tail[2]) {
            v[0].prev_raw = v[0].raw & filter;
        } else {
            v[0].prev_raw = v[0].raw;
        }
    }
    {
        if (v[1].tail[2]) {
            v[1].prev_raw = v[1].raw & filter;
        } else {
            v[1].prev_raw = v[1].raw;
        }
    }
    {
        if (v[2].tail[2]) {
            v[2].prev_raw = v[2].raw & filter;
        } else {
            v[2].prev_raw = v[2].raw;
        }
    }
    {
        if (v[3].tail[2]) {
            v[3].prev_raw = v[3].raw & filter;
        } else {
            v[3].prev_raw = v[3].raw;
        }
    }
    {
        if (!v[0].tail[2]) {
            v[0].raw = p->slots[p->selection[0]].input.raw;
        } else {
            v[0].raw = p->slots[p->selection[0]].input.raw & filter;
        }
    }
    {
        if (!v[1].tail[2]) {
            v[1].raw = p->slots[p->selection[1]].input.raw;
        } else {
            v[1].raw = p->slots[p->selection[0]].input.raw & filter;
        }
    }
    v[3].raw = 0;
    for (int j = 0; j < p->count; j++) {
        if (j >= 3) {
            v[3].raw |= p->slots[j].input.raw;
        }
    }
    v[3].tail[1] = p->focus;
    p->wasFocused = p->focus;
    v[2].raw = p->slots[0].input.raw | v[3].raw;
    for (int j = 0; j < 4; j++) {
        v[j].count_keys();
    }
    p->frame++;
    return 1;
}
