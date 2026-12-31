// Fixed codes sent through the same immediate-children action dispatcher.
struct MessageHandle {
    Handle h;
    __declspec(dllexport) void support_4080e0() { animation->support_4cb830(h, 3); }
    __declspec(dllexport) void support_40a460() { animation->support_4cb830(h, 1); }
};
struct PageSignals {
    u8 header[0x3a4];
    int count, selected;
    Handle main;
    Handle entries[512];
    __declspec(dllexport) void support_409d60() {
        animation->support_4cb830(main, 2);
        for (int i = 0; i < count; ++i)
            animation->support_4cb830(entries[i], 4);
    }
};
struct IndexedSignals {
    u8 before[0x628];
    Handle entries[32];
    __declspec(dllexport) void support_4315b0(int i) {
        if (i >= 0) {
            animation->support_4cb830(entries[i], 1);
            entries[i].v = 0;
        }
    }
};
extern "C" Handle status_handles[3];
struct StatusSignals {
    u8 before[0xbc8];
    int state;
    template <int code, int next> __forceinline void set() {
        if (state == 1) {
            animation->support_4cb830(status_handles[0], code);
            animation->support_4cb830(status_handles[1], code);
            animation->support_4cb830(status_handles[2], code);

            status_handles[0].v = 0;
            status_handles[1].v = 0;
            status_handles[2].v = 0;

            state = next;
        }
    }
    __declspec(dllexport) void support_5346e0() { set<1, 0>(); }
    __declspec(dllexport) void support_534740() { set<2, 2>(); }
};
__declspec(dllexport) void support_4107f0() {
    auto &h = secondary_resources->current;
    animation->support_4cb830(h, 1);
    h.v = 0;
}
__declspec(dllexport) void support_40a320() {
    auto &v = *secondary_resources;
    v.foreground = ~0u;
    v.outline = 0xff000000;
    v.style = 0;
    v.base = 9;
    v.scale_x = 1.f;
    v.scale_y = 1.f;
    v.field_a = 0;
    v.field_b = 0;
    v.field_c = 0;
    v.field_d = 0;
    v.draw_x = 1;
    v.draw_y = 1;
    v.mode = 0;
}
