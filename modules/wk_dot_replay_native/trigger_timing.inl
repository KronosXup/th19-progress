#include <cmath>
namespace FrameClock { double __vectorcall f_4b5920(); }
#include "replay_type.inl"
void CardInf::encodeTiming(int seconds,int centis) {
    int combined=(centis+22+seconds)*1000;
    int secondsKey=(seconds+66)%1000;
    int centisKey=(centis+33)%100;
    encodedTiming=(combined+secondsKey)*100+centisKey;
}
void CardInf::settleTiming() {
    if(flags&1) {
        if(!(flags&0x40)) {
            const double t=FrameClock::f_4b5920();
            flags|=0x40;
            startedAt=t;
        }
        return;
    }
    if(!(flags&0x40))return;
    lastState=state;
    elapsed=FrameClock::f_4b5920()-startedAt;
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
