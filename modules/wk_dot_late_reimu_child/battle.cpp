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
#include "arena.inl"
#include "construct.inl"
#include "spawn.inl"
#include "credits.inl"
#include "pending.inl"
#include "prepare_program.inl"
#include "tree.inl"
#include "life.inl"
#include "phase_steps.inl"

#include "object_signals.inl"

#include "actor_event.inl"

#include "actor_effects.inl"
#include "actor_aim.inl"

#include "dispose_handles.inl"
#include "bomb.inl"

#include "area_notice.inl"
#include "area_regions.inl"
#include "rect_laser.inl"
#include "area_bombs.inl"

#include "marker.inl"
#include "ex_owner.inl"
#include "marker_calls.inl"

#include "field_projectiles.inl"
#include "reigeki.inl"

#include "starts.inl"

#include "twin.inl"

#include "attack_pool.inl"
#include "wave_update.inl"

#include "extra_roles.inl"

#include "mamizou.inl"

#include "motion_sector.inl"

#include "yachie.inl"

#include "award.inl"

#include "transfer.inl"
#include "marker_update.inl"
#include "player_contacts.inl"
#include "field_cycle.inl"

#include "ex_ran_extra.inl"

#include "role_graphics.h"
namespace role_view {
int Graphics::support_534c70() {
    if (field14 != 0) {
        animation->flush_vertices();
        field14 = 0;
        return device->SetRenderState(14, 0);
    }
    return 0;
}
int Graphics::support_534cb0() {
    if (field14 != 1) {
        animation->flush_vertices();
        field14 = 1;
        return device->SetRenderState(14, 1);
    }
    return 0;
}
int Graphics::support_534cf0() {
    if (field28 != 1) {
        animation->flush_vertices();
        field28 = 1;
        return device->SetRenderState(28, 1);
    }
    return 0;
}
int Graphics::support_535d10() {
    if (field28 != 0) {
        animation->flush_vertices();
        field28 = 0;
        return device->SetRenderState(28, 0);
    }
    return 0;
}
int Graphics::support_534d30(unsigned key, unsigned value) {
    animation->flush_vertices();
    return device->SetRenderState(key, value);
}
__declspec(dllexport) void __stdcall support_535a50(const Transforms *matrices) {
    if (animation)
        animation->flush_vertices();
    role_graphics.device->SetTransform(2, &matrices->world);
    role_graphics.device->SetTransform(3, &matrices->view);
    if (Manager *renderer=animation) {
        renderer->clip.x = matrices->clips[0].x;
        renderer->clip.y = matrices->clips[0].y;
    }
}
void Graphics::support_401ae0(int n) {
    selected = &views[n];
    project_view(selected, &selected->active);
    support_535a50(selected);
    device->SetViewport(&selected->main);
    Manager *renderer=animation;
    renderer->offset_x = float(selected->field_x);
    renderer->offset_y = float(selected->field_y);
    renderer->clip.x = selected->sub_width;
    renderer->clip.y = selected->sub_height;
    selection = 0;
}
}
void Manager::flush_vertices(){
if (!primitives)
        return;
    role_view::role_graphics.device->SetFVF(0x144);
    auto *device = role_view::role_graphics.device;
    device->DrawPrimitiveUP(4, primitives * 2, draw_start, 28);
    ++rendered;
    draw_start = write_cursor;
    primitives = 0;
}


int __cdecl ExtraAttackInf::support_50dd30(ExtraAttackInf *meter) {
    Manager *manager=animation;
    if(manager->cached!=10){
        role_view::role_graphics.support_401ae0(2);
        role_view::role_graphics.support_534c70();
        role_view::role_graphics.support_534d30(23,8);
        animation->clip={0,0};
        manager->cached=10;
    }
    meter->spawner->support_417280(); return 1;
}
inline void select_attack_field_camera(int side){
    Manager *manager=animation;
    const int view=side+5;
    if(manager->cached!=view){
        field_select_camera(0,side);
        if(role_view::role_graphics.field28){
            animation->flush_vertices();
            role_view::role_graphics.field28=0;
            role_view::role_graphics.device->SetRenderState(28,0);
        }
        manager->cached=view;
    }
}
int __cdecl AlertSource::draw_role_field(AlertSource *owner){
    select_attack_field_camera(owner->side);
    if(owner->enabled())owner->aura->on_slot5();
    return 1;
}
extern "C" __declspec(dllexport) int __cdecl draw_attack_field(ExtraAttackInf *meter) {
    select_attack_field_camera(meter->side);
    meter->spawner->draw_children();return 1;
}

