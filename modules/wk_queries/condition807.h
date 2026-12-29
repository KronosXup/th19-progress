#pragma once
struct StatusView {
    virtual void slot0()=0; virtual void slot1()=0; virtual void slot2()=0;
    virtual void slot3()=0; virtual void slot4()=0;
    virtual int number()=0;
};
struct Condition {
    __declspec(dllexport) __declspec(noinline) bool available();
    __declspec(noinline) StatusView* lookup();
};
struct Conditions {
    unsigned prefix[4];
    Condition current;
};
static_assert(__builtin_offsetof(Conditions,current)==0x10);
