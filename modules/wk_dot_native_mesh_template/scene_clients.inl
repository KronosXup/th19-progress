
inline void Object::support_40cdb0(int code) {
    signal(code);
    advance();
}

struct SceneCommand {
    short op, stride, script, slot;
    inline SceneCommand *next() {
        return reinterpret_cast<SceneCommand *>(reinterpret_cast<u8 *>(this) + stride);
    }
};
struct SceneTrack {
    u8 head[3], flags;
    u8 before_commands[0x18];
    SceneCommand first;
};
struct SceneCounts {
    short tracks, instances;
};
struct StageTask {
    unsigned unknown, flags;
};
struct AnimationScene {
    u8 header[8];
    StageTask *first_task, *second_task;
    u8 before_state[0x24 - 0x10];
    int state;
    u8 before_fixed[0x3c4 - 0x28];
    Object fixed[8];
    u8 before_instances[0x35e8 - 0x3c4 - 8 * sizeof(Object)];
    Object *instances;
    SceneCounts *counts;
    SceneTrack **tracks;
    u8 before_bank[8];
    Bank *bank;
    u8 before_task[0x3634 - 0x3600];
    StageTask *last_task;
    __declspec(dllexport) int support_4ebe70();
    __declspec(dllexport) void support_4eba70(int code);
};
static_assert(__builtin_offsetof(AnimationScene, instances) == 0x35e8 &&
              __builtin_offsetof(AnimationScene, bank) == 0x35fc &&
              __builtin_offsetof(AnimationScene, last_task) == 0x3634 &&
              __builtin_offsetof(SceneTrack, first) == 0x1c);

void AnimationScene::support_4eba70(int code) {
    int i = 0;
    Object *p = instances;
    if (p) {
        for (; i < counts->instances; ++i, ++p)
            p->support_40cdb0(code);
    }
    for (int k = 0; k < 8; ++k)
        fixed[k].support_40cdb0(code);
}

int AnimationScene::support_4ebe70() {
    for (int i = 0; i < counts->tracks; ++i) {
        SceneTrack *track = tracks[i];
        if (track->flags & 1) {
            int running = 0;
            for (auto *item = &track->first; item->op >= 0; item = item->next()) {
                Object &object = instances[item->slot];
                object.advance();
                if (object.position >= 0)
                    ++running;
            }
            if (!running)
                track->flags &= ~1;
        }
    }
    return 0;
}