inline void record_role_event(int &count){count=int(unsigned(count)+1u);count=bounds::clamp(count,0,999);}
int ExtraAttackInf::support_50e7d0(){record_role_event(context->profile->boss_uses);return spawner->support_50d800();}
int ExtraAttackInf::support_50e820(){record_role_event(context->profile->extra_uses);return spawner->extra_notice();}
int ExtraAttackInf::support_50df40(){
    animation->pool=side;
    spawner->advance_wave();
    if(boss_points>0){
        if(boss_points>=100){
            support_50e820();
            boss_points=-reserve_delay;
            reserve_delay+=100;
            status=60;
        }
        if(elapsed.current%4==0)--boss_points;
    }else if(boss_points<0)++boss_points;
    if(reserve_delay>0)--reserve_delay;
    if(status)--status;
    if(extra_points>0){
        if(extra_points>=200){
            if(spawner->opponent_busy())support_50e820();
            else support_50e7d0();
            extra_points=0;pending_mode=240;
        }
        if(elapsed.current%4==0)--extra_points;
        if(extra_points<0)extra_points=0;
    }
    if(pending_mode)--pending_mode;
    for(int &time:pending.slots) if(time>0 && --time==0)--count;
    if(score.mode_value()==2){
        if(elapsed.current==3600)cap*=2; else if(elapsed.current==7200)cap*=2; else if(elapsed.current==10800)cap=999;
    }
    elapsed++;
    return 1;
}
extern "C" __declspec(dllexport) int __cdecl update_attack_meter(ExtraAttackInf *meter){return meter->support_50df40();}

#include "role_task_chain.inl"
using SelectedOwner=EXOwner *(__cdecl *)(int);
extern "C" const std::array<SelectedOwner,19> role_catalog={
reimu_wave_owner, marisa_wave_owner, sanae_wave_owner, ran_wave_owner, aun_wave_owner, nazrin_wave_owner, seiran_wave_owner, orin_wave_owner, tsukasa_wave_owner, mamizou_wave_owner, yachie_wave_owner, saki_wave_owner, toutetsu_wave_owner, suika_wave_owner, pl14_wave_owner, pl15_wave_owner, pl16_wave_owner, pl17_wave_owner, zanmu_wave_owner
};
int ExtraAttackInf::support_50e5a0(int player){
    using namespace role_tasks;
    Task *logic=role_tasks::Chain::create_entry(update_attack_meter);
    logic->flags &= ~2u; logic->argument=this; role_tasks::Chain::insert_update(logic,29);logic_task=logic;
    Task *field=role_tasks::Chain::create_entry(draw_attack_field);
    field->flags &= ~2u; field->argument=this; role_tasks::Chain::insert_draw(field,38);field_task=field;
    Task *overlay=role_tasks::Chain::create_entry(support_50dd30);
    overlay->flags &= ~2u; overlay->argument=this; role_tasks::Chain::insert_draw(overlay,69);overlay_task=overlay;
    side=player;context=&drop_sides[player];
    context->role_meter=this;
    std::array<int,4> capacities={20,20,24,32};
    auto *meter=context->role_meter;
    score.level=bounds::clamp(score.level,0,int(capacities.size()-1));
    meter->configure_count(capacities[score.level],240);
    auto *profile=context->profile;
    const int selected=profile->character=bounds::clamp(profile->character,0,int(role_catalog.size()-1));
    spawner=role_catalog[selected](player);
    return 0;
}

void TaskInf::flag_tasks(){if(logic_task)logic_task->flags|=2u;if(field_task)field_task->flags|=2u;}
void TaskInf::unflag_tasks(){if(logic_task)logic_task->flags&=~2u;if(field_task)field_task->flags&=~2u;}
void ExtraAttackInf::flag_tasks(){logic_task->flags|=2u;field_task->flags|=2u;overlay_task->flags|=2u;}
inline void role_tasks::Manager::remove_guarded(Task *e){if(e){acquire(chain_lock);remove(e);leave(&chain_lock);}}
ExtraAttackInf::~ExtraAttackInf() {
    role_tasks::chain_manager->remove_guarded(logic_task);
    role_tasks::chain_manager->remove_guarded(field_task);
    role_tasks::chain_manager->remove_guarded(overlay_task);
    context->role_meter=nullptr;
    if(spawner){spawner->retire_children();if(spawner){spawner->~ExtraAttackCharaBaseInf();return_storage(spawner);}spawner=nullptr;}
}
extern "C" __declspec(dllexport) ExtraAttackInf * __fastcall create_role_meter(int player){
 ExtraAttackInf *meter;
 {debug_memory_resource storage;std::pmr::polymorphic_allocator<ExtraAttackInf> pool(&storage);meter=pool.new_object<ExtraAttackInf>();}
 if(meter)meter->support_50e5a0(player);
 return meter;
}
extern "C" __declspec(dllexport) void __fastcall release_role_meter(ExtraAttackInf *meter){meter->ExtraAttackInf::~ExtraAttackInf();}
