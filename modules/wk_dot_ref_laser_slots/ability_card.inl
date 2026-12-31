#include <cstring>
AbilityCardInf::AbilityCardInf() : id(-1),unknown(0),link{this,{nullptr,nullptr},nullptr},picture{},handles{},before_clock(0),timer{},mode(0),record(nullptr),other(0),flags(0),variant(0),owner(nullptr){}



int AbilityCardReimuOpInf::attach_visual() {
    event=create_option(0,48,0,48,2);
    
    return 0;
}
int AbilityCardReimuOpInf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,20); return 0;
}

int AbilityCardMarisaOpInf::attach_visual() {
    event=create_option(0,16,0,16,6);
    
    return 0;
}
int AbilityCardMarisaOpInf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,21); return 0;
}

int AbilityCardSeiran1Inf::attach_visual() {
    event=create_option(0,-640,0,-640,7);
    
    return 0;
}
int AbilityCardSeiran1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,22); return 0;
}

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

int AbilityCardRan1Inf::attach_visual() {
    event=create_option(0,28,0,28,17);
    if(event){event->vertical_rate=10;event->horizontal_rate=10;event->motion=&CardSlot::track_focus;}
    return 0;
}
int AbilityCardRan1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,26); return 0;
}

int AbilityCardRan2Inf::attach_visual() {
    event=create_option(0,-40,0,-40,17);
    if(event){event->vertical_rate=10;event->horizontal_rate=10;event->motion=&CardSlot::track_focus;}
    return 0;
}
int AbilityCardRan2Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,27); return 0;
}

int AbilityCardSuika1Inf::attach_visual() {
    event=create_option(0,-22,0,-22,30);
    if(event){event->card=5;event->motion=&CardSlot::track_trail;}
    return 0;
}
int AbilityCardSuika1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,32); return 0;
}

int AbilityCardOrin1Inf::attach_visual() {
    event=create_option(0,40,0,40,21);
    
    return 0;
}
int AbilityCardOrin1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,28); return 0;
}

int AbilityCardTsukasa1Inf::attach_visual() {
    event=create_option(0,-22,0,-22,23);
    
    return 0;
}
int AbilityCardTsukasa1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,29); return 0;
}

int AbilityCardTsukasa2Inf::attach_visual() {
    event=create_option(0,22,0,22,23);
    
    return 0;
}
int AbilityCardTsukasa2Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,30); return 0;
}

int AbilityCardMamizou1Inf::attach_visual() {
    event=create_option(0,48,0,48,26);
    
    return 0;
}
int AbilityCardMamizou1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,31); return 0;
}

int AbilityCardBiten1Inf::attach_visual() {
    event=create_option(0,22,0,22,34);
    
    return 0;
}
int AbilityCardBiten1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,33); return 0;
}

int AbilityCardEnoko1Inf::attach_visual() {
    event=create_option(0,16,0,16,37);
    
    return 0;
}
int AbilityCardEnoko1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,34); return 0;
}

int AbilityCardChiyari1Inf::attach_visual() {
    event=create_option(0,-64,0,-64,40);
    
    return 0;
}
int AbilityCardChiyari1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,35); return 0;
}

int AbilityCardHisami1Inf::attach_visual() {
    event=create_option(0,-64,0,-64,46);
    if(event){event->motion=&CardSlot::follow_enemy;event->card=5;}
    return 0;
}
int AbilityCardHisami1Inf::shot_tick(int tick,int frame) {
    support_4de910(event,tick,frame,36); return 0;
}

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
          const Pair &shift=player->config->loose[3+card];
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
    return pool.template new_object<T>();
}
template __declspec(dllexport) AbilityCardSanae1Inf *__stdcall make_character_card<AbilityCardSanae1Inf>(const CardRecord *);
template __declspec(dllexport) AbilityCardSanae2Inf *__stdcall make_character_card<AbilityCardSanae2Inf>(const CardRecord *);

