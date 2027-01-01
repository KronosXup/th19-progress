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
#include "rng.h"
#include "stream.inl"
#include "events.h"
#include "events.inl"

#include "reward.inl"

#include "notices.inl"
#include "credits.inl"

namespace HeadingJitter {
    __forceinline float normalize(float v) {
        const float pi=3.1415927410125732f;
        const float two=2.f;
        if (v>pi) {
            int i=0;
            do {
                v-=pi*two;
                if (i++>32) break;
            } while (v>pi);
        } else if (v< -pi) {
            int i=0;
            do {
                v+=pi*two;
                if (i++>32) break;
            } while(v< -pi);
        }
        return v;
    }
    __forceinline float sample(float amplitude) {
        const float pi=3.1415927410125732f;
        const float two=2.f;
        float drawn=float(rng1.next());
        float maximum=float(rng1.range);
        float v=(drawn/(maximum/(pi*two)-pi)-pi)*amplitude-pi/two;
        return normalize(v);
    }
}
struct HeadingValue {
    float value;
    __forceinline HeadingValue &operator=(float next) { value=next; return *this; }
    __forceinline void turn(float delta) {
        float heading=delta;
        heading+=value;
        value=HeadingJitter::normalize(heading);
    }
};
struct RandomHeading {
    u8 prefix[0x1c];
    int frame;
    u8 gap[0x6c-0x20];
    float speed;
    HeadingValue angle;
    u8 tail[0xb8-0x74];
    float direction_delta,speed_delta;
    __declspec(dllexport) int f_54b0c0();
    __declspec(dllexport) int f_54aa00(int unused);
    __declspec(dllexport) int f_54ba40(int unused);
    __declspec(dllexport) int f_54bb20(int unused);
};
int RandomHeading::f_54aa00(int) {
    angle=HeadingJitter::sample(0.25f); return 0;
}
int RandomHeading::f_54ba40(int) {
    angle=HeadingJitter::sample(0.2f); return 0;
}
int RandomHeading::f_54bb20(int) {
    angle=HeadingJitter::sample(0.5f); return 0;
}

static_assert(__builtin_offsetof(RandomHeading,frame)==0x1c && __builtin_offsetof(RandomHeading,speed)==0x6c && __builtin_offsetof(RandomHeading,angle)==0x70 && __builtin_offsetof(RandomHeading,direction_delta)==0xb8 && __builtin_offsetof(RandomHeading,speed_delta)==0xbc);
namespace HeadingJitter {
    __forceinline float symmetric() {
        float drawn=float(rng1.next());
        return drawn/(float(rng1.range)/2.f-1.f)-1.f;
    }
}
int RandomHeading::f_54b0c0() {
    const float pi=3.1415927410125732f;
    if (frame%30==0) {
        direction_delta=(pi/180.f)*HeadingJitter::symmetric();
        speed_delta=HeadingJitter::symmetric()*0.2f;
    }
    angle.turn(direction_delta);
    if (speed>=2.f || speed_delta>=0.f)
        speed+=speed_delta;
    return 0;
}

#include "record.h"
// Shared byte checksum is the natural source established by the preceding independent physical check.
u8 NetworkInputRecord::network_checksum() const {
    u8 sum=0;
    for(int at=reinterpret_cast<int>(payload),end=reinterpret_cast<int>(payload+sizeof(payload));at<end;++at)sum+=*reinterpret_cast<const u8 *>(at);
    return sum;
}
void NetworkInputRecord::refresh() {
    checksum=network_checksum();
    ++payload[0x2cf-0xa4+(rng4.next()&31)];
    ++checksum;
    after_payload+=2;
    ++post[(rng4.next()&31)];
}
void NetworkWorld::f_408080() {
    NetworkInputRecord &r=record;
    r.refresh();
}
__declspec(dllexport) void __stdcall support_40a3b0(unsigned index,unsigned,u8 value) {
    auto *world=network_world;
    world->record.payload[0x1ac-0xa4+index]=value;
    NetworkInputRecord &r=world->record;
    r.refresh();
}
void NetworkWorld::f_4132c0(unsigned index,unsigned) {
    record.payload[0x28e-0xa4+index]=1;
    NetworkInputRecord &r=record;
    r.refresh();
}
__declspec(dllexport) void __stdcall support_413320(unsigned index,unsigned) {
    auto *world=network_world;
    world->record.payload[0x26e-0xa4+index]=1;
    NetworkInputRecord &r=world->record;
    r.refresh();
}
__declspec(dllexport) void __stdcall support_413390(unsigned index) {
    auto *world=network_world;
    if(world->record.payload[0x1ae-0xa4+index]==1)return;
    world->queue[world->queue_size]=index;
    ++world->queue_size;
    world->record.payload[0x1ae-0xa4+index]=1;
    world->f_408080();
}

static __forceinline void random_xy(Vec *out,float width,float height) {
    const float first=float(rng1.next());
    out->x=(first/(float(rng1.range)/2.f-1.f)-1.f)*width/2.f;
    const float second=float(rng1.next());
    const float max_value=float(rng1.range);
    out->z=0.f;
    out->y=second/(max_value-1.f)*height;
}

__declspec(dllexport) void __vectorcall f_413d10(Vec *out,float /*unused XMM0*/,float width,float height) {random_xy(out,width,height);}
