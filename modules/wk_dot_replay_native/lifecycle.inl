#include "avatar_replay.h"
#include <cstring>
#include <memory_resource>
ReplayChannel::ReplayChannel() {
    std::memset(this,0,sizeof *this);
    inputCursor=afterInputs;
    link.initialize(this);
}
ReplayChannel::~ReplayChannel() noexcept {link.detach();}
inline ReplayInf::ReplayInf():mode(0),unknown14(0),archive(nullptr),body(nullptr),stageOwned{},queueIndex(0),queueSize(0),decoded(nullptr),status(0),tickCounter(0),auxTask(nullptr),currentStage(0),flags(0) {
    std::memset(filename,0,sizeof filename);
}
ReplayInf::~ReplayInf() noexcept {
    if(archive)return_storage(archive);
    for(auto &list:lists) {
        for(auto *node=list.edges.next;node;) {
            auto *event=node->object;
            auto *next=node->edges.next;
            if(event) {
                event->link.detach();
                return_storage(event);
            }
            node=next;
        }
    }
    if(body){return_storage(body);body=nullptr;}
    for(auto &data:stageOwned)if(data){return_storage(data);data=nullptr;}
    if(update){
        auto *manager=chain_manager;
        acquire(chain_lock);manager->remove(update);_Mtx_unlock(&chain_lock);
    }
    if(auxTask){
        auto *manager=chain_manager;
        acquire(chain_lock);manager->remove(auxTask);_Mtx_unlock(&chain_lock);
    }
    if(draw){
        auto *manager=chain_manager;
        acquire(chain_lock);manager->remove(draw);_Mtx_unlock(&chain_lock);
    }
    if(timing_replay==this)timing_replay=nullptr;
}
void AvatarMotion::resetReplaySatellites(int) {
    for (int i=0;i<10;++i)a[i].reset=1;
    for (int i=0;i<12;++i)b[i].reset=1;
}

struct ReplayControlState { unsigned first[2],middle[4],untouched,tail; };
extern "C" {
extern unsigned replay_input_history[32],replay_repeat_history[32];
extern ReplayControlState replay_control_state;
extern unsigned replay_control_snapshot[0x29a];
}
void ReplayInf::activate(){
    if(update)update->flags|=2;
    if(auxTask)auxTask->flags|=2;
    if(draw)draw->flags|=2;
    std::memset(replay_input_history,0,sizeof replay_input_history);
    std::memset(replay_repeat_history,0,sizeof replay_repeat_history);
    replay_control_state.first[0]=0;replay_control_state.first[1]=0;
    std::memset(replay_control_state.middle,0,sizeof replay_control_state.middle);
    replay_control_state.tail=0;
    if(mode==1) {
        cfg_global.index=bounds::clamp(cfg_global.index,0,999);
        auto *series=channels[cfg_global.index].series;
        cfg_global.index=bounds::clamp(cfg_global.index,0,999);currentStage=cfg_global.index;
        auto *player=reinterpret_cast<AvatarMotion*>(drop_sides[0].player);
        player->grid_x=series->gridX;player->grid_y=series->gridY;
        player->center.x=float(series->gridX)/128.f;player->center.y=float(series->gridY)/128.f;
        player->resetReplaySatellites(0);
        player=reinterpret_cast<AvatarMotion*>(drop_sides[0].player);player->focused=series->focused;
        player=reinterpret_cast<AvatarMotion*>(drop_sides[0].player);
        for(auto &pos:player->history)pos={player->grid_x,player->grid_y};
        cfg_global.index=bounds::clamp(cfg_global.index,0,999);
        auto &channel=channels[cfg_global.index];
        channel.recordCursor=channel.records;
        channel.inputCursor=channel.afterInputs;
        channel.flags=0;
        reinterpret_cast<AvatarMotion*>(drop_sides[0].player)->rebuildReplayState(cfg_global.index);
        std::memcpy(replay_control_snapshot,reinterpret_cast<u8*>(series)+0x70,sizeof replay_control_snapshot);
        flags&=~2u;
    }
    tickCounter=0;
}
void ReplayInf::deactivate(){
    if(auxTask)auxTask->flags&=~2u;
    if(draw)draw->flags&=~2u;
}
__declspec(dllexport) ReplayInf *__stdcall create_replay(const char*) {
    debug_memory_resource resource;
    void* memory=resource.allocate(sizeof(ReplayInf),alignof(ReplayInf));
    return new(memory) ReplayInf;
}
__declspec(dllexport) ReplayInf *__fastcall load_replay(const char *name) {
    auto *replay=create_replay(name);
    replay->mode=2;
    if(replay->load(name)!=0) {
        static_cast<TaskInf*>(replay)->~TaskInf();
        return_storage(replay);
        return nullptr;
    }
    return replay;
}
