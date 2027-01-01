#include "timing_types.h"
#include "lock_ops.h"
using i64=long long;
extern "C" {
Lock timer_lock;
i64 counter_frequency;
unsigned long long counter_start;
double time_base;
__declspec(dllimport) int __stdcall QueryPerformanceCounter(i64*) noexcept;
__declspec(dllimport) unsigned long __stdcall timeGetTime() noexcept;
}
namespace FrameClock {
__declspec(dllexport) double __vectorcall sample() {
    acquire(timer_lock);
    double elapsed;
    if(counter_frequency) {
        i64 now;
        QueryPerformanceCounter(&now);
        elapsed=static_cast<double>(static_cast<i64>(static_cast<unsigned long long>(now)-counter_start))/static_cast<double>(counter_frequency);
        if(time_base>elapsed)time_base=elapsed;
        elapsed-=time_base;
    } else {
        elapsed=static_cast<double>(timeGetTime());
        if(time_base>elapsed)time_base=elapsed;
        elapsed=(elapsed-time_base*1000.0)/1000.0;
    }
    _Mtx_unlock(&timer_lock);
    return elapsed;
}
}

#include "bounded.h"
#include <cmath>

struct TimingSeries {
    u8 prefix[0x1c];
    int timing(int i) const {
        int result;
        std::memcpy(&result,reinterpret_cast<const u8*>(this)+sizeof(prefix)+sizeof(int)*i,sizeof(result));
        return result;
    }
};
struct ReplayChannel {
    u8 prefix[0x10];
    TimingSeries *series;
    u8 rest[0x28-0x14];
};
struct TimingReplay {
    u8 prefix[0xb4];
    ReplayChannel channels[7];
};
static_assert(sizeof(ReplayChannel)==0x28 && __builtin_offsetof(TimingReplay,channels)==0xb4 && __builtin_offsetof(ReplayChannel,series)==0x10);

void CardInf::encodeTiming(int seconds,int centis) {
    int combined=(centis+22+seconds)*1000;
    int secondsKey=(seconds+66)%1000;
    int centisKey=(centis+33)%100;
    encodedTiming=(combined+secondsKey)*100+centisKey;
}
void CardInf::settleTiming() {
    if(flags&1) {
        if(!(flags&0x40)) {
            const double t=FrameClock::sample();
            flags|=0x40;
            startedAt=t;
        }
        return;
    }
    if(!(flags&0x40))return;
    lastState=state;
    elapsed=FrameClock::sample()-startedAt;
    const double interval=0.0167;
    const double rem=std::fmod(elapsed,interval);
    elapsed-=rem;
    if(rem>=interval/2.)elapsed+=interval;
    int seconds=static_cast<int>(std::floor(elapsed));
    if(seconds>=1000)seconds=999;
    const int centis=static_cast<int>((elapsed-std::floor(elapsed))*100.);
    encodedTiming=((centis+22+seconds)*1000+(seconds+66)%1000)*100+(centis+33)%100;
    flags&=~0x40u;
    elapsed=0.;
    if(pause_state->useTimingReplay) {
        cfg_global.index=bounds::clamp(cfg_global.index,0,999);
        int code=timing_replay->channels[cfg_global.index].series->timing(timingRecord);
        encodedTiming=code;
        int secondsKey=(code/100%1000+934)%1000;
        int centisKey=(code%100+67)%100;
        if(code/100000-22!=secondsKey+centisKey) {
            encodeTiming(999,99);
        }
    }
    ++timingRecord;
}