template <class T> void Hook<T>::support_4098b0(Hook *node){auto *last=this;while(last->edges.next)last=last->edges.next;node->after(last);}
template __declspec(dllexport) void Hook<AbilityCardInf>::support_4098b0(Hook *);
struct CardRecord {const char *key;int number;int minimum,limit;unsigned char category;int first_image,second_image,selectable;};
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
static inline CardRecord *find_card_id(int id) {
    for(int i=0;i<41;++i)if(card_records[i].number==id)return &card_records[i];
    return &card_records[39];
}

extern "C" __declspec(dllexport) CardRecord *__fastcall card_record_for(int id) {return find_card_id(id);}
extern "C" { int card_award_level; }
int AbilityCardReimu2Inf::on12(){
    if(flags&2u){owner->profile->reimu_charge=50;flags&=~2u;}
    return 0;
}
int AbilityCardNitoriInf::on8(){
    static_cast<BombPilot*>(owner->player)->collection_ranges[0]=10.f;
    static_cast<BombPilot*>(owner->player)->collection_ranges[1]=30.f;
    static_cast<BombPilot*>(owner->player)->collection_ranges[2]=110.f;
    static_cast<BombPilot*>(owner->player)->collection_ranges[3]=110.f;
    
    return 0;
}
int AbilityCardAunInf::on12(){
    if(flags&2u){owner->profile->aun_charge=125;flags&=~2u;}
    return 0;
}
int AbilityCardAun2Inf::on12(){
    if(flags&2u){owner->profile->bonus=125;flags&=~2u;}
    return 0;
}
int AbilityCardNazrin1Inf::on12(){if(flags&2u){owner->profile->change_lives(2,false);flags&=~2u;}return 0;}
int AbilityCardNazrin2Inf::on12(){
    if(flags&2u){owner->profile->multiplier=150;flags&=~2u;}
    return 0;
}
int AbilityCardOrin2Inf::on8(){
    owner->profile->orin_assist=true;
    return 0;
}
int AbilityCardMamizou2Inf::on8(){
    owner->profile->mamizou_assist=true;
    return 0;
}
int AbilityCardYachie1Inf::on8(){
    owner->profile->yachie_first=true;
    return 0;
}
int AbilityCardYachie2Inf::on8(){
    owner->profile->yachie_second=true;
    return 0;
}
int AbilityCardSaki1Inf::on8(){
    owner->profile->saki_first=true;
    return 0;
}
int AbilityCardSaki2Inf::on8(){
    owner->profile->saki_second=true;
    return 0;
}
int AbilityCardToutetsu1Inf::on8(){
    owner->profile->toutetsu_first=true;
    return 0;
}
int AbilityCardToutetsu2Inf::on8(){
    owner->profile->toutetsu_second=true;
    return 0;
}
int AbilityCardSuika2Inf::on8(){
    owner->profile->suika_level=50;
    return 0;
}
int AbilityCardBiten2Inf::on8(){
    owner->profile->biten_assist=true;
    return 0;
}
int AbilityCardEnoko2Inf::on8(){
    owner->profile->enoko_assist=true;
    return 0;
}
int AbilityCardChiyari2Inf::on8(){
    owner->profile->chiyari_assist=true;
    return 0;
}
int AbilityCardHisami2Inf::on8(){
    owner->profile->hisami_assist=true;
    return 0;
}
int AbilityCardZanmu2Inf::on8(){
    owner->profile->zanmu_assist=true;
    return 0;
}

