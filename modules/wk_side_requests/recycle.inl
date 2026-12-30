
struct RetiredEffect {
    Hook<RetiredEffect> link;
    unsigned flags;
    u8 before_icon[0x64c-0x14];
    Handle icon;
    u8 before_marker[0x680-0x650];
    int marker;
    u8 before_timers[0xfd8-0x684];
    Clock phase[3];
    u8 before_active[0x1044-0x1014];
    int active;
    Clock age, duration;
    int count;
    u8 before_side[0x1084-0x1074];
    DropSide *side;
    __declspec(dllexport) void f_4f4ee0();
};
static_assert(__builtin_offsetof(RetiredEffect, phase)==0xfd8 && __builtin_offsetof(RetiredEffect, side)==0x1084);
static_assert(__builtin_offsetof(DropView, available)==0x8156ac && __builtin_offsetof(DropView,items)==0x81570c);
void RetiredEffect::f_4f4ee0() {
    if (!active)
        return;
    link.detach();
    side->view->available.prepend(&link);
    active = 0;
    start(age);
    start(duration);
    start(phase[0]);
    start(phase[1]);
    start(phase[2]);
    flags &= ~0x341u;
    count = 0;
    marker = 0;
    icon.dispose();
}
