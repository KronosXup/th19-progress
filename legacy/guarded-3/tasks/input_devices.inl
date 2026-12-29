// Drop slots before releasing the shared device interfaces.
int __fastcall release_devices(Controller* c) {
    Hold lock(input_lock);
    c->count = 0;
    for (int i = 0; i < 12; ++i) {
        auto& slot = c->slots[i];
        slot.type = 0;
        slot.id = 0;
        slot.device = nullptr;
        slot.padIndex = 0;
    }
    if (c->keyboard) {
        c->keyboard->unacquire();
        if (c->keyboard) {
            c->keyboard->release();
            c->keyboard = nullptr;
        }
    }
    for (int i = 0; i < 4; i++) {
        if (c->pad[i]) {
            c->pad[i]->unacquire();
            if (c->pad[i]) {
                c->pad[i]->release();
                c->pad[i] = nullptr;
            }
        }
    }
    if (c->direct) {
        c->direct->release();
        c->direct = nullptr;
    }
    return 0;
}

int __fastcall init_direct_input(Controller*);
__declspec(dllexport) int __fastcall enumerate_pads(Controller*);
int __fastcall refresh_devices(Controller* c) {
    release_devices(c);
    Hold lock(input_lock);
    c->count = 0;
    for (int i = 0; i < 3; ++i) {
        int n = c->count;
        Slot* s = c->slots + n;
        s->id = n;
        s->type = (i ? i + 2 : 0);
        ++c->count;
    }
    init_direct_input(c);
    enumerate_pads(c);
    c->selection[0] = controller_assignment[0];
    c->selection[1] = controller_assignment[1];
    if (c->selection[0] >= c->count) {
        c->selection[0] = 0;
    }
    if (c->selection[1] >= c->count) {
        c->selection[1] = 0;
    }
    if (c->selection[0] < 3) {
        if (c->selection[1] == 3) {
            if (c->count > 4) {
                c->selection[0] = 4;
            }
        } else if (c->count > 3) {
            c->selection[0] = 3;
        }
    }
    if (c->selection[1] < 3) {
        if (c->selection[0] == 3) {
            if (c->count > 4) {
                c->selection[1] = 4;
            }
        } else if (c->count > 3) {
            c->selection[1] = 3;
        }
    }
    controller_assignment[0] = c->selection[0];
    controller_assignment[1] = c->selection[1];
    return 0;
}

__declspec(dllexport) int __fastcall enumerate_pads(Controller* c) {
    int found = 0;
    for (int i = 0; i < 4; i++) {
        Gamepad state{};
        if (XInputGetState(i, &state) == 0) {
            int id = c->count;
            Slot& s = c->slots[id];
            s.type = 2;
            s.padIndex = i;
            s.id = id;
            ++c->count;
            found++;
        }
    }
    return found;
}
__declspec(dllexport) int __stdcall set_axis_range(const AxisInfo* obj, void*) {
    if (obj->type & 3) {
        AxisRange range;
        range.size = sizeof(range);
        range.headerSize = 16;
        range.object = obj->type;
        range.how = 2;
        range.low = -1000;
        range.high = 1000;
        if (axis_target->setProperty(4, &range) < 0) {
            return 0;
        }
    }
    return 1;
}
__declspec(dllexport) int __fastcall is_xinput_device(const Guid* product);
__declspec(dllexport) int __stdcall attach_device(const DeviceInstance* dev, void*) {
    if (!is_xinput_device(&dev->product)) {
        int i;
        for (i = 0; i < 4; ++i) {
            if (!manager->pad[i]) {
                manager->direct->create(dev->instance, &manager->pad[i], nullptr);
                return 1;
            }
        }
        return 0;
    }
    return 1;
}

__forceinline void Slot::configure_joystick(int index, int number) {
    Hardware* p = manager->pad[index];
    if (p) {
        p->setFormat(format_pad);
        p->setCooperative(window_handle, 10);
        caps.size = sizeof(caps);
        p->getCaps(&caps);
        device = p;
        p->enumObjects(set_axis_range, nullptr, 0);
        report(&logger, input_note);
        type = 1;
        padIndex = -1;
        id = number;
    }
}

