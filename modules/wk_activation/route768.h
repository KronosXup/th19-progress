#pragma once
namespace route768 {
struct Event;
struct LiveState { unsigned char prefix[0x44]; int current, other, pending; };
struct Owner { unsigned char prefix[4]; LiveState* state; };
struct Callback {
    unsigned char prefix[0x5c];
    Owner *owner;
    Event *event;
    void send(Event*, int first, int second, int route);
    __declspec(dllexport) int f_408330(int first, int second);
    __declspec(dllexport) int f_408460(int first, int second);
    __declspec(dllexport) int f_408640(int first, int second);
    __declspec(dllexport) int f_408720(int first, int second);
    __declspec(dllexport) int f_408830(int first, int second);
    __declspec(dllexport) int f_408930(int first, int second);
    __declspec(dllexport) int f_408a50(int first, int second);
    __declspec(dllexport) int f_408b70(int first, int second);
    __declspec(dllexport) int f_408c70(int first, int second);
    __declspec(dllexport) int f_408d80(int first, int second);
    __declspec(dllexport) int f_408e80(int first, int second);
    __declspec(dllexport) int f_408f80(int first, int second);
    __declspec(dllexport) int f_409100(int first, int second);
    __declspec(dllexport) int f_409220(int first, int second);
    __declspec(dllexport) int f_409330(int first, int second);
    __declspec(dllexport) int f_409440(int first, int second);
    __declspec(dllexport) int f_409560(int first, int second);
    __declspec(dllexport) int f_409670(int first, int second);
};
static_assert(__builtin_offsetof(Callback,event)==0x60);
static_assert(__builtin_offsetof(LiveState,pending)==0x4c);
}
