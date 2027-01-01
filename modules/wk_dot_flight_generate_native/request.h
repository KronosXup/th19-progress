#pragma once
struct AttackSpec {
    Vec position;
    int parameter4,parameter5,hit_points;
    unsigned mirrored,flags;
    int integer0,integer1,integer2,integer3; float real0,real1,real2,real3,real4,real5,real6,real7;
    unsigned parent_id;
    __declspec(noinline) AttackSpec *reset_request();
};
static_assert(sizeof(AttackSpec)==84 && __builtin_offsetof(AttackSpec,integer0)==32 && __builtin_offsetof(AttackSpec,parent_id)==80);
struct GhostSpawnRequest : AttackSpec { GhostSpawnRequest() noexcept; };
struct FocusGate {
    u8 prefix[0x40];
    int selection;
    u8 to_count[8];
    int enemy_count;
    __declspec(noinline) void post(const char *,const AttackSpec *);
};
struct ArrivalRequest {
    FocusGate *target;
    const char *name;
    AttackSpec request;
    unsigned submitted;
};
extern "C" { extern ArrivalRequest attack_request; }
