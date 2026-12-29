#pragma once
struct SlotChild {
    virtual void finish(int) = 0;
    virtual void reserved1() = 0;
    virtual int prepare() = 0;
    virtual void draw() = 0;
    virtual void advance() = 0;
};
struct SlotEffect {
    const void *ops;
    u32 flags;
    Task *update,*draw;
    int type;
    SlotChild *child;
    int auxiliary;
    Clock age;
    int extra1,extra2;
    int side;
    SideRecord *record;
    __forceinline SlotEffect();
    __declspec(dllexport) SlotEffect *f_40cea0(unsigned mode) noexcept;
};
static_assert(sizeof(SlotEffect)==0x40 && __builtin_offsetof(SlotEffect,child)==0x14 && __builtin_offsetof(SlotEffect,age)==0x1c && __builtin_offsetof(SlotEffect,side)==0x38 && __builtin_offsetof(SlotEffect,record)==0x3c && __builtin_offsetof(Anm,side)==0x710);
