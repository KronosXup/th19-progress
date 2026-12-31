#pragma once
struct CardRecord;
struct Spirit {
    u8 unused[0x5170];
    u32 flags;
};
__declspec(dllexport) int __stdcall boosted_damage(Spirit* enemy, int amount) {
    if (enemy->flags & 0x700000) {
        amount = amount * 3 / 2;
    }
    return amount;
}

class AbilityCardInf; using DropListener=AbilityCardInf;
using DropObserver=Hook<DropListener>;using DropQueue=HookQueue<DropListener>;
class AbilityCardInf {
public:
    __declspec(dllexport) CardSlot *create_option(int,int,int,int,int);
    void support_4de910(CardSlot *source, int tick,int subframe,int group);
    __declspec(dllexport) AbilityCardInf();
    virtual int on0(){return 0;} virtual int on1(){return 0;} virtual int on2(){return 0;}
    virtual int on3(unsigned){return 0;} virtual int on4(){return 0;} virtual int on5(){return 0;}
    virtual int attach_visual(){return 0;} virtual int shot_tick(int,int){return 0;}
    virtual int on8(){return 0;} virtual int on9(){return 0;}
    __declspec(dllexport) virtual int collect(unsigned) {return 0;}
    __declspec(dllexport) virtual int support_409920(Spirit *,int damage){ return damage; }
    virtual int on12(){return 0;} virtual int observe(const Vec *,int *){return 0;}
    virtual void reset_visual(){}
    __declspec(dllexport) virtual int set_timer(int n){timer.assign(n);return 0;}
    __declspec(dllexport) virtual int get_timer()const{return timer.current;}
    __declspec(dllexport) virtual unsigned special_enabled()const{return (flags>>5)&1u;}
    virtual int on18(unsigned){return 0;} virtual int on19(){return 0;} virtual int on20(){return 0;}
    virtual void drop_visual_flag(){}
    virtual ~AbilityCardInf(){link.detach();}
    int id;unsigned unknown; DropObserver link;
    Handle picture;unsigned handles[4];int before_clock;Clock timer;unsigned mode;
    const CardRecord *record; unsigned other,flags,variant;DropSide *owner;
};
static_assert(sizeof(AbilityCardInf)==0x60);
static_assert(__builtin_offsetof(DropListener, link)==0xc && __builtin_offsetof(DropListener, flags)==0x54);
struct DropWatch {
    u8 before_bank[0x10];
    Bank *bank;
    Bank *card_bank;
    u8 after_bank[4];
    DropObserver root;
    int list_count;
    int slot30, triggered_count, option_count, ordinary_count;
    int by_award_level[(0xebc-0x40)/4];
    int by_card_id[40];
    unsigned char before_side[0x1000-0xebc-40*4];
    int side;
    __declspec(dllexport) int acquire_option_card(int id,int);
    inline DropObserver *last();
    __declspec(dllexport) DropListener *support_4dd3f0(DropListener *selected, int);
    __declspec(dllexport) int support_4dd490(Spirit *enemy, int value);
    __declspec(dllexport) int support_4dd4d0(unsigned event);
};
static_assert(__builtin_offsetof(DropWatch, bank) == 0x10);
static_assert(__builtin_offsetof(DropWatch, root) == 0x1c);

class AbilityCardReimuOpInf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardReimuOpInf();
    ~AbilityCardReimuOpInf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardMarisaOpInf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardMarisaOpInf();
    ~AbilityCardMarisaOpInf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardSeiran1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardSeiran1Inf();
    ~AbilityCardSeiran1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardSeiran2Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardSeiran2Inf();
    ~AbilityCardSeiran2Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardSanae1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardSanae1Inf(){flags=(flags & ~10u)|0x44;event=nullptr;}
    ~AbilityCardSanae1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardSanae2Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardSanae2Inf(){flags=(flags & ~10u)|0x44;event=nullptr;}
    ~AbilityCardSanae2Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardRan1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardRan1Inf();
    ~AbilityCardRan1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardRan2Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardRan2Inf();
    ~AbilityCardRan2Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardOrin1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardOrin1Inf();
    ~AbilityCardOrin1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardTsukasa1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardTsukasa1Inf();
    ~AbilityCardTsukasa1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardTsukasa2Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardTsukasa2Inf();
    ~AbilityCardTsukasa2Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardMamizou1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardMamizou1Inf();
    ~AbilityCardMamizou1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardSuika1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardSuika1Inf();
    ~AbilityCardSuika1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardBiten1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardBiten1Inf();
    ~AbilityCardBiten1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardEnoko1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardEnoko1Inf();
    ~AbilityCardEnoko1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardChiyari1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardChiyari1Inf();
    ~AbilityCardChiyari1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardHisami1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardHisami1Inf();
    ~AbilityCardHisami1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardZanmu1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardZanmu1Inf();
    ~AbilityCardZanmu1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};
static_assert(__builtin_offsetof(ActorPlayer, pending_bank) == 0x4c);
static_assert(__builtin_offsetof(DropSide, watch) == 0x20);
static_assert(__builtin_offsetof(AbilityCardInf, owner) == 0x5c);
static_assert(__builtin_offsetof(AbilityCardReimuOpInf, event) == 0x60);
static_assert(__builtin_offsetof(ShootingPlayer, shots) + __builtin_offsetof(AttackPool, progress) == 0x14b8c);
static_assert(__builtin_offsetof(ShootingPlayer, shots) + __builtin_offsetof(AttackPool, side) == 0x14c30);

static_assert(__builtin_offsetof(DropWatch,by_award_level)==0x40 && __builtin_offsetof(DropWatch,by_card_id)==0xebc && __builtin_offsetof(DropWatch,side)==0x1000);
