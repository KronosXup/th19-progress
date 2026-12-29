// A queue holds ten records in memory. Only eight are counted by the insertion routine.
// Keep the extra copy on both shifts: a full queue may write the ninth slot.
struct FrameInput {
    unsigned flags;
    int frame;
    unsigned keys;
};
struct QueuePair {
    FrameInput buffer[2][10], previous[2];
    int count[2], enabled, delay;
    __declspec(dllexport) __declspec(noinline) void f_432260() {
        for (int i = 0; i < 10; ++i) {
            buffer[0][i].flags = 0;
            buffer[1][i].flags = 0;
            buffer[0][i].keys = 0;
            buffer[1][i].keys = 0;
        }
        count[0] = delay;
        count[1] = delay;
        enabled = 1;
    }
    __declspec(dllexport) FrameInput *f_55ea20(int side, FrameInput *output) {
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
    __declspec(dllexport) void f_55ead0(int side, const FrameInput *input) {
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
    int write, frame[8];
    unsigned value[8];
    __declspec(dllexport) int f_4323d0(int id) {
        for (int i = 0; i < 8; ++i)
            if (frame[i] == id)
                return 1;
        return 0;
    }
    __declspec(dllexport) unsigned f_432400(int id) {
        for (int i = 0; i < 8; ++i)
            if (frame[i] == id)
                return value[i];
        return 0;
    }
};
struct LocalList {
    unsigned data[6];
    __declspec(dllexport) __declspec(noinline) void append(unsigned value);
};
struct Joined {
    unsigned flags;
    int frame;
    unsigned left, right;
};
struct Pair {
    u8 header[0x38];
    int status, pending, frame, last, wait, remote;
    unsigned sequence, a, b;
    u8 fields[0x68 - 0x5c];
    int blocked, timeout;
    unsigned flags;
    u8 gap[0x88 - 0x74];
    int state, local;
    unsigned unknown, interval;
    Input players[2];
    int player_fields[2];
    u8 before_names[0x720-0x620];
    char active_name[0x100], pending_name[0x100];
    u8 after_names[0xe24-0x920];
    int threshold;
    u8 reserved[0xe48 - 0xe28];
    Joined live;
    FrameInput alternate;
    Joined previous;
    FrameInput pending_inputs[4];
    int remaining;
    u8 between[0xeb4 - 0xea8];
    LocalList outgoing;
    Joined empty[2];
    u8 middle[0xf10 - 0xeec];
    int next;
    u8 tail[0xf28 - 0xf14];
    LocalList actions;
    QueuePair queues;
    History history;
    __declspec(dllexport) __declspec(noinline) void f_432990();
    __declspec(dllexport) void f_431000(int);
    __declspec(dllexport) void f_430ec0();
};
static_assert(sizeof(FrameInput) == 12 && sizeof(Input) == 0x2c0 && sizeof(QueuePair) == 0x118);
static_assert(__builtin_offsetof(Pair, players) == 0x98 && __builtin_offsetof(Pair, queues) == 0xf40 &&
              __builtin_offsetof(Pair, history) == 0x1058);