int DropWatch::acquire_character_card(int id,int) {
    if(list_count>=256)return -1;
    AbilityCardInf *card;
    switch(id) {
    case 39: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardNullInf> pool(&memory);card=pool.new_object<AbilityCardNullInf>(); break; }
    case 1: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardReimuOpInf> pool(&memory);card=pool.new_object<AbilityCardReimuOpInf>(); break; }
    case 2: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardReimu2Inf> pool(&memory);card=pool.new_object<AbilityCardReimu2Inf>(); break; }
    case 0: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardNarumiInf> pool(&memory);card=pool.new_object<AbilityCardNarumiInf>(); break; }
    case 3: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardMarisaOpInf> pool(&memory);card=pool.new_object<AbilityCardMarisaOpInf>(); break; }
    case 4: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardNitoriInf> pool(&memory);card=pool.new_object<AbilityCardNitoriInf>(); break; }
    case 9: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardAunInf> pool(&memory);card=pool.new_object<AbilityCardAunInf>(); break; }
    case 10: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardAun2Inf> pool(&memory);card=pool.new_object<AbilityCardAun2Inf>(); break; }
    case 11: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardNazrin1Inf> pool(&memory);card=pool.new_object<AbilityCardNazrin1Inf>(); break; }
    case 12: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardNazrin2Inf> pool(&memory);card=pool.new_object<AbilityCardNazrin2Inf>(); break; }
    case 13: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardSeiran1Inf> pool(&memory);card=pool.new_object<AbilityCardSeiran1Inf>(); break; }
    case 14: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardSeiran2Inf> pool(&memory);card=pool.new_object<AbilityCardSeiran2Inf>(); break; }
    case 5: { card=make_character_card<AbilityCardSanae1Inf>(nullptr); break; }
    case 6: { card=make_character_card<AbilityCardSanae2Inf>(nullptr); break; }
    case 7: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardRan1Inf> pool(&memory);card=pool.new_object<AbilityCardRan1Inf>(); break; }
    case 8: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardRan2Inf> pool(&memory);card=pool.new_object<AbilityCardRan2Inf>(); break; }
    case 15: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardOrin1Inf> pool(&memory);card=pool.new_object<AbilityCardOrin1Inf>(); break; }
    case 16: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardOrin2Inf> pool(&memory);card=pool.new_object<AbilityCardOrin2Inf>(); break; }
    case 17: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardTsukasa1Inf> pool(&memory);card=pool.new_object<AbilityCardTsukasa1Inf>(); break; }
    case 18: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardTsukasa2Inf> pool(&memory);card=pool.new_object<AbilityCardTsukasa2Inf>(); break; }
    case 19: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardMamizou1Inf> pool(&memory);card=pool.new_object<AbilityCardMamizou1Inf>(); break; }
    case 20: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardMamizou2Inf> pool(&memory);card=pool.new_object<AbilityCardMamizou2Inf>(); break; }
    case 21: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardYachie1Inf> pool(&memory);card=pool.new_object<AbilityCardYachie1Inf>(); break; }
    case 22: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardYachie2Inf> pool(&memory);card=pool.new_object<AbilityCardYachie2Inf>(); break; }
    case 23: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardSaki1Inf> pool(&memory);card=pool.new_object<AbilityCardSaki1Inf>(); break; }
    case 24: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardSaki2Inf> pool(&memory);card=pool.new_object<AbilityCardSaki2Inf>(); break; }
    case 25: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardToutetsu1Inf> pool(&memory);card=pool.new_object<AbilityCardToutetsu1Inf>(); break; }
    case 26: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardToutetsu2Inf> pool(&memory);card=pool.new_object<AbilityCardToutetsu2Inf>(); break; }
    case 27: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardSuika1Inf> pool(&memory);card=pool.new_object<AbilityCardSuika1Inf>(); break; }
    case 28: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardSuika2Inf> pool(&memory);card=pool.new_object<AbilityCardSuika2Inf>(); break; }
    case 29: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardBiten1Inf> pool(&memory);card=pool.new_object<AbilityCardBiten1Inf>(); break; }
    case 30: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardBiten2Inf> pool(&memory);card=pool.new_object<AbilityCardBiten2Inf>(); break; }
    case 31: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardEnoko1Inf> pool(&memory);card=pool.new_object<AbilityCardEnoko1Inf>(); break; }
    case 32: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardEnoko2Inf> pool(&memory);card=pool.new_object<AbilityCardEnoko2Inf>(); break; }
    case 33: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardChiyari1Inf> pool(&memory);card=pool.new_object<AbilityCardChiyari1Inf>(); break; }
    case 34: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardChiyari2Inf> pool(&memory);card=pool.new_object<AbilityCardChiyari2Inf>(); break; }
    case 35: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardHisami1Inf> pool(&memory);card=pool.new_object<AbilityCardHisami1Inf>(); break; }
    case 36: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardHisami2Inf> pool(&memory);card=pool.new_object<AbilityCardHisami2Inf>(); break; }
    case 37: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardZanmu1Inf> pool(&memory);card=pool.new_object<AbilityCardZanmu1Inf>(); break; }
    case 38: { debug_memory_resource memory;std::pmr::polymorphic_allocator<AbilityCardZanmu2Inf> pool(&memory);card=pool.new_object<AbilityCardZanmu2Inf>(); break; }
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
    if(card->id!=39)++by_award_level[card_award_level];
    ++by_card_id[id];
    root.support_4098b0(&card->link);
    if(card->flags&8)++triggered_count;else if(card->flags&0x40)++option_count;else ++ordinary_count;
    card->record=card_record_for(card->id);
    if(card->flags&8){selected_card=card;refresh_selected();}
    return ++list_count;
}

