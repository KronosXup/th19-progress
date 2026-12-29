#pragma once
struct PanelMethods;
struct Panel {
    const PanelMethods *methods;
    unsigned flags;
    Task *update,*draw;
    int phase;
    Clock timer;
    Selection choice;
    __declspec(dllexport) void f_409d50();
    Panel *close_a(unsigned);
    Panel *close_b(unsigned);
    explicit Panel(const PanelMethods *actions);
};
struct PanelA:Panel {
    unsigned slots[14];
    Clock extra;
    unsigned arguments[32];
    int status;
    PanelA();
    int step_a();
};
struct PanelB:Panel {
    unsigned slots[6];
    unsigned a,b,c,d;
    void *origin;
    unsigned e,f,g,h;
    unsigned arguments[32];
    int status;
    PanelB();
    int step_b();
};
static_assert(sizeof(PanelA)==0x1d0 && sizeof(PanelB)==0x1c0);
static_assert(__builtin_offsetof(PanelB,origin)==0x128);
