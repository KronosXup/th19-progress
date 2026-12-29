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

struct RecordHeader {
    unsigned short type,version;
    unsigned checksum;
    __declspec(dllexport) unsigned f_430620(int length) const;
};
static_assert(sizeof(RecordHeader)==8);
unsigned RecordHeader::f_430620(int length) const {
    const auto *payload=reinterpret_cast<const unsigned char *>(this+1);
    int size=length-static_cast<int>(sizeof(RecordHeader));
    unsigned result=0;
    for (int i=0;i<size;++i)
        result+=payload[i];
    return result;
}

struct Seed31 {
    u32 seed;
    __declspec(dllexport) u32 f_4018c0() noexcept;
};
u32 Seed31::f_4018c0() noexcept {
    const unsigned long long product=static_cast<unsigned long long>(seed)*0xbc8fu;
    seed=static_cast<u32>(product%0x7fffffffu);
    return seed;
}

using U64 = unsigned long long;
using S64 = long long;
__forceinline unsigned encoded_bytes(U64 value) noexcept {
    unsigned count=1;
    while (value>>=7) ++count;
    return count;
}
struct IntegerWidth {
    __declspec(dllexport) unsigned f_43f2b0(int value,unsigned char compact);
    __declspec(dllexport) unsigned f_43f3c0(S64 value,unsigned char compact);
};
unsigned IntegerWidth::f_43f2b0(int value,unsigned char compact) {
    if (compact) {
        if (value==0) return 1;
        if (static_cast<unsigned>(value)+255u<=510u) return 2;
        if (static_cast<unsigned>(value)+65535u<=131070u) return 3;
    }
    return encoded_bytes((static_cast<unsigned>(value)<<1)^static_cast<unsigned>(value>>31))+compact;
}
unsigned IntegerWidth::f_43f3c0(S64 value,unsigned char compact) {
    if (compact) {
        if (value==0) return 1;
        if (static_cast<U64>(value)+255u<=510u) return 2;
        if (static_cast<U64>(value)+65535u<=131070u) return 3;
    }
    return encoded_bytes((static_cast<U64>(value)<<1)^static_cast<U64>(value>>63))+compact;
}

extern "C" void *__cdecl memcpy(void *,const void *,unsigned);
struct StageVertex {
    float x,y,z,rhw;
    u32 color;
    float u,v;
};
static_assert(sizeof(StageVertex)==28);
struct AnmVertexBuffer {
    u8 prefix[0x64c0f64];
    unsigned count;
    u8 buffer[0x80c0f68-0x64c0f68];
    StageVertex *current;
    __declspec(dllexport) int f_4c92d0(const StageVertex *quad);
};
static_assert(__builtin_offsetof(AnmVertexBuffer,count)==0x64c0f64 && __builtin_offsetof(AnmVertexBuffer,current)==0x80c0f68);
int AnmVertexBuffer::f_4c92d0(const StageVertex *quad) {
    if (reinterpret_cast<unsigned>(current+6)>=reinterpret_cast<unsigned>(&current))
        return 1;
    memcpy(current,quad,3*sizeof(StageVertex));
    memcpy(current+3,quad+1,3*sizeof(StageVertex));
    current+=6;
    ++count;
    return 0;
}
struct StripDrawItem {
    u8 prefix[0x570];
    StageVertex *vertices;
};
struct StripGrid {
    int rows,columns;
    void *reserved[2];
    StripDrawItem **strips;
    StageVertex *vertices;
    __declspec(dllexport) void f_505940();
};
static_assert(__builtin_offsetof(StripDrawItem,vertices)==0x570 && __builtin_offsetof(StripGrid,strips)==0x10 && __builtin_offsetof(StripGrid,vertices)==0x14);
void StripGrid::f_505940() {
    if (rows) {
        const StageVertex *src=vertices;
        for (int row=0;row<rows-1;++row) {
            auto *dst=strips[row]->vertices;
            for(int col=0;col<columns;++col) {
                *dst++=*src;
                *dst++=src[columns];
                ++src;
            }
        }
    }
}
