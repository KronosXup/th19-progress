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
    AbilityCardInf();
    virtual int on0(){return 0;} virtual int on1(){return 0;} virtual int on2(){return 0;}
    virtual int on3(unsigned){return 0;} virtual int on4(){return 0;} virtual int on5(){return 0;}
    virtual int attach_visual(){return 0;} virtual int shot_tick(int,int){return 0;}
    virtual int on8(){return 0;} virtual int on9(){return 0;}
    __declspec(dllexport) virtual int collect(unsigned) {return 0;}
    __declspec(dllexport) virtual int adjust_received_damage(Spirit *,int damage){ return damage; }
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
struct CardHudCallback {int priority;unsigned flags;};
struct DropWatch {
    u8 before_callbacks[8];CardHudCallback *primary_callback,*secondary_callback;
    Bank *bank;
    Bank *card_bank;
    u8 after_bank[4];
    DropObserver root;
    int list_count;
    int slot30, triggered_count, option_count, ordinary_count;
    int by_award_level[16];
    AbilityCardInf *selected_card;
    Handle main_icon, nearby_icons[64];
    AbilityCardInf* nearby_cards[64];int icons_faded;Clock hud_clock; Handle round_history[256]; Handle active_icons[256];AbilityCardInf* active_cards[256];float card_rate;int next_state,hud_enabled;u8 until_counts[0xebc-0xeac];
    __declspec(dllexport) int select_previous(int input);
    __declspec(dllexport) void refill_card_strip(int quiet);
    __declspec(dllexport) void open_card_round();
    __declspec(dllexport) void retire_card_icons();
    __declspec(dllexport) void retire_stage_banks();
    __declspec(dllexport) int reset_card_visuals();
    __declspec(dllexport) void finish_card_stage();
    __declspec(dllexport) void refresh_selected();
    int by_card_id[40];
    unsigned char before_side[0x1000-0xebc-40*4];
    int side;DropSide *context;
    __declspec(dllexport) int apply_passive_cards();
    __declspec(dllexport) int update_secondary_cards();
    __declspec(dllexport) int tick_card_hud();
    __declspec(dllexport) int acquire_character_card(int id,int);
    inline DropObserver *last();
    DropListener *support_4dd3f0(DropListener *selected, int);
    __declspec(dllexport) int support_4dd490(Spirit *enemy, int value);
    __declspec(dllexport) int support_4dd4d0(unsigned event);
};
static_assert(__builtin_offsetof(DropWatch, bank) == 0x10);
static_assert(__builtin_offsetof(DropWatch, root) == 0x1c);

class AbilityCardReimuOpInf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardReimuOpInf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardReimuOpInf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardMarisaOpInf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardMarisaOpInf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardMarisaOpInf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardSeiran1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardSeiran1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardSeiran1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardSeiran2Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardSeiran2Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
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
    __declspec(dllexport) AbilityCardRan1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardRan1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardRan2Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardRan2Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardRan2Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardOrin1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardOrin1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardOrin1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardTsukasa1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardTsukasa1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardTsukasa1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardTsukasa2Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardTsukasa2Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardTsukasa2Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardMamizou1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardMamizou1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardMamizou1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardSuika1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardSuika1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardSuika1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardBiten1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardBiten1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardBiten1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardEnoko1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardEnoko1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardEnoko1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardChiyari1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardChiyari1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardChiyari1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardHisami1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardHisami1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
    ~AbilityCardHisami1Inf() override {picture.support_4cb3d0();}
    int attach_visual() override;
    int shot_tick(int tick, int frame) override;
    void reset_visual() override {drop_visual_flag();event=nullptr;}
    void drop_visual_flag() override {flags&=~2u;}
    CardSlot *event;
};

class AbilityCardZanmu1Inf : public AbilityCardInf {
public:
    __declspec(dllexport) AbilityCardZanmu1Inf() : event(nullptr){flags=(flags & ~10u)|0x44;}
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

class AbilityCardNarumiInf : public AbilityCardInf {
public:
    AbilityCardNarumiInf(){flags=(flags & ~0x4cu)|2;}
    int adjust_received_damage(Spirit *enemy,int amount) override {if(enemy->flags&0x700000)return amount*3/2;return amount;}
    void drop_visual_flag() override {flags|=2u;}
};
static_assert(sizeof(AbilityCardNarumiInf)==96);

class AbilityCardReimu2Inf : public AbilityCardInf {
public:
    AbilityCardReimu2Inf(){flags=(flags & ~0x4cu)|2;}
    int on0() override {return on12();}
    int on1() override {return on12();}
    int on12() override;
    void drop_visual_flag() override {flags|=2u;}
};
static_assert(sizeof(AbilityCardReimu2Inf)==96);

class AbilityCardNitoriInf : public AbilityCardInf {
public:
    AbilityCardNitoriInf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardNitoriInf)==96);

