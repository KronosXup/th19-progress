#pragma once
// A queue holds ten records in memory. Only eight are counted by the insertion routine.
// Keep the extra copy on both shifts: a full queue may write the ninth slot.
struct FrameInput {
    unsigned flags=0;
    int frame=0;
    unsigned keys=0;
};
struct QueuePair {
    FrameInput buffer[2][10], previous[2];
    int count[2]{}, enabled=0, delay=1;
    __declspec(dllexport) void prime();
    __declspec(dllexport) FrameInput *take(int side, FrameInput *output) {
        if (count[side] > 0) {
            previous[side] = buffer[side][0];
            for (int i = 0; i < count[side]; ++i)
                buffer[side][i] = buffer[side][i + 1];
            --count[side];
            if (count[side] >= 0)
                buffer[side][count[side]].frame = -1;
            *output = previous[side];
            return &previous[side];
        }
        return nullptr;
    }
    __declspec(dllexport) void record(int side, const FrameInput *input) {
        for (int i = 0; i < count[side]; ++i) {
            if (input->frame > 10 && buffer[side][i].frame == input->frame)
                return;
        }
        if (buffer[side][0].frame > input->frame) {
            if (count[side] < 8)
                ++count[side];
            for (int i = count[side]; i > 0; --i)
                buffer[side][i] = buffer[side][i - 1];
            buffer[side][0] = *input;
        } else {
            buffer[side][count[side]] = *input;
            if (count[side] < 8)
                ++count[side];
        }
    }
};
struct History {
    int write=0, frame[8]{};
    unsigned value[8]{};
    __declspec(dllexport) int contains(int id) {
        for (int i = 0; i < 8; ++i)
            if (frame[i] == id)
                return 1;
        return 0;
    }
    __declspec(dllexport) unsigned valueFor(int id) {
        for (int i = 0; i < 8; ++i)
            if (frame[i] == id)
                return value[i];
        return 0;
    }
};
struct JoinedInput {
    unsigned flags;
    int frame;
    unsigned left, right;
    JoinedInput() noexcept {flags=0;frame=0;left=0;right=0;}
};
static_assert(sizeof(FrameInput)==12 && sizeof(JoinedInput)==16 &&
              sizeof(QueuePair)==0x118 && sizeof(History)==0x44);
