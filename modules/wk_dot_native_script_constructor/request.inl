#include <algorithm>

int SpawnContext::apply_spawn(const SpawnRequest *request) {
    spawn_record = *request;
    enemy.controlled[0].pos = request->origin;
    enemy.spawn_parameter4 = request->parameter4;
    enemy.spawn_parameter3 = request->parameter3;
    enemy.spawn_parameter3_max = request->parameter3;
    enemy.spawn_parameter3_state = request->parameter3;
    enemy.lifecycle_drops.counts[0] = request->parameter5;
    enemy.status_flags = (enemy.status_flags & ~8u) | ((request->mirrored & 1u) << 3);
    role_stage.bonus.spawn_group_number = std::clamp(role_stage.bonus.spawn_group_number,0,99999);
    enemy.spawn_group_index = role_stage.bonus.spawn_group_number;
    primary.rank = static_cast<u8>(1u << (unsigned(enemy.spawn_group_index) & 31));
    enemy.spawn_inherited = request->inherited;
    Clock &clock=enemy.start_timer;
    clock.initialize_rate();
    clock.current=2;clock.fraction=float(clock.current);clock.previous=clock.current-1;
    enemy.status_flags = (enemy.status_flags & ~0x400u) | ((request->unused & 1u) << 10);
    enemy.group = 0;
    enemy.parent_id = request->parent_id;
    if (request->parameter3 >= 1000)
        enemy.status_flags |= 0x4000;
    role_stage.spawn_rank_limit = std::clamp(role_stage.spawn_rank_limit,0,999);
    enemy.spawn_rank = role_stage.spawn_rank_limit;
    f_508f20();
    enemy.sound_at_finish = (enemy.id & 1) + 3;
    if (!enemy.finish_anim) {
        enemy.finish_anim = 37;
        if (enemy.finish_family == 2) {
            switch (enemy.finish_subtype) {
            case 0: case 20: case 59: case 62: case 101: enemy.finish_anim=37; break;
            case 5:
            case 25:
            case 53:
            case 91:
                enemy.finish_anim = 33;
                break;
            case 15:
            case 106:
                enemy.finish_anim = 45;
                break;
            case 10:
            case 56:
            case 96:
                enemy.finish_anim = 41;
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

static_assert(__builtin_offsetof(Enemy,position_tracks)==0x30c && __builtin_offsetof(Enemy,pair_tracks)==0x49c && __builtin_offsetof(Enemy,active_name)==0x55e8);
int Enemy::initialize_drop_region() {
    position_tracks[0].duration=0; position_tracks[1].duration=0;
    scalar_tracks[0].duration=0; scalar_tracks[2].duration=0; scalar_tracks[1].duration=0; scalar_tracks[3].duration=0;
    for (unsigned k=0;k<4;++k) pair_tracks[k].duration=0;
    collision_radius=32.f;
    effect_times[0]=10;effect_times[1]=10;effect_times[2]=30;effect_times[3]=20;effect_times[4]=10;
    phase_index=-1;finish_anim=0;
    clear_bytes(&controlled[1],0,sizeof(Motion)); clear_bytes(&controlled[0],0,sizeof(Motion)); clear_bytes(&world,0,sizeof(Motion));
    group_extent_x=24.f;group_extent_y=24.f;render_x=24.f;render_y=24.f;animation_heading=0.f;active_link=-1;
    lifecycle_drops.f_411d70();
    contact_clock.start_at_zero();motion_clock.start_at_zero();start_timer.start_at_zero();secondary_timer.start_at_zero();
    hp_flags &= ~2u;active_name[0]=0;
    spawn_parameter3=0;spawn_parameter3_max=0;spawn_parameter3_state=0;damage_accumulator=0;group_state=1;
    slowdown=0.f;damage_scale=0.f;
    for (unsigned k=0;k<8;++k) { ScriptLink &link=link_records[k]; link.mode=-1;link.parameter=-1;link.original_name[0]=0; }
    for (unsigned k=0;k<16;++k) handles[k].v=0;
    for (unsigned k=0;k<16;++k) animation_parents[k]=-1;
    local_speed=1.f;lifecycle_counter=0;link_time=0;
    return 0;
}

void SpawnContext::bind_script(unsigned index,const char *script_name) {
    Context &script=*this;
    script.f_40f220();
    side_index=index; side=&arrival_sides[index];
    enemy.context=&script; enemy.side_index=index;enemy.side=side;
    enemy.membership.item=this;enemy.membership.prev=nullptr;enemy.membership.next=nullptr;enemy.membership.owner=nullptr;
    enemy.initialize_drop_region();
    unsigned serial=next_arrival.value;
    enemy.id=serial;last_arrival=serial;next_arrival.value=serial+1;
    next_arrival.parts.side=0;
    Side *receiving=side;
    ArrivalManager *manager=receiving->manager;
    unsigned serial_next=next_arrival.value;
    lifecycle_state[0]=0;
    if (!serial_next) serial_next=1;
    serial_next |= manager->side_index<<16;
    lifecycle_state[1]=0;
    next_arrival.value=serial_next;
    script.archive=receiving->manager->archive;script.f_436a40(script_name);
    script.active->position=0;script.active->time=0;
}

struct SpawnLife { virtual void dispose(unsigned flags)=0; };
int ArrivalManager::apply_arrivals() {
    animation->pool=side_index;
    frame_counts[0]=0;frame_counts[1]=0;
    if(time_limit>0) {
        if(countdown.current>0) {
            countdown--;
            if(countdown.current<=0) { time_limit=0; countdown.initialize_rate(); countdown.current=0; countdown.fraction=0.f; countdown.previous=-1; }
        }
        int seconds=countdown.current/60;
        int hundredths=(countdown.current%60)*100/60;
        int visible_seconds=seconds>99?99:seconds; int visible_hundredths=seconds>99?99:hundredths;
        auto &out=scene->side[side_index];out.seconds=visible_seconds;out.hundredths=visible_hundredths;
    }
    if(enemies.cursors[enemies.level]) { if(++enemies.level>=4) enemies.level=3; }
    auto *node=enemies.head.next;
    if(!node)enemies.cursors[enemies.level]=nullptr;
    while(node) {
        enemies.cursors[enemies.level]=node->next;
        SpawnContext *actor=node->item;
        if(!(actor->enemy.status_flags&0x200) && actor->f_508f20()==0) node->item->enemy.status_flags &= ~4u;
        else {
            actor=node->item;
            if(actor) { reinterpret_cast<SpawnLife*>(actor)->dispose(0); unload(actor); }
        }
        node=enemies.cursors[enemies.level];
    }
    enemies.cursors[enemies.level]=nullptr;
    if(enemies.level>0)--enemies.level;
    if(side->time->factor>1.01f)side->time->flags|=0x20;else side->time->flags&=~0x20;
    side->time->factor=1.f;age++;return 1;
}
