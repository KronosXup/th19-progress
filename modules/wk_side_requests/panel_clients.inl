
// A five-object panel. The layer callback uses the same first four slots.
struct AnimatedPanel {
    Object corners[4], center;
    int layout, frame, active;
};
static_assert(sizeof(AnimatedPanel)==0x1f10 && __builtin_offsetof(AnimatedPanel, center)==0x18d0);

struct DisplayGroup {
    Object *objects;
    int count;
};
inline int count_finished(DisplayGroup group) {
    int done = 0;
    auto *point = group.objects;
    for (int i = group.count; i != 0; --i, ++point)
        if (point->advance())
            ++done;
    return done;
}

__declspec(dllexport) int __cdecl f_4db750(Object *owner) {
    auto *panel = static_cast<AnimatedPanel *>(owner->buffer);
    const int done = count_finished({panel->corners, 4});
    if (done < 4) {
        panel->center.advance();
        ++panel->frame;
        if (panel->active)
            return panel->frame >= 60;
        return 0;
    }
    return 1;
}

inline void SecondaryResources::start_cursor(float x, float y) {
    Vec where{x * 2.f, y * 2.f, 0.f};
    if (!current.v) {
        Handle h;
        defaultBank->f_4cb960(&h, 0, 17, &where, 0.f, -1, 0, nullptr);
        current = h;
    }
}

void SecondaryResources::f_410850(float x, float y) { start_cursor(x, y); }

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
