#pragma once
#include <cstddef>
struct ConfigurationRecord {
    unsigned char other[0xca];
    signed char music, effects;
    unsigned char input[2], preferred_mode;
    unsigned char reserved[0x31];
};
static_assert(sizeof(ConfigurationRecord)==256 && offsetof(ConfigurationRecord,preferred_mode)==0xce);

struct MenuControls {
    unsigned before[2], held, previous, pressed;
    __declspec(dllexport) int active(unsigned mask) const;
};
struct DisplayFlags {
    unsigned reserved:1, changed:1, mode:5, other:25;
    void back();
    void forward();
};
struct MixerState {
    int music, effects, attenuation;
};
struct OptionClock {
    int previous, current;
    float fraction;
    unsigned slot,flags;
    __declspec(dllexport) void set(int);
    void operator++(int);
    void operator--(int);
    __declspec(dllexport) int pulse(int) const;
};
static_assert(sizeof(OptionClock)==20);
struct MenuPos {float x,y,z;};
__declspec(noreturn) void reject_sound_index();
struct AudioRequest {
    int id;
    unsigned count;
    int values[128];
};
struct MenuAudio {
    struct Channel { void *device; int lifetime,remaining[3]; unsigned was_playing; };
    unsigned char leading[28];
    AudioRequest requests[12];
    unsigned char other[0x208];
    Channel channels[90];
    __declspec(dllexport) void request(int id,int param);
    void notify(int code,int param,const char *name);
};
struct MenuSoundDescriptor {
    short fields[5], lifetime, other[4];
};
static_assert(offsetof(MenuAudio,channels)==0x1a84 && sizeof(MenuAudio)==0x22f4);
extern "C" {
    extern unsigned menu_blocked;
    extern MenuControls *option_controls;
    extern DisplayFlags display_flags;
    extern MenuAudio menu_audio;
    extern MixerState mixer;
    extern float *speed_slots[];
    extern const char volume_command[];
    extern MenuSoundDescriptor option_sounds[90];
    void __cdecl display_effect(int,int,int,int,int,int,int);
    void __fastcall enter_key_settings(const MenuPos *);
}

inline void set_clock(OptionClock &t, int n) {
    if (!(t.flags & 1)) {
        t.current = 0;
        t.fraction = 0;
        t.slot = 0;
        t.flags |= 1;
    }
    t.current = n;
    t.fraction = float(n);
    t.previous = int(unsigned(n) - 1);
}

inline unsigned pressed(unsigned mask) {
    return option_controls ? option_controls->pressed & mask : 0;
}
inline bool active(unsigned mask) {
    return option_controls && option_controls->active(mask);
}