void LifeHud::refresh(){
    int index=0;
    for(;index<(owner->profile->lives=bounds::clamp(owner->profile->lives,0,10));++index){
        animation->support_4cb7a0(icons[index],20);animation->support_4cb7a0(icons[index],2);
    }
    auto* reserve=drop_sides[side].reserve;
    if(reserve && reserve->state==1 && index<7)animation->support_4cb7a0(icons[index++],7);
    if((owner->profile->pieces=bounds::clamp(owner->profile->pieces,0,10))>0 && index<7){
        animation->support_4cb7a0(icons[index],2);
        animation->support_4cb7a0(icons[index++],17+(owner->profile->pieces=bounds::clamp(owner->profile->pieces,0,10)));
    }
    for(;index<7;++index)animation->support_4cb7a0(icons[index],3);
}
void Profile::change_lives(int amount,int notify) {
    lives+=amount;
    if(lives>=lives_cap())pieces=0;
    if(lives>lives_cap())lives=lives_cap();else if(notify)notice.enqueue(46,0);
    if(scene)scene->life_huds[life_side].refresh();
}

inline void Object::hide_tree(){visible=0;auto *node=&relations[1];while((node=node->edges.next)!=nullptr)node->object->hide_tree();}
inline void Object::show_tree(){visible=1;auto *node=&relations[1];while((node=node->edges.next)!=nullptr)node->object->show_tree();}
void DropWatch::refresh_selected(){
    auto *card=selected_card;
    int index;
    if(!card){
        auto *scene=animation;auto& icon=main_icon;
        if(auto *object=scene->lookup(icon))object->hide_tree();        for(int slot=0;slot<64;++slot){auto &icon=nearby_icons[slot];if(auto *object=scene->lookup(icon))object->hide_tree();nearby_cards[slot]=nullptr;}
        return;
    }
    {auto& icon=main_icon;const auto *record=card->record;
        if(auto *object=animation->lookup(icon))object->show_tree();
        if(auto *front=icon.support_4caed0(5,0))front->support_4cb280(record->second_image);
        if(auto *back=icon.support_4caed0(4,0))back->support_4cb280(record->second_image);
    }
    for(index=0;index<64;++index){
        card=support_4dd3f0(card,0);
        if(!card || card==selected_card){for(;index<64;++index){auto &icon=nearby_icons[index];if(auto *object=animation->lookup(icon))object->hide_tree();nearby_cards[index]=nullptr;}return;}
        nearby_cards[index]=card;
        auto &icon=nearby_icons[index];
        if(auto *object=animation->lookup(icon))object->show_tree();
        const auto *record=card->record;
        if(auto *front=icon.support_4caed0(5,0))front->support_4cb280(record->second_image);
        if(auto *back=icon.support_4caed0(4,0))back->support_4cb280(record->second_image);
    }
}

