using u8 = unsigned char;
using u32 = unsigned;
extern "C" void *__cdecl clear_bytes(void *, int, unsigned);
struct Input {
    u32 raw, prev_raw, mask_a, mask_b, pressed, released;
    u32 count_a[32], count_b[32], low_repeat[32], count_c[32], low_held[32];
    u32 more[6], mask_ac, tail[3];

    __declspec(noinline) void update();
    __forceinline void count_keys();
};

__forceinline void Input::count_keys() {
    // Save raw before clearing repeat masks, as in the inlined frame loop.
    u32 bits = raw;
    mask_a = 0;
    mask_b = 0;
    mask_ac = 0;
    u32 bit = 1;
    for (int i = 0; i < 32; ++i, bits >>= 1, bit *= 2) {
        if (bits & 1) {
            count_a[i] += 1;
            count_b[i] += 1;
            count_c[i] += 1;
            if (count_a[i] >= 8) {
                mask_ac |= bit;
            }
            if (count_a[i] >= 0x1a) {
                mask_a |= bit;
                count_a[i] -= 8;
            }
            if (count_b[i] >= 0x1a) {
                mask_b |= bit;
                count_b[i] -= 0xc;
            }
        } else {
            count_a[i] = 0;
            count_b[i] = 0;
            count_c[i] = 0;
        }
    }
    pressed = (prev_raw ^ raw) & raw;
    released = ~raw & (prev_raw ^ raw);
}
void Input::update() { count_keys(); }
#include "pair.inl"
// 432CE0. Suppress input during the first eleven ticks of the pair countdown.
struct PairStep : Pair {
    __declspec(dllexport) __declspec(noinline) void submit_pair(unsigned a, unsigned b);
};
void PairStep::submit_pair(unsigned a, unsigned b) {
    if (wait > 10) {
        players[0].prev_raw = players[0].raw;
        players[0].raw = a;
        players[0].update();
        players[1].prev_raw = players[1].raw;
        players[1].raw = b;
        players[1].update();
    } else {
        clear_bytes(&players[0], 0, sizeof(Input));
        clear_bytes(&players[1], 0, sizeof(Input));
    }
    last = frame;
    ++frame;
}

void Pair::f_432990() {
    queues.f_432260();
    history.write = 0;
    wait = 0;
    status = 0;
    remote = 0;
    sequence = 0;
    b = 0;
    a = 0;
    player_fields[0] = 0;
    player_fields[1] = 0;
    state = 0;
    local = 0;
    history.frame[0] = -1;
    history.value[0] = 0;
    history.frame[1] = -1;
    history.value[1] = 0;
    history.frame[2] = -1;
    history.value[2] = 0;
    history.frame[3] = -1;
    history.value[3] = 0;
    history.frame[4] = -1;
    history.value[4] = 0;
    history.frame[5] = -1;
    history.value[5] = 0;
    history.frame[6] = -1;
    history.value[6] = 0;
    history.frame[7] = -1;
    history.value[7] = 0;

    pending = 0;
    frame = 0;
    clear_bytes(&players[0], 0, sizeof(Input));
    clear_bytes(&players[1], 0, sizeof(Input));
    remaining = 0;
    interval = 120;
    progress.frame = -1;
}
#include "consume.inl"

#include "locking.h"
#include "owner.inl"
#include "events.h"
#include "events.inl"

#include <new>
#include "bindings.h"
extern "C" void *__cdecl memcpy(void*,const void*,unsigned);
struct InputPlayerBindings { InputBinding keys[5]; __forceinline InputPlayerBindings() : keys{{{0,1,2,3,4,-1,-1,-1,-1}},{{0,1,2,5,10,-1,-1,-1,-1}},{{90,88,67,16,27,38,40,37,39}},{{90,88,67,16,27,71,66,86,78}},{{40,39,38,37,27,101,98,97,99}}} {} };
extern "C" void *__cdecl memcpy(void *,const void *,unsigned);
struct InputConfig {
    unsigned version;
    InputPlayerBindings players[2];
    u8 reserved_b8[8];
    unsigned setting_extent;
    u8 settings[8];
    unsigned char setting_cc[2]; unsigned short reserved_ce;
    unsigned flags_d0,setting_d4,setting_d8,setting_dc;
    unsigned reserved_e0[4];
    unsigned flags_f0,flags_f4,flags_f8,reserved_fc;
    __declspec(dllexport) __declspec(noinline) void f_412fd0();
    __forceinline InputConfig() noexcept { f_412fd0(); }
    __declspec(dllexport) InputConfig *f_413170() noexcept;
};
static_assert(sizeof(InputConfig)==0x100 && __builtin_offsetof(InputConfig,players)==4
 && __builtin_offsetof(InputConfig,settings)==0xc4 && __builtin_offsetof(InputConfig,flags_d0)==0xd0);
void InputConfig::f_412fd0() {
    clear_bytes(this,0,sizeof(*this));
    flags_d0|=0x100;
    const unsigned version_word=0x190006;
    memcpy(&version,&version_word,4);
    const unsigned extent=(600u<<16)|600u;
    memcpy(&setting_extent,&extent,4);
    settings[1]=1;
    settings[2]=1;
    const unsigned default_count=1;
    memcpy(&setting_dc,&default_count,4);
    const unsigned char default_mode=8;
    memcpy(&settings[3],&default_mode,1);
    memcpy(&players[0].keys[0],&default_bindings[0],sizeof(InputBinding));
    memcpy(&players[0].keys[1],&default_bindings[1],sizeof(InputBinding));
    memcpy(&players[0].keys[2],&default_bindings[2],sizeof(InputBinding));
    memcpy(&players[0].keys[3],&default_bindings[3],sizeof(InputBinding));
    memcpy(&players[0].keys[4],&default_bindings[4],sizeof(InputBinding));
    memcpy(&players[1].keys[0],&default_bindings[0],sizeof(InputBinding));
    memcpy(&players[1].keys[1],&default_bindings[1],sizeof(InputBinding));
    memcpy(&players[1].keys[2],&default_bindings[2],sizeof(InputBinding));
    memcpy(&players[1].keys[3],&default_bindings[3],sizeof(InputBinding));
    memcpy(&players[1].keys[4],&default_bindings[4],sizeof(InputBinding));
    unsigned bits=flags_f0&0xffffff54u;
    settings[5]=2;
    settings[6]=100;
    bits|=0x54;
    setting_cc[0]=0;setting_cc[1]=2;
    flags_f0=bits;
    bits=flags_f4&0xffffffc9u;
    settings[7]=80;
    bits|=9;
    setting_d4=0x80000000u;
    flags_f4=bits;
    bits=flags_f8&0xffffffc9u;
    setting_d8=0x80000000u;
    bits|=9;
    flags_f8=bits;
}

InputConfig *InputConfig::f_413170() noexcept { new (players) InputPlayerBindings[2]; f_412fd0(); return this; }