class AbilityCardAunInf : public AbilityCardInf {
public:
    AbilityCardAunInf(){flags=(flags & ~0x4cu)|2;}
    int on0() override {return on12();}
    int on1() override {return on12();}
    int on12() override;
    void drop_visual_flag() override {flags|=2u;}
};
static_assert(sizeof(AbilityCardAunInf)==96);

class AbilityCardAun2Inf : public AbilityCardInf {
public:
    AbilityCardAun2Inf(){flags=(flags & ~0x4cu)|2;}
    int on0() override {return on12();}
    int on1() override {return on12();}
    int on12() override;
    void drop_visual_flag() override {flags|=2u;}
};
static_assert(sizeof(AbilityCardAun2Inf)==96);

class AbilityCardNazrin1Inf : public AbilityCardInf {
public:
    AbilityCardNazrin1Inf(){flags=(flags & ~0x4cu)|2;}
    int on0() override {return on12();}
    int on1() override {return on12();}
    int on12() override;
    void reset_visual() override {flags|=2u;}
    void drop_visual_flag() override {flags|=2u;}
};
static_assert(sizeof(AbilityCardNazrin1Inf)==96);

class AbilityCardNazrin2Inf : public AbilityCardInf {
public:
    AbilityCardNazrin2Inf(){flags=(flags & ~0x4cu)|2;}
    int on0() override {return on12();}
    int on1() override {return on12();}
    int on12() override;
    void drop_visual_flag() override {flags|=2u;}
};
static_assert(sizeof(AbilityCardNazrin2Inf)==96);

class AbilityCardOrin2Inf : public AbilityCardInf {
public:
    AbilityCardOrin2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardOrin2Inf)==96);

class AbilityCardMamizou2Inf : public AbilityCardInf {
public:
    AbilityCardMamizou2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardMamizou2Inf)==96);

class AbilityCardYachie1Inf : public AbilityCardInf {
public:
    AbilityCardYachie1Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardYachie1Inf)==96);

class AbilityCardYachie2Inf : public AbilityCardInf {
public:
    AbilityCardYachie2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardYachie2Inf)==96);

class AbilityCardSaki1Inf : public AbilityCardInf {
public:
    AbilityCardSaki1Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardSaki1Inf)==96);

class AbilityCardSaki2Inf : public AbilityCardInf {
public:
    AbilityCardSaki2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardSaki2Inf)==96);

class AbilityCardToutetsu1Inf : public AbilityCardInf {
public:
    AbilityCardToutetsu1Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardToutetsu1Inf)==96);

class AbilityCardToutetsu2Inf : public AbilityCardInf {
public:
    AbilityCardToutetsu2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardToutetsu2Inf)==96);

class AbilityCardSuika2Inf : public AbilityCardInf {
public:
    AbilityCardSuika2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardSuika2Inf)==96);

class AbilityCardBiten2Inf : public AbilityCardInf {
public:
    AbilityCardBiten2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardBiten2Inf)==96);

class AbilityCardEnoko2Inf : public AbilityCardInf {
public:
    AbilityCardEnoko2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardEnoko2Inf)==96);

class AbilityCardChiyari2Inf : public AbilityCardInf {
public:
    AbilityCardChiyari2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardChiyari2Inf)==96);

class AbilityCardHisami2Inf : public AbilityCardInf {
public:
    AbilityCardHisami2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardHisami2Inf)==96);

class AbilityCardZanmu2Inf : public AbilityCardInf {
public:
    AbilityCardZanmu2Inf(){flags=(flags & ~0x4au)|4;}
    int on8() override;
    void reset_visual() override {drop_visual_flag();}
    void drop_visual_flag() override {flags&=~2u;}
};
static_assert(sizeof(AbilityCardZanmu2Inf)==96);

class AbilityCardNullInf : public AbilityCardInf {
public:
    AbilityCardNullInf(){flags=(flags & ~0x4au)|4;}
};
static_assert(sizeof(AbilityCardNullInf)==96);
