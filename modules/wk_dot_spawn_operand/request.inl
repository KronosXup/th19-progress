static inline const int &bounded_ref(const int &v, const int &low, const int &high) {
    return v > high ? high : v < low ? low : v;
}
static inline int clamp_spawn_value(int &v, int high) {
    const int low = 0;
    v = bounded_ref(v, low, high);
    return v;
}
int SpawnContext::apply_request(const SpawnRequest *request) {
    enemy.spawn_record = *request;
    enemy.controlled[0].pos = request->origin;
    enemy.spawn_parameter4 = request->parameter4;
    enemy.spawn_parameter3 = request->parameter3;
    enemy.spawn_parameter3_max = request->parameter3;
    enemy.spawn_parameter3_state = request->parameter3;
    enemy.lifecycle_drops.counts[0] = request->parameter5;
    enemy.status_flags = (enemy.status_flags & ~8u) | ((request->mirrored & 1u) << 3);
    enemy.spawn_group_index = clamp_spawn_value(spawn_group_number, 99999);
    spawn_group_mask = static_cast<u8>(1u << (unsigned(enemy.spawn_group_index) & 31));
    enemy.spawn_inherited = request->inherited;
    enemy.start_timer.assign(2);
    enemy.status_flags = (enemy.status_flags & ~0x400u) | ((request->unused & 1u) << 10);
    enemy.group = 0;
    enemy.parent_id = request->parent_id;
    if (request->parameter3 >= 1000)
        enemy.status_flags |= 0x4000;
    enemy.spawn_rank = clamp_spawn_value(spawn_rank_limit, 999);
    f_508f20();
    enemy.sound_at_finish = (enemy.id & 1) + 3;
    if (!enemy.finish_anim) {
        enemy.finish_anim = 37;
        if (enemy.finish_family == 2) {
            switch (enemy.finish_subtype) {
            case 5:
            case 25:
            case 53:
            case 91:
                enemy.finish_anim = 33;
                break;
            case 10:
            case 56:
            case 96:
                enemy.finish_anim = 41;
                break;
            case 15:
            case 106:
                enemy.finish_anim = 45;
                break;
            case 30:
                enemy.finish_anim = 51;
                break;
            case 35:
                enemy.finish_anim = 50;
                break;
            case 40:
                enemy.finish_anim = 49;
                break;
            }
        }
        enemy.finish_bank = 1;
    }
    return 0;
}

void DropState::f_411d70() {
    clear_bytes(this, 0, sizeof(*this));
    radius_x = radius_y = 32.f;
    age.start_at_zero();
}
static_assert(sizeof(DropState) == 0xd0);
static_assert(__builtin_offsetof(Enemy,lifecycle_drops) == 0x5024);
