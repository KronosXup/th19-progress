#pragma once
struct AttackSpec {
    Vec position;
    int u,v,amount;
    int g,h,ia,ib,ic,id;
    float fa,fb,fc,fd;
    int q,r,s,t,flags;
    __declspec(noinline) AttackSpec *reset_request();
};
static_assert(sizeof(AttackSpec)==84);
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