int DropWatch::select_previous(int input){
    auto* next=support_4dd3f0(selected_card,0);
    if(next){
        selected_card=next;
        refresh_selected();
        return 1;
    }
    return 0;
}

void Manager::retire_card_bank(Bank*bank){if(!bank)return;auto mark=[bank](Link* head){for (Link* next=nullptr,*node=head;node;node=next) {
            next=node->edges.next;auto*obj=node->object;
            if(obj->file==bank->number || obj->other_file==bank->number)obj->state=1;
        }}; for(int side=0;side<2;++side){mark(sets[side].first.head);mark(sets[side].second.head);}}
void DropWatch::finish_card_stage(){
    triggered_count=0;option_count=0;ordinary_count=0;
    for(int n=0;n<16;++n)by_award_level[n]=0;
    for(int i=0;i<39;++i)by_card_id[i]=0;
    for(DropObserver *next,*node=root.edges.next;node;node=next){
        auto *card=node->object;next=node->edges.next;
        if((card->flags&1u)==0){
            card->link.detach();
            card->~AbilityCardInf();return_storage(card);--list_count;
        }else{
            card->drop_visual_flag();
            if(card->id==39)continue;
            ++by_card_id[card->id];
            if(card->flags&8)++triggered_count;else if(card->flags&0x40)++option_count;else ++ordinary_count;
            ++by_award_level[0];
        }
    }
    auto *scene=animation;
    scene->retire_card_bank(scene->resources[58]);
    scene->retire_card_bank(scene->resources[59]);
    selected_card=nullptr;
    if(auto* first=support_4dd3f0(nullptr,0)){
        selected_card=first;refresh_selected();
    }
    for(int n=0;n<256;++n)round_history[n].v=0;
}

void DropWatch::retire_stage_banks(){
    auto* scene=animation;
    scene->retire_card_bank(scene->resources[58]);scene->retire_card_bank(scene->resources[59]);
}
int DropWatch::reset_card_visuals(){
    card_rate=1.0f;
    for(auto* node=root.edges.next;node;node=node->edges.next)node->object->reset_visual();
    return 0;
}
void DropWatch::retire_card_icons(){
    main_icon.support_4cb3d0();main_icon.v=0;
    auto* scene=animation;
    auto retire=[scene](Handle& icon){if(auto* object=scene->lookup(icon)){object->state=1;for(Link *child=object->relations[1].edges.next;child;child=child->edges.next)scene->support_4cb710(child->object);}icon.v=0;};
    for(int i=0;i<64;++i)retire(nearby_icons[i]);
    for(int i=0;i<256;++i)retire(round_history[i]);
    scene->retire_card_bank(scene->resources[58]);scene->retire_card_bank(scene->resources[59]);scene->retire_card_bank(scene->resources[60]);
}

