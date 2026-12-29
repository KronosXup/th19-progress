#pragma once
struct AttackSpec {
    Vec position;
    int u,v,amount;
    int g,h,i,j,k,l,m,n,o,p,q,r,s,t,flags;
    __declspec(noinline) AttackSpec *reset_request();
};
static_assert(sizeof(AttackSpec)==84);
struct FocusGate {
    u8 prefix[0x40];
    int selection;
    __declspec(noinline) void post(const char *,const AttackSpec *);
};
struct ArrivalRequest {
    FocusGate *target;
    const char *name;
    AttackSpec request;
    unsigned submitted;
};
extern "C" { extern ArrivalRequest attack_request; }
