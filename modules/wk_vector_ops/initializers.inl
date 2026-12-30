#include <cstring>
namespace vec768 {
// 51d980 constructs a stack argument with a point at +04 and a range category at +20.
struct PointSample {
    unsigned id;
    Triple position;
    unsigned fields[4];
    int category;

    __declspec(dllexport) PointSample *f_413df0() {
        id = 0;
        position.x = 0.0f; position.y = 0.0f; position.z = 0.0f;
        fields[0] = 0; fields[1] = 0; fields[2] = 0; fields[3] = 0;
        category = 0;
        return this;
    }
};
struct TrackClock {
    int previous, current;
    float fraction;
    int slot;
    unsigned flags;
    void clear() {
        previous = 0; current = 0;
        fraction = 0.0f;
        slot = 0;
        flags = 0;
    }
};
// Two objects at +30c and +374 in 411320. 40edc0 indexes the array at +54.
struct PositionTrack {
    Triple value, from, to, control_a, control_b;
    TrackClock clock;
    int duration, axis_mode[3], mode;
    unsigned flags;

    __declspec(dllexport) PositionTrack *f_411260() {
        value.clear();
        from.clear();
        to.clear();
        control_a.clear();
        control_b.clear();
        clock.clear();
        duration = 0;
        std::memset(axis_mode, 0, sizeof(axis_mode));
        mode = 0;
        flags = 0;
        return this;
    }
};
static_assert(sizeof(PointSample) == 0x24 && __builtin_offsetof(PointSample, position) == 4);
static_assert(sizeof(PositionTrack) == 0x68 && __builtin_offsetof(PositionTrack, axis_mode) == 0x54);
}

// A single update owns both adjacent tracks, absolute first, then relative.
namespace vec768 {
struct MovementTracks {
    PositionTrack absolute, relative;
};
extern "C" __declspec(dllexport) void reset_tracks(MovementTracks *tracks) {
    tracks->absolute.f_411260();
    tracks->relative.f_411260();
}
}