template <class T> __forceinline void drop(T*& p) {
    if (p) {
        p->release();
        p = nullptr;
    }
}
int __fastcall init_direct_input(Controller* c) {
    if (DirectInput8Create(app_handle, 0x800, di_guid, &c->direct, nullptr) < 0) {
        c->direct = nullptr;
        report(&logger, di_absent);
        return -1;
    }
    if (c->direct->create(kb_guid, &c->keyboard, nullptr) < 0) {
        drop(c->direct);
        report(&logger, kb_absent);
        return -1;
    }
    if (c->keyboard->setFormat(format_keys) < 0) {
        drop(c->keyboard);
        drop(c->direct);
        report(&logger, kb_invalid);
        return -1;
    }
    if (c->keyboard->setCooperative(window_handle, 0x16) < 0) {
        drop(c->keyboard);
        drop(c->direct);
        report(&logger, kb_error);
        return -1;
    }
    c->keyboard->acquire();
    report(&logger, di_ok);
    c->direct->enumerate(4, attach_device, nullptr, 1);
    for (int i = 0; i < 4; i++) {
        if (c->pad[i]) {
            axis_target = c->pad[i];
            c->pad[i]->enumObjects(set_axis_range, nullptr, 0);
            c->slots[c->count].configure_joystick(i, c->count);
            ++c->count;
        }
    }
    return 0;
}

// A DirectInput device with a matching XInput product ID is skipped.
__declspec(dllexport) int __fastcall is_xinput_device(const Guid* product) {
    Locator* locator = nullptr;
    Iterator* it = nullptr;
    Row* rows[20] = {nullptr};
    Services* service = nullptr;
    Bstr path = nullptr;
    Bstr key = nullptr;
    Bstr type = nullptr;
    DWORD returned = 0;
    Variant value;
    VariantInit(&value);
    bool cleanup = CoInitialize(nullptr) >= 0;
    bool found = false;
    if (CoCreateInstance(locator_cls, nullptr, 1, locator_iid, (void**)&locator) < 0 || !locator) {
        goto done;
    }
    path = SysAllocString(ns_text);
    if (!path) {
        goto done;
    }
    type = SysAllocString(class_text);
    if (!type) {
        goto done;
    }
    key = SysAllocString(property_text);
    if (!key) {
        goto done;
    }
    if (locator->connect(path, nullptr, nullptr, nullptr, 0, nullptr, nullptr, &service) < 0 ||
        !service) {
        goto done;
    }
    CoSetProxyBlanket(service, 10, 0, nullptr, 3, 3, nullptr, 0);
    if (service->enumerate(type, 0, nullptr, &it) < 0 || !it) {
        goto done;
    }
    for (;;) {
        if (it->next(10000, 20, rows, &returned) < 0 || returned == 0) {
            break;
        }
        for (DWORD j = 0; j < returned; ++j) {
            if (!rows[j]) {
                continue;
            }
            if (rows[j]->get(key, 0, &value, nullptr, nullptr) >= 0 && value.type == 8 &&
                value.text) {
                if (find_text(value.text, interface_mark)) {
                    unsigned pid = 0, vid = 0;
                    auto v = find_text(value.text, vendor_mark);
                    if (v && read_hex(v, vendor_format, &vid) != 1) {
                        vid = 0;
                    }
                    auto p = find_text(value.text, product_mark);
                    if (p && read_hex(p, product_format, &pid) != 1) {
                        pid = 0;
                    }
                    if (((vid & 65535u) | (u32(u16(pid)) << 16)) == product->a) {
                        found = 1;
                        goto done;
                    }
                }
            }
            drop(rows[j]);
        }
    }
done:
    if (path) {
        SysFreeString(path);
    }
    if (key) {
        SysFreeString(key);
    }
    if (type) {
        SysFreeString(type);
    }
    for (DWORD j = 0; j < 20; ++j) {
        drop(rows[j]);
    }
    drop(it);
    drop(locator);
    drop(service);
    if (cleanup) {
        CoUninitialize();
    }
    return found;
}

int probe_joysticks() {
    Joystick state{};
    state.size = sizeof(state);
    state.flags = 255;
    if (joyGetPosEx(0, &state) && joyGetPosEx(1, &state)) {
        system_flags &= ~0x800;
        return 1;
    }
    joyGetDevCapsW(0, &joy_settings[0], sizeof(Calibration));
    joyGetDevCapsW(1, &joy_settings[1], sizeof(Calibration));
    system_flags |= 0x800;
    return 0;
}

void clear_keys() {
    u8 state[256];
    GetKeyboardState(state);
    for (int i = 0; i < 256; i++) {
        state[i] &= 0x7f;
    }
    SetKeyboardState(state);
}
