#include "vars.h"
#include "rng.h"
#include "clock.inl"
#include "stream.inl"
#include "numeric.inl"
#include "operands.inl"
#include "reward.inl"
#include "notices.inl"
#include "distance.inl"
#include "ease.inl"
#include "channels.inl"
#include "bytecode.inl"
#include "effect.inl"
#include "attach.inl"
#include "spawn.inl"
#include "credits.inl"
#include "pending.inl"
#include "prepare_program.inl"
#include "tree.inl"
#include "life.inl"
#include "phase_steps.inl"

#include "object_signals.inl"

#include "beam.inl"

#include "drop.inl"

#include "pickup.inl"

#include "arena.inl"
#include "timers.h"
struct State413ab0 {
    Byte other[0x1c8];
    Timer age;
    Byte gap[0x310 - 0x1dc];
    int state;
    __declspec(dllexport) void support_413ab0(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State414760 {
    Byte other[0x18c];
    Timer age;
    Byte gap[0x1d8 - 0x1a0];
    int state;
    __declspec(dllexport) void support_414760(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State416830 {
    Byte other[0xec];
    Timer age;
    Byte gap[0x138 - 0x100];
    int state;
    __declspec(dllexport) void support_416830(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct State431620 {
    Byte other[0x20];
    int state;
    Byte gap[0x614 - 0x24];
    Timer age;
    __declspec(dllexport) void support_431620(int next) {
        state = next;
        assign_time(age, 0);
    }
};
struct Countdown {
    Byte other[0x10];
    Timer age, secondary;
    Byte gap[0x10c - 0x38];
    int counter;
    Byte more[0x1f4 - 0x110];
    int current, previous, phase;
    __declspec(dllexport) void support_416bd0(int next) {
        phase = next;
        assign_time(age, 0);
    }
    __declspec(dllexport) void support_416ca0(int next) {
        previous = current;
        current = next;
        phase = 0;
        assign_time(age, 0);
        assign_time(secondary, 0);
        counter = 0;
    }
};
static_assert(sizeof(Countdown) == 0x200);
struct TimingPair {
    Byte other[0x28];
    Timer first, second;
    __declspec(dllexport) void support_40ec10() { assign_time(first, 0); }
    __declspec(dllexport) void support_40ecf0() { assign_time(second, 0); }
};
struct Change {
    Byte other[0x2c];
    int previous, current, step;
    __forceinline void change(int next) {
        previous = current;
        current = next;
        step = 0;
    }
};
struct State40a770 : Change {
    int extra;
    Timer age;
    __declspec(dllexport) void support_40a770(int next) {
        change(next);
        assign_time(age, 0);
    }
};
struct State431b60 : Change {
    Timer age;
    __declspec(dllexport) void support_431b60(int next) {
        change(next);
        assign_time(age, 0);
    }
};
struct TimedPosition {
    Byte ignored[0x88];
    Timer age;
    Vec3 position;
    __forceinline int start(const Vec3 *at) {
        assign_time(age, 0);
        position = *at;
        return 0;
    }
};
struct Spawn417b10 : TimedPosition {
    __declspec(dllexport) int support_417b10(const Vec3 *at) { return start(at); }
};
struct Spawn53b110 : TimedPosition {
    __declspec(dllexport) int support_53b110(const Vec3 *at) { return start(at); }
};
struct Spawn420300 : TimedPosition {
    Byte other[0x10c - 0xa8];
    int duration;
    __declspec(dllexport) int support_420300(const Vec3 *at) {
        start(at);
        duration = 10;
        return 0;
    }
};
struct FrameOrigin {
    Byte other[0x12800];
    Timer age;
    __declspec(dllexport) void support_430050(int when) { assign_time(age, when); }
};

struct Record {
    Word a, b, c, d, e, f, g, h, i, j, k, l, m, n, o;
    __declspec(dllexport) Record *support_40e5d0() {
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        e = 0;
        f = 0;
        g = 0;
        h = 0;
        i = 0;
        j = 0;
        k = 0;
        l = 0;
        m = 0;
        n = 0;
        o = 0;
        return this;
    }
};
struct LinkRecord {
    Word a, b, c, d, e;
    Word f, g, h, i, j, k;
    BindingLink node;
    __declspec(dllexport) LinkRecord *support_415d20() {
        f = 0;
        g = 0;
        h = 0;
        i = 0;
        j = 0;
        k = 0;
        a = 0;
        b = 0;
        c = 0;
        d = 0;
        e = 0;
        node.item = nullptr;
        node.next = nullptr;
        node.prev = nullptr;
        node.owner = nullptr;
        return this;
    }
};

#include "motion.inl"

#include "clock_family.inl"
struct TwoClocks {
    Word other;
    Timer age;
    Byte a[0x88 - 0x18];
    Timer wait;
    Byte b[0xc0 - 0x9c];
    int mode;
    Byte c[8];
    Identity binding;
    __declspec(dllexport) int support_417650(int side) {
        assign_time(age, 0);
        binding.attach(side);
        assign_time(wait, -1);
        mode = -1;
        return 0;
    }
};
using Cubic = VectorLine;
struct Settings {
    Vec from, to, tangent_a, tangent_b;
    Word unused[3];
    int side;
    Word mode_flags, variant, mark, override_tangents, other;
};
struct Configured {
    Word other;
    Settings parameters;
    Timer age;
    int duration;
    Motion start_pos;
    Cubic path;
    Vec end_pos, original;
    BindingLink node;
    Handle main_effect;
    Object overlay;
    Word extra;
    Identity binding;
    __declspec(dllexport) __declspec(noinline) int support_417710(const Settings *input) {
        parameters = *input;
        assign_time(age, 0);
        node.init(this);
        binding.attach(parameters.side);
        return 0;
    }
};
static_assert(sizeof(Configured) == 0x77c);
struct SideOwner {
    Byte other[0x38];
    Identity binding;
    __declspec(dllexport) void support_4edaf0(int side) { binding.attach(side); }
};
struct FirstNode {
    Byte a[0x94];
    BindingLink node;
    Byte b[0x6e4 - 0xa4];
    Identity binding;
    __declspec(dllexport) int support_51c600(int side) {
        binding.attach(side);
        node.init(this);
        return 0;
    }
};
struct SecondNode {
    Byte a[0x50];
    BindingLink node;
    Byte b[0x70 - 0x60];
    Identity binding;
    __declspec(dllexport) int support_51ce00(int side) {
        binding.attach(side);
        node.init(this);
        return 0;
    }
};
struct PlayerBinding {
    Byte other[0x11c];
    int index;
    Byte *state;
    Side *context;
    __forceinline void init(int side) {
        index = side;
        context = &drop_sides[side];
        state = context->player + 0x22f8;
    }
};
struct FirstBinding : PlayerBinding {
    __declspec(dllexport) void support_54f2c0(int side) { init(side); }
};
struct SecondBinding : PlayerBinding {
    __declspec(dllexport) void support_54f300(int side) { init(side); }
};
struct Phases {
    Timer a, b, c;
    Word first, other, second;
    Byte more[0x64 - 0x48];
    Identity binding;
    __declspec(dllexport) void support_545a90(int side) {
        assign_time(a, 0);
        second = 0;
        first = 0;
        assign_time(c, 0);
        assign_time(b, 0);
        binding.attach(side);
    }
};

#include "factories.inl"

#include "activate.inl"

#include "arcs.inl"

unsigned short Rng::support_401960() {
    u32 out;
    {
        ScopedLock lock(stream_guard);
        out = last = advance();
    }
    return static_cast<unsigned short>(out);
}

#include "transits.inl"

extern "C" __declspec(dllexport) float symm(Rng *p) { return p->unit(); }
#include "embedded.inl"

#include "bearings.inl"

#include "attack.inl"
#include "deployment.inl"
#include "issuance.inl"

#include "alternate.inl"
#include "markers.inl"
#include "lineup.inl"

#include "chunk_graphics.inl"
#include "chunk_asset.inl"
#include "resource_pump.inl"

#include "texture_reader.inl"

#include "notice_owner.inl"

#include "notice_factory.inl"

#include "notice_load.inl"

#include <cstdio>
#include <cstdarg>
extern "C" int __cdecl resource_vformat(char *out,unsigned capacity,const char *fmt,_locale_t loc,va_list ap) {
    return _vsprintf_s_l(out,capacity,fmt,loc,ap);
}
extern "C" void __cdecl trace_archive_open(const char*,...) {}
extern "C" __declspec(noinline) void __cdecl trace_packed_archive(const char*,...) {}

#include "archive_codec.inl"
#include "packed_extract.inl"
#include "pbg_stream.inl"
void PackedStore::close() {
    if (metadata) {
        trace_packed_archive("info : %s close arcfile\r\n",metadata);
        auto *owned=metadata;
        if (owned) {
            std::lock_guard<Lock> lock(allocation_guard);
            std::free(owned);
        }
    }
    metadata=nullptr;
    auto *rows=entries;
    if (rows) {
        std::lock_guard<Lock> lock(allocation_guard);
        delete[] rows;
    }
    entries=nullptr;
    auto *stream=compressed;
    if (stream) {
        stream->~IFile();
        std::lock_guard<Lock> lock(allocation_guard);
        ::operator delete(stream);
    }
    compressed=nullptr;
    count=0;
}
PackedStore::~PackedStore() { close(); }


#include "file_source.inl"
extern "C" __declspec(noinline) void __cdecl trace_file_read(const char*,...) {}

#include "base_initial.inl"


#include "network_queue.h"
void NetworkCommandQueue::enqueue(int value) {commands.push_back(value);}

int NetworkCommandQueue::dequeue(int) {
    if(commands.size()<=0)return 0;
    int value=commands.front();
    commands.erase(commands.begin());
    return value;
}


#include "trophy.inl"

extern "C" {
TrophyInf *trophy_panel;
TrophyRecord trophy_records[256];
char trophy_name[256];
}

#include "caption.inl"
#include "caption_bitmap.inl"
