AbilityCardInf::AbilityCardInf() : id(-1),unknown(0),link{this,{nullptr,nullptr},nullptr},picture{},handles{},before_clock(0),timer{},mode(0),record(nullptr),other(0),flags(0),variant(0),owner(nullptr){}


AbilityCardReimuOpInf::AbilityCardReimuOpInf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardReimuOpInf::attach_visual() {
    event=create_option(0,48,0,48,2);
    
    return 0;
}
int AbilityCardReimuOpInf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,20); return 0;
}
AbilityCardMarisaOpInf::AbilityCardMarisaOpInf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardMarisaOpInf::attach_visual() {
    event=create_option(0,16,0,16,6);
    
    return 0;
}
int AbilityCardMarisaOpInf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,21); return 0;
}
AbilityCardSeiran1Inf::AbilityCardSeiran1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardSeiran1Inf::attach_visual() {
    event=create_option(0,-640,0,-640,7);
    
    return 0;
}
int AbilityCardSeiran1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,22); return 0;
}
AbilityCardSeiran2Inf::AbilityCardSeiran2Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardSeiran2Inf::attach_visual() {
    event=create_option(0,-640,0,-640,7);
    
    return 0;
}
int AbilityCardSeiran2Inf::shot_tick(int tick,int frame) {
    owner->player->pending_bank=owner->player->bank; support_4de910(event,tick,frame,23); return 0;
}

int AbilityCardSanae1Inf::attach_visual() {
    event=create_option(0,-20,0,-20,12);
    
    return 0;
}
int AbilityCardSanae1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,24); return 0;
}

int AbilityCardSanae2Inf::attach_visual() {
    event=create_option(0,28,0,28,12);
    
    return 0;
}
int AbilityCardSanae2Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,25); return 0;
}
AbilityCardRan1Inf::AbilityCardRan1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardRan1Inf::attach_visual() {
    event=create_option(0,28,0,28,17);
    if(event){event->vertical_rate=10;event->horizontal_rate=10;event->motion=&CardSlot::track_focus;}
    return 0;
}
int AbilityCardRan1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,26); return 0;
}
AbilityCardRan2Inf::AbilityCardRan2Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardRan2Inf::attach_visual() {
    event=create_option(0,-40,0,-40,17);
    if(event){event->vertical_rate=10;event->horizontal_rate=10;event->motion=&CardSlot::track_focus;}
    return 0;
}
int AbilityCardRan2Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,27); return 0;
}
AbilityCardSuika1Inf::AbilityCardSuika1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardSuika1Inf::attach_visual() {
    event=create_option(0,-22,0,-22,30);
    if(event){event->card=5;event->motion=&CardSlot::track_trail;}
    return 0;
}
int AbilityCardSuika1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,32); return 0;
}
AbilityCardOrin1Inf::AbilityCardOrin1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardOrin1Inf::attach_visual() {
    event=create_option(0,40,0,40,21);
    
    return 0;
}
int AbilityCardOrin1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,28); return 0;
}
AbilityCardTsukasa1Inf::AbilityCardTsukasa1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardTsukasa1Inf::attach_visual() {
    event=create_option(0,-22,0,-22,23);
    
    return 0;
}
int AbilityCardTsukasa1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,29); return 0;
}
AbilityCardTsukasa2Inf::AbilityCardTsukasa2Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardTsukasa2Inf::attach_visual() {
    event=create_option(0,22,0,22,23);
    
    return 0;
}
int AbilityCardTsukasa2Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,30); return 0;
}
AbilityCardMamizou1Inf::AbilityCardMamizou1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardMamizou1Inf::attach_visual() {
    event=create_option(0,48,0,48,26);
    
    return 0;
}
int AbilityCardMamizou1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,31); return 0;
}
AbilityCardBiten1Inf::AbilityCardBiten1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardBiten1Inf::attach_visual() {
    event=create_option(0,22,0,22,34);
    
    return 0;
}
int AbilityCardBiten1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,33); return 0;
}
AbilityCardEnoko1Inf::AbilityCardEnoko1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardEnoko1Inf::attach_visual() {
    event=create_option(0,16,0,16,37);
    
    return 0;
}
int AbilityCardEnoko1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,34); return 0;
}
AbilityCardChiyari1Inf::AbilityCardChiyari1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardChiyari1Inf::attach_visual() {
    event=create_option(0,-64,0,-64,40);
    
    return 0;
}
int AbilityCardChiyari1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,35); return 0;
}
AbilityCardHisami1Inf::AbilityCardHisami1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardHisami1Inf::attach_visual() {
    event=create_option(0,-64,0,-64,46);
    if(event){event->motion=&CardSlot::follow_enemy;event->card=5;}
    return 0;
}
int AbilityCardHisami1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,36); return 0;
}
AbilityCardZanmu1Inf::AbilityCardZanmu1Inf() : event(nullptr) {flags=(flags & ~10u)|0x44;}
int AbilityCardZanmu1Inf::attach_visual() {
    event=create_option(0,16,0,16,50);
    
    return 0;
}
int AbilityCardZanmu1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,37); return 0;
}
CardSlot *AbilityCardInf::create_option(int,int low,int,int high,int script){
    auto *player=static_cast<BombPilot*>(owner->player);
    CardSlot *slot=nullptr;
    for(auto &option:player->options)if(!option.state){slot=&option;break;}
    if(slot){
        slot->state=2;slot->picture.support_4cb3d0();
        slot->card=unknown;
        slot->offsets[0]={0,int(unsigned(low)<<7)};
        slot->offsets[1]={0,int(unsigned(high)<<7)};
        auto off=slot->offsets[player->focused!=0];
        slot->point={int(unsigned(player->fixed_position.x)+unsigned(off.x)),int(unsigned(player->fixed_position.y)+unsigned(off.y))};
        slot->x=slot->point.x;slot->y=slot->point.y;
        Bank *bank=owner->watch->bank;Handle id;
        bank->support_4cb960(&id,bank->number,script,nullptr,0.f,14,0,nullptr);
        picture=id;slot->picture=id;
        auto *sprite=animation->lookup(id);
        if(!sprite){slot->picture={};slot->phase=0;return slot;}
        sprite->world.y=-999.f;slot->phase=0;
    }
    return slot;
}