inline int DropWatch::update_secondary_cards(){
    for(auto* node=root.edges.next;node;node=node->edges.next)node->object->on19();
    return 1;
}
inline int DropWatch::tick_card_hud(){
    if(!pause_state || !pause_state->control || !(pause_state->control->flags&2))return 1;
    if(!hud_enabled || ((pause_state->flags>>7)&1))return 1;
    for(auto* node=root.edges.next;node;node=node->edges.next)node->object->on12();
    if(!animation->lookup(main_icon))main_icon.v=0;
    if(!icons_faded){
        auto* player=context->player;
        if(player && player->position.y > 448.f-80.f && double(player->position.x)< -96.0){
            for(int i=0;i<list_count;++i)animation->support_4cb7a0(round_history[i],5);
            icons_faded=1;
        }
    }else {
        auto* player=context->player;
        if(player && (player->position.y < 448.f-96.f || player->position.x > -80.f)){
        for(int i=0;i<list_count;++i)animation->support_4cb7a0(round_history[i],4);
        icons_faded=0;
        }
    }
    hud_clock++;return 1;
}
extern "C" __declspec(dllexport) int update_secondary_cards_callback(DropWatch *owner){return owner->update_secondary_cards();}
extern "C" __declspec(dllexport) int tick_card_hud_callback(DropWatch *owner){
    if(!pause_state || !pause_state->control || !(pause_state->control->flags&2))return 1;
    if(!owner->hud_enabled || ((pause_state->flags>>7)&1))return 1;
    for(auto* node=owner->root.edges.next;node;node=node->edges.next)node->object->on12();
    if(!animation->lookup(owner->main_icon))owner->main_icon.v=0;
    if(!owner->icons_faded){
        auto* player=owner->context->player;
        if(player && player->position.y > 448.f-80.f && double(player->position.x)< -96.0){
            for(int i=0;i<owner->list_count;++i)animation->support_4cb7a0(owner->round_history[i],5);
            owner->icons_faded=1;
        }
    }else {
        auto* player=owner->context->player;
        if(player && (player->position.y < 448.f-96.f || player->position.x > -80.f)){
        for(int i=0;i<owner->list_count;++i)animation->support_4cb7a0(owner->round_history[i],4);
        owner->icons_faded=0;
        }
    }
    owner->hud_clock++;return 1;
}
extern "C" __declspec(dllexport) CardRecord *__fastcall card_record_named(const char* name){
     for(int i=0;i<39;++i){
         if(std::strcmp(card_records[i].key,name)==0)return &card_records[i];
     }
     return &card_records[39];
 }
 
extern "C" __declspec(dllexport) void __fastcall card_categories(unsigned char *first,unsigned char *second){
    for(int id=0;id<40;++id){
        first[id]=find_card_id(id)->category==1;
        second[id]=find_card_id(id)->category==2;
    }
}

static inline void retire_hud_icon(Handle& icon,Manager *pool){
    if(auto* object=pool->lookup(icon)){
        object->state=1;
        for(auto* child=object->relations[1].edges.next;child;child=child->edges.next)
            pool->support_4cb710(child->object);
    }
    icon.v=0;
}
void DropWatch::refill_card_strip(int quiet) {
    auto *pool=animation;
    for(auto &icon:round_history)retire_hud_icon(icon,pool);
    if(!pause_state)return;
    float x=!side?32.0f:656.0f;
    float step=56.0f/float(list_count+1);
    x-=8.0f;
    Vec pos={x,0.f,0.f};
    int index=0,active=0;
    for(auto *n=root.edges.next;n;n=n->edges.next,++index){
        auto *card=n->object;
        const CardRecord* rec=card->record;
        pos.x+=step;
        Handle handle;
        card_bank->support_4cb960(&handle,card_bank->number,6,&pos,0.f,-1,4,nullptr);
        Manager *current=animation;
        round_history[index]=handle;
        Object* graphic=current->lookup(handle);
        if(!graphic){round_history[index].v=0;graphic=&animation->fallback;}
        graphic->advance();
        round_history[index].support_4caed0(7,0)->support_4cb280(rec->second_image);
        card->on18(round_history[index].v);
        if(!quiet)animation->support_4cb830(round_history[index],4);
        if(card->flags&8){
            active_icons[active]=round_history[0];
            active_cards[active++]=card;
        }
    }
}
static inline Handle acquire_hud_icon(Bank* src) {
    Handle fresh;src->support_4cb960(&fresh,src->number,0,nullptr,0.f,-1,0,nullptr);return fresh;
}
static inline Object *resolve_hud_icon(Handle& h,Manager* owner){
    Object *result=owner->lookup(h);if(!result)h.v=0;return result;
}
void DropWatch::open_card_round(){
    auto* pool=animation;
    primary_callback->flags|=2;
    secondary_callback->flags|=2;
    for(int i=0;i<64;++i){
        auto &h=nearby_icons[i];
        retire_hud_icon(h,pool);
        Handle created=acquire_hud_icon(card_bank);
        pool=animation;h=created;
        resolve_hud_icon(h,pool)->world.x=float(i)*24.f+48.f;
        auto *obj=resolve_hud_icon(h,pool);obj->stretch={.4f,.4f};obj->size_dirty=1;
    }
    auto &selected=main_icon;retire_hud_icon(selected,pool);
    selected=acquire_hud_icon(card_bank);
    for(auto *node=root.edges.next;node;){
        auto* next=node->edges.next;
        auto* card=node->object;
        if(card->id==39){
            if(card){card->~AbilityCardInf();return_storage(card);}
            --list_count;--ordinary_count;
        }
        node=next;
    }
    refresh_selected();
    refill_card_strip(1);
}

