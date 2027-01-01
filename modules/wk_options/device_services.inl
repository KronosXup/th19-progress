#include <intrin.h>
#include "options.h"
extern "C" {
    unsigned menu_blocked;
    MenuControls *option_controls;
    DisplayFlags display_flags;
    MenuAudio menu_audio;
    MixerState mixer;
    float *speed_slots[1];
    extern const char volume_command[]="SetVol";
    MenuSoundDescriptor option_sounds[90];
}
// These host-facing operations are observed separately in the isolated tests.
void MenuAudio::notify(int,int,const char *) { __fastfail(7); }
extern "C" void __cdecl display_effect(int,int,int,int,int,int,int) { __fastfail(7); }
extern "C" void __fastcall enter_key_settings(const MenuPos *) { __fastfail(7); }

__declspec(noreturn) void reject_sound_index() { __fastfail(8); }