void CardSlot::follow_enemy(){
    Vec old={float(x)/128.f,float(y)/128.f,0.f};
    auto *manager=context->focus_gate;
    if(!manager)phase=0;
    else if(!phase)phase=manager->support_508530(old,128.f).value;
    flags|=2;
    if(phase){
        if(context->focus_gate && !context->focus_gate->enemies.contains(phase)){phase=0;return;}
        FoundTarget chosen;chosen=unsigned(phase);auto *enemy=chosen.support_50d3e0();
        if(!enemy || !enemy->targetable()){phase=0;return;}
        const float dx=enemy->position.x-old.x,dy=enemy->position.y-old.y;
        const float distance=float(runtime_sqrt(double(dx*dx+dy*dy)));
        float speed;
        if(distance>=64.f)speed=distance>=128.f?5.f:2.f;
        else if(distance>=48.f)speed=-2.f;
        else return;
        const float angle=angle_from_shot(old,enemy->position);
        Vec offset{};ring_polar(&offset,angle,speed);
        point={int((old.x+offset.x)*128.f),int((old.y+offset.y)*128.f)};
    }else{
        auto *player=static_cast<BombPilot*>(context->player);
        if(card==5)point={int(player->position.x*128.f),int((player->position.y-32.f)*128.f)};
        else {
          const Pair &shift=player->config->option_offsets[card];
          point={int((player->position.x+shift.x)*128.f),int((player->position.y+shift.y)*128.f)};
        }
    }
    offsets[0]=point;offsets[1]=point;
}

int BombPilot::support_546d10(CardSlot *slot){
    if(!slot->state)return 0;
    if(!(action_flags&2)){
        if(!(slot->flags&2)){
            const auto &offset=slot->offsets[focused!=0];
            slot->point={offset.x+fixed_position.x,offset.y+fixed_position.y};
        }
        if(slot->motion)(slot->*slot->motion)();
    }else{
        slot->point=fixed_position;
        if(retire_age>=30){
            slot->state=0;slot->picture.signal(1);slot->secondary_picture.signal(1);return 0;
        }
    }
    if(!slot->horizontal_rate){
        if(option_easing>=30){
            CardPoint diff={(slot->point.x-slot->displayed.x)*option_easing/100,(slot->point.y-slot->displayed.y)*option_easing/100};
            if(diff.x || diff.y){
                slot->displayed.x+=diff.x;slot->displayed.y+=diff.y;
            }else slot->displayed=slot->point;
        }
    }else{
        --slot->horizontal_rate;slot->displayed=slot->point;
    }
    const Vec pos={float(slot->displayed.x)/128.f,float(slot->displayed.y)/128.f,0.f};
    auto *drawer=animation;
    if(auto *first=drawer->lookup(slot->picture))first->world=pos;
    if(auto *next=drawer->lookup(slot->secondary_picture))next->world=pos;
    return 0;
}

template<class T> T *__stdcall make_character_card(const CardRecord *){
    debug_memory_resource memory;
    std::pmr::polymorphic_allocator<T> pool(&memory);
    return ::new(pool.allocate(1)) T();
}
template __declspec(dllexport) AbilityCardSanae1Inf *__stdcall make_character_card<AbilityCardSanae1Inf>(const CardRecord *);
template __declspec(dllexport) AbilityCardSanae2Inf *__stdcall make_character_card<AbilityCardSanae2Inf>(const CardRecord *);

