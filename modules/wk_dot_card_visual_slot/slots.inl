struct FixedPoint {int x,y; inline FixedPoint operator+(const FixedPoint& r)const{return {x+r.x,y+r.y};}};
struct CardVisual {
    int state;
    unsigned char unknown[0x70-4];
    FixedPoint current,previous,offsets[2];
    unsigned char after_positions[0xdc-0x90];
    Handle animation_id;
    unsigned char metadata[0xfc-0xe0];
    int card;
    unsigned char tail[0x114-0x100];
    int phase;
    unsigned char remaining[0x128-0x118];
};
struct CardSide {
    unsigned char prefix[0x698];
    FixedPoint position;
    unsigned char before_slots[0x1290-0x6a0];
    CardVisual slots[12];
    int player;
};
struct CardBank {
    unsigned char prefix[0x10];
    Bank *effects;
};
struct CardContext {
    int flags;
    CardSide *side;
    unsigned char unknown[0x20-8];
    CardBank *assets;
};
struct CardEffect {
    unsigned char prefix[8];
    int code;
    unsigned char unknown[0x1c-0xc];
    Handle picture;
    unsigned char tail[0x5c-0x20];
    CardContext *context;
    __declspec(dllexport) CardVisual *f_4dea70(int,int,int,int,int);
};
static_assert(sizeof(CardVisual)==0x128);
static_assert(__builtin_offsetof(CardSide,slots)==0x1290 && __builtin_offsetof(CardSide,player)==0x2070);
static_assert(__builtin_offsetof(CardEffect,context)==0x5c);
inline CardVisual* free_visual(CardSide* side){
    CardVisual* slot=side->slots;
    for(unsigned i=0;i<12;++i,++slot)if(slot->state==0)return slot;
    return nullptr;
}
CardVisual *CardEffect::f_4dea70(int,int a,int,int b,int script){
    CardVisual* slot=free_visual(context->side);
    if(slot){
                slot->state=2;
                slot->animation_id.dispose();
                slot->card=code;
                slot->offsets[0].y=int(unsigned(a)<<7);
                slot->offsets[0].x=0;
                slot->offsets[1].x=0;
                slot->offsets[1].y=int(unsigned(b)<<7);
                CardSide* side=context->side;
                FixedPoint point=side->position+slot->offsets[side->player!=0];
                slot->current=point;slot->previous=point;
                Handle id;
                context->assets->effects->support_4cb960(&id,context->assets->effects->number,script,nullptr,0.f,14,0,nullptr);
                picture=id;slot->animation_id=id;
                Object *sprite=animation->lookup(id);
                if(!sprite)slot->animation_id=Handle{};
                sprite->world.y=-999.f;
                slot->phase=0;
    }
    return slot;
}