int DropWatch::apply_passive_cards() {
    int status=0;
    for(auto* node=root.edges.next;node;node=node->edges.next)
        status |= node->object->on8();
    return status;
}

extern "C" { __declspec(dllexport) int round_classification; __declspec(dllexport) unsigned round_modes; }
struct RoundPilot : BombPilot {
    u8 to_progress[0x2264-0x223c];int progress;u8 to_scale[4];float scale_x,scale_y;
    u8 to_channels[0x22e4-0x2274];int channels[5];
    u8 to_side[0x14c40-0x22f8];int side; DropSide *owner;
    __declspec(dllexport) void refresh_equipment(int);
    __declspec(noinline) void restart_option_movement(int);
    __declspec(dllexport) void set_option_dormancy();
    __declspec(dllexport) void restore_round_parameters();
};
static_assert(__builtin_offsetof(RoundPilot,channels)==0x22e4 && __builtin_offsetof(RoundPilot,owner)==0x14c44 && __builtin_offsetof(RoundPilot,history)==0x212c && __builtin_offsetof(RoundPilot,movement_fixed)==0x20e4 && __builtin_offsetof(RoundPilot,config)==0x2238);
void RoundPilot::restore_round_parameters() {
    action_flags&=~4u;
    round_scale=1.f;progress=0;scale_x=1.f;scale_y=1.f;
    for(auto &past:history)past=fixed_position;
    history_depth=8;
    for(int i=0;i<4;++i)movement_fixed[i]=int(config->movement[i]*128.f);
    collection_ranges[0]=5.f;collection_ranges[1]=30.f;collection_ranges[2]=collection_ranges[3]=70.f;
    pickup_limit=128.f;attract_speed=3.f;release_speed=3.f;
    response[0][0]=response[0][1]=3.f/2.f;
    response[0][2]=10.f/2.f;
    response[1][0]=response[1][1]=3.f/2.f;
    response[1][2]=10.f/2.f;
    history_depth=8;
    for(int i=0;i<5;++i)channels[i]=i;
    for(auto* node=owner->watch->root.edges.next;node;node=node->edges.next)
        node->object->on8();
    round_classification=bounds::clamp(round_classification,0,3);
    if(!round_classification && !(round_modes&1) && side==1){
        display.hide_tree();
        state=6;
        set_option_dormancy();
    }
}

void RoundPilot::set_option_dormancy() {
    action_flags |= 2;
    for(auto& op:foreground){
        animation->support_4cb830(op.picture,3);
        animation->support_4cb830(op.secondary_picture,3);
    }
    for(auto& op:options){
        animation->support_4cb830(op.picture,3);
        animation->support_4cb830(op.secondary_picture,3);
    }
    retire_age=0;
}