template <class T> void Hook<T>::f_4098b0(Hook *node){auto *last=this;while(last->edges.next)last=last->edges.next;node->after(last);}
template __declspec(dllexport) void Hook<AbilityCardInf>::f_4098b0(Hook *);
struct CardRecord {const char *key;int number;int minimum,limit,count,first_image,second_image,selectable;};
constexpr CardRecord ordinary_card(const char *key,int id){return {key,id,1,999,1,5+2*id,6+2*id,1};}
extern "C" { __declspec(dllexport) CardRecord card_records[41]={
    ordinary_card("POWERUP",0),
    ordinary_card("REIMU1",1),
    ordinary_card("REIMU2",2),
    ordinary_card("MARISA1",3),
    ordinary_card("MARISA2",4),
    ordinary_card("SANAE1",5),
    ordinary_card("SANAE2",6),
    ordinary_card("RAN1",7),
    ordinary_card("RAN2",8),
    ordinary_card("AUN1",9),
    ordinary_card("AUN2",10),
    ordinary_card("NAZRIN1",11),
    ordinary_card("NAZRIN2",12),
    ordinary_card("SEIRAN1",13),
    ordinary_card("SEIRAN2",14),
    ordinary_card("ORIN1",15),
    ordinary_card("ORIN2",16),
    ordinary_card("TSUKASA1",17),
    ordinary_card("TSUKASA2",18),
    ordinary_card("MAMIZOU1",19),
    ordinary_card("MAMIZOU2",20),
    ordinary_card("YACHIE1",21),
    ordinary_card("YACHIE2",22),
    ordinary_card("SAKI1",23),
    ordinary_card("SAKI2",24),
    ordinary_card("TOUTETSU1",25),
    ordinary_card("TOUTETSU2",26),
    ordinary_card("SUIKA1",27),
    ordinary_card("SUIKA2",28),
    ordinary_card("BITEN1",29),
    ordinary_card("BITEN2",30),
    ordinary_card("ENOKO1",31),
    ordinary_card("ENOKO2",32),
    ordinary_card("CHIYARI1",33),
    ordinary_card("CHIYARI2",34),
    ordinary_card("HISAMI1",35),
    ordinary_card("HISAMI2",36),
    ordinary_card("ZANMU1",37),
    ordinary_card("ZANMU2",38),
    {"BACK",40,1,999,1,3,4,0},{}
}; }
extern "C" __declspec(dllexport) CardRecord *__fastcall card_record_for(int id) {
    for(int i=0;i<41;++i)if(card_records[i].number==id)return &card_records[i];
    return &card_records[39];
}

extern "C" { int card_award_level; }
// The roster here contains player-shot options only; other classes have separate
// construction and activation rules and are deliberately outside this entry.
int DropWatch::acquire_option_card(int id,int) {
    if(list_count>=256)return -1;
    AbilityCardInf *card;
    switch(id) {
    case 29: card=make_character_card<AbilityCardBiten1Inf>(nullptr);break;
    case 33: card=make_character_card<AbilityCardChiyari1Inf>(nullptr);break;
    case 31: card=make_character_card<AbilityCardEnoko1Inf>(nullptr);break;
    case 35: card=make_character_card<AbilityCardHisami1Inf>(nullptr);break;
    case 19: card=make_character_card<AbilityCardMamizou1Inf>(nullptr);break;
    case 3: card=make_character_card<AbilityCardMarisaOpInf>(nullptr);break;
    case 15: card=make_character_card<AbilityCardOrin1Inf>(nullptr);break;
    case 7: card=make_character_card<AbilityCardRan1Inf>(nullptr);break;
    case 8: card=make_character_card<AbilityCardRan2Inf>(nullptr);break;
    case 1: card=make_character_card<AbilityCardReimuOpInf>(nullptr);break;
    case 5: card=make_character_card<AbilityCardSanae1Inf>(nullptr);break;
    case 6: card=make_character_card<AbilityCardSanae2Inf>(nullptr);break;
    case 13: card=make_character_card<AbilityCardSeiran1Inf>(nullptr);break;
    case 14: card=make_character_card<AbilityCardSeiran2Inf>(nullptr);break;
    case 27: card=make_character_card<AbilityCardSuika1Inf>(nullptr);break;
    case 17: card=make_character_card<AbilityCardTsukasa1Inf>(nullptr);break;
    case 18: card=make_character_card<AbilityCardTsukasa2Inf>(nullptr);break;
    case 37: card=make_character_card<AbilityCardZanmu1Inf>(nullptr);break;
    default:return -1;
    }
    if(!card)return -1;
    card->id=id;
    card->variant=side;
    card->owner=&drop_sides[side];
    card->flags|=1;
    card->unknown=list_count+1;
    card_award_level=bounds::clamp(card_award_level,0,99999);
    card->other=card_award_level;
    ++by_award_level[card_award_level];
    ++by_card_id[id];
    root.f_4098b0(&card->link);
    ++option_count;
    card->record=card_record_for(id);
    return ++list_count;
}
