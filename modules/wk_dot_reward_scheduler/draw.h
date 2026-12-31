#pragma once
#include "vars.h"
#include "bounded.h"
struct Profile {
    int other[3];
    int character;
    u8 before_power[8];int power,reserved_power,power_step; __declspec(dllexport) int support_42fc70();
    int meter, reserve;
    u8 before_levels[0x38-0x2c];
    int extra,boss;
    u8 to_main_lives[0x54-0x40];int main_lives,max_main_lives;u8 before_extra_lives[0x68-0x5c];int lives,pieces,spare0,max_lives;u8 to_bonus[0x84-0x78];int reimu_charge,aun_charge;
    int bonus;
    int multiplier;
    u8 until_assist[4];int reward_charge; bool orin_assist; u8 until_beast[0xa8-0x9d];
    bool saki_first,yachie_first,toutetsu_first,saki_second,yachie_second,toutetsu_second,enoko_assist,biten_assist,chiyari_assist;
    u8 until_suika[3];int suika_level;
    bool hisami_assist,zanmu_assist,mamizou_assist;u8 to_life_side[0xc0-0xbb];int life_side; __declspec(dllexport) void change_lives(int amount,int notify); inline int lives_cap(){return max_lives=bounds::clamp(max_lives,0,7);}
    inline int read_bonus(){return bonus=bounds::clamp(bonus,0,200);}
    inline int read_meter() { return meter=bounds::clamp(meter,0,2500); }
};
struct Table {
    struct Item {
        u8 weight, id, other, kind;
        unsigned data;
    };
    int count;
    u8 extra[0x54];
    Item items[256];
};
struct OverlayPanel;
struct DropSide;
struct LifeHud {Handle main_icons[7]; void refresh_main_lives();Handle icons[10];u8 mid[0x64-0x44];int side;DropSide *owner; __declspec(dllexport) void refresh();};
static_assert(sizeof(LifeHud)==0x6c);
struct Scene {
    u8 before_hud[0x10];LifeHud life_huds[2];u8 extra[0x310-0x10-2*sizeof(LifeHud)];
    OverlayPanel *overlay;
    Table *table;
};
struct DropSide;struct RewardQueue;
struct RewardItem {
    Hook<RewardItem> hook;
    RewardQueue *queue;
    Object image[2];Handle effect;
    Vec position,velocity;float speed,heading;Clock age;
    u8 before_state[0xcc8-0xcb4];
    int state,kind,variant;float pull_speed;int delay,stamp,arg,signal,side;DropSide* context;
    void retire();int show_initial_effect(); __declspec(dllexport) int reveal();

};
struct RewardQueue : HookQueue<RewardItem> {
    Hook<RewardItem>* cursor[4];int depth;
    __declspec(dllexport) void reset(RewardItem*);
};
namespace TaskSystem {struct Task;}
struct RewardPool {
    u8 task_header[8];TaskSystem::Task *tick_task,*draw_upper;unsigned owner_flags;TaskSystem::Task *draw_lower;
    __declspec(dllexport) int f_5217f0(int side_index); __declspec(dllexport) int submit(int upper);
RewardItem entries[316];
    RewardQueue active, small_free, large_free;
    float speed;int spare;int requests, dropped,reserved, state;int rate,progress,frame_value;Vec attract_center;int side;DropSide* context;
    __declspec(dllexport) void reset_round(); __declspec(dllexport) int update_entries();
    __declspec(dllexport) void *issue(int kind, const Vec *at, int item_arg, float angle, float speed, int flags, int extra,
                int side);
    void support_521c60(const Vec *at);
};
static_assert(__builtin_offsetof(RewardPool, progress) == 0xff8ec);
extern "C" {
extern Scene *scene;

}

struct ActorPlayer;
struct ActorPool;
struct DropView;
struct LaserController;
struct RemoteAura;
struct AlertSource { u8 prefix[0x10]; Bank *bank; u8 before_latch[4];int shot_latch;u8 to_aura[0x8c-0x1c]; RemoteAura *aura; u8 before_pending[4]; int pending; };
struct FocusGate;
struct DropWatch;
struct DropSide { __declspec(dllexport) void start_player_items();
    DropView *view;
    ActorPlayer *player;
    FocusGate *focus_gate;
    RewardPool *rewards;
    struct AttackStatus *status;
    LaserController *lasers;
    AlertSource *alert;
    struct LifeReserve {u8 prefix[0x18];int state,previous,current;} *reserve;
    DropWatch *watch;
    u8 c[4];
    PanelOwner *panel;
    Profile *profile;
    ActorPool *actors;
    u8 d[4];
    struct RoleMeter *role_meter;
};
static_assert(sizeof(DropSide)==60 && __builtin_offsetof(DropSide,panel)==40 &&
              __builtin_offsetof(DropSide,profile)==44);
extern "C" DropSide drop_sides[2];
