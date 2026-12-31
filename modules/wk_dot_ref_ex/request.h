#include "found_target.h"
#pragma once
struct AttackSpec {
    Vec position;
    int u,v,amount;
    int g,h,i,j,k,l,m,n,o,p,q,r,s,t,flags;
    __declspec(noinline) AttackSpec *reset_request();
};
static_assert(sizeof(AttackSpec)==84);
struct ShotEnemy {
    u8 to_world[0x1278];
    Vec position;
    u8 to_render[0x639c-0x1278-sizeof(Vec)];
    unsigned render_flags,status_flags;
    u8 to_id[0x6858-0x63a4];unsigned id;
    int support_42fc50() const;
    bool targetable() const {return !(render_flags&0x21) && !(status_flags&0xc00);}
};
using EnemyNode=Hook<ShotEnemy>;
struct Enemies : HookQueue<ShotEnemy> {
    EnemyNode *cursors[4];
    int level;
    EnemyNode *first(){
        if(cursors[level] && ++level>=4)level=3;
        auto *n=head.edges.next;cursors[level]=n?n->edges.next:nullptr;return n;
    }
    EnemyNode *advance(){auto *n=cursors[level];if(n)cursors[level]=n->edges.next;return n;}
    void end(){cursors[level]=nullptr;if(level>0)--level;}
    bool contains(unsigned id) {
        for (auto *entry=first();entry;entry=advance()) {
            if(entry->object->id==id){end();return true;}
        }
        end();return false;
    }
};
inline FoundTarget &FoundTarget::operator=(const ShotEnemy *obj){value=obj?obj->id:0;return *this;}
struct FocusGate {
    u8 prefix[0x40];
    int selection;
    u8 to_count[8];
    int enemy_count;
    u8 to_pending[0x54-0x50]; int pending[16]; u8 to_enemies[0x4b4c-0x94];Enemies enemies;u8 after_enemies[4];int shot_tick_enabled;
    __declspec(dllexport) ShotEnemy *support_40eab0();
    __declspec(dllexport) void support_40ea60();
    ShotEnemy *next_target() { auto *n=enemies.advance(); return n?n->object:nullptr; }
    __declspec(dllexport) ShotEnemy *support_40fb70(unsigned id);
    FoundTarget support_508530(const Vec &at,float radius);

    __declspec(noinline) void post(const char *,const AttackSpec *);
};
struct ArrivalRequest {
    FocusGate *target;
    const char *name;
    AttackSpec request;
    unsigned submitted;
};
extern "C" { extern ArrivalRequest attack_request; }

static_assert(__builtin_offsetof(ShotEnemy,id)==0x6858 && __builtin_offsetof(FocusGate,enemies)==0x4b4c && sizeof(Enemies)==40);
