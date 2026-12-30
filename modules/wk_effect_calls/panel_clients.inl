
void SecondaryResources::f_410850(float x, float y) {
    Vec where{x * 2.f, y * 2.f, 0.f};
    if (!current.v) {
        Handle h;
        defaultBank->f_4cb960(&h, 0, 17, &where, 0.f, -1, 0, nullptr);
        current = h;
    }
}

struct SlotDisplay {
    u8 prefix[0x100];
    Handle handles[10];
    int selected;
    Bank *bank;
    __declspec(dllexport) void f_4167f0(int index);
    struct PartPair {
        int first, second;
    };
    inline void add_pair(PartPair pair) {
        f_4167f0(pair.first);
        f_4167f0(pair.second);
    }
    // Script pairs used when the short and expanded overlays are created.
    __declspec(dllexport) void show(bool expanded) {
        add_pair({0, 4});
        if (expanded)
            add_pair({5, 6});
    }
};
static_assert(__builtin_offsetof(SlotDisplay, bank)==0x12c);

inline void update_secondary_cursor(bool visible, Pair position) {
    if (visible)
        secondary_resources->f_410850(position.x, position.y);
    else
        f_4107f0();
}
extern "C" __declspec(dllexport) void set_secondary_cursor(bool visible, float x, float y) {
    update_secondary_cursor(visible, {x, y});
}
void SlotDisplay::f_4167f0(int index) {
    Handle token;
    bank->f_4cb960(&token, 0, index, nullptr, 0.f, -1, 4, nullptr);
    handles[index] = token;
}