static_assert(__builtin_offsetof(CardSlot,orbit_angle)==0xd4);
void CardSlot::orbit_owner() {
    auto *player=static_cast<BombPilot*>(context->player);
    Vec offset{};
    ring_polar(&offset,orbit_angle.value,player->focused?24.f:40.f);
    point={int(unsigned(player->fixed_position.x)-unsigned(int(offset.x*-128.f))),
           int(unsigned(player->fixed_position.y)-unsigned(int(offset.y*-128.f)))};
    Angle next_phase(orbit_angle.added(pi/60.f).value);
    orbit_angle.assign(next_phase.value);
    constexpr int edge=160*128;
    if(point.x < -edge) { flags|=1;horizontal_rate=1;point.x+=2*edge; }
    else if(point.x > edge) { point.x-=2*edge;horizontal_rate=1;flags|=1; }
    else { if(flags&1) horizontal_rate=1;flags&=~1u; }
}

static_assert(__builtin_offsetof(RoundPilot,equipped_power)==0x6fc && __builtin_offsetof(RegionConfig,loose)==0x50 && __builtin_offsetof(RegionConfig,focused)==0xa0 && __builtin_offsetof(RegionConfig,groups)==0xf0);
void RoundPilot::restart_option_movement(int) {
    for(auto& op:foreground)op.horizontal_rate=1;
    for(auto& op:options)op.horizontal_rate=1;
}
static void replace_option_visual(Handle& image,Bank* bank,int script,int layer,int opts){
    retire_hud_icon(image,animation);
    Handle h;
    bank->support_4cb960(&h,bank->number,script,nullptr,0.f,layer,opts,nullptr);
    image=h;
    if(auto* obj=animation->lookup(h)) obj->world.y=-999.f;
    else image.v=0;
}
static CardPoint fixed_pair(const Pair& xy){return {int(xy.x*128.f),int(xy.y*128.f)};}
void RoundPilot::refresh_equipment(int) {
    animation->pool=side;
    auto *profile=owner->profile;
    profile->support_42fc70();
    int level=profile->support_42fc70();
    int current=profile->power=bounds::clamp(profile->power,0,400);
    int maximum=profile->reserved_power=bounds::clamp(profile->reserved_power,400,400);
    if(current>=maximum){
        for(int i=0;i<level;++i)
            replace_option_visual(foreground[i].secondary_picture,owner->player->bank,config->full_power_script,-1,2);
    }else for(auto& op:foreground){
        animation->support_4cb830(op.secondary_picture,1);op.secondary_picture.v=0;
    }
    auto* pilot=static_cast<RoundPilot*>(owner->player);
    if(pilot->equipped_power!=level) {
        for(int i=0;i<level;++i){
            auto& op=foreground[i];const int j=level*(level-1)/2+i;
            op.card=i;
            op.offsets[0]=fixed_pair(pilot->config->loose[j]);op.offsets[1]=fixed_pair(pilot->config->focused[j]);
            const auto& offset=op.offsets[pilot->focused!=0];
            op.point={int(unsigned(pilot->fixed_position.x)+unsigned(offset.x)),int(unsigned(pilot->fixed_position.y)+unsigned(offset.y))};
            op.displayed=op.point;
            replace_option_visual(op.picture,owner->player->bank,config->primary_script,14,0);
            op.flags&=~2u;op.unknown108=0;op.vertical_rate=0;op.state=2;
            switch(profile->character=bounds::clamp(profile->character,0,19)){
            case 3:op.horizontal_rate=10;op.vertical_rate=10;op.motion=&CardSlot::track_focus;break;
            case 6:op.motion=&CardSlot::orbit_owner;op.orbit_angle.assign(float(i)*pi);break;
            case 13:op.motion=&CardSlot::track_trail;break;
            case 17:op.motion=&CardSlot::follow_enemy;break;
            }
        }
        for(int i=level;i<10;++i){auto& op=foreground[i];op.state=0;op.unknown108=0;animation->support_4cb830(op.picture,1);}
        equipped_power=level;
        pilot->restart_option_movement(0);
    }
    for(auto& op:options){op.flags&=~2u;op.state=0;op.unknown108=0;}
    for(auto* node=owner->watch->root.edges.next;node;node=node->edges.next)node->object->attach_visual();
}
