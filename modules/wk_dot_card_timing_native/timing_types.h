#pragma once
#include <cstddef>
#include <cstring>
using u8=unsigned char;
using u32=unsigned;
struct Handle {u32 v;};
struct Vec {float x,y,z;};
struct FrameTask;
struct TaskInf {
    virtual ~TaskInf() noexcept;
    virtual void activate();
    virtual void deactivate();
    unsigned task_flags;
    FrameTask *update,*draw;
};
static_assert(sizeof(TaskInf)==16);
struct TriggerContext;
struct TriggerCounter {
    int previous,current;
    float fraction;
    unsigned flags;
};
struct CardInf : TaskInf {
    Handle source,icons[3],highlight;
    int pending;
    TriggerCounter timer;
    char name[64];
    int index;unsigned flags;
    int score,limited,value,timingRecord;
    int state,lastState;
    double startedAt,elapsed;
    int encodedTiming;
    Vec position;
    u8 before_side[0xbc-0xb8];
    int side;
    TriggerContext *context;
    __declspec(dllexport) void encodeTiming(int,int);
    __declspec(dllexport) void settleTiming();
};
static_assert(__builtin_offsetof(CardInf,source)==0x10 && __builtin_offsetof(CardInf,flags)==0x7c &&
    __builtin_offsetof(CardInf,timingRecord)==0x8c && __builtin_offsetof(CardInf,state)==0x90 &&
    __builtin_offsetof(CardInf,startedAt)==0x98 && __builtin_offsetof(CardInf,elapsed)==0xa0 &&
    __builtin_offsetof(CardInf,encodedTiming)==0xa8 && __builtin_offsetof(CardInf,context)==0xc0);
static_assert(sizeof(CardInf)==0xc8);
struct PauseState {u8 unknown[0x140];unsigned flags;u8 before_replay[0x160-0x144];int useTimingReplay;};
struct TriggerChoice {int index;unsigned pad0;int marker;unsigned pad1;int counter;};
struct TimingReplay;
extern "C" {extern PauseState *pause_state;extern TriggerChoice cfg_global;extern TimingReplay *timing_replay;}
namespace FrameClock{__declspec(dllexport) double __vectorcall sample();}
