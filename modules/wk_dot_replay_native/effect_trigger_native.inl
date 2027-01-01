#include <float.h>
#include <cstring>
#include "draw.h"
#include "notice_owner.h"
struct TriggerContext;
struct TriggerEnemyKey {
    unsigned id;
    TriggerEnemy *get() const {
        TriggerEnemy *result=nullptr;
        if(auto *gate=drop_sides[0].focus_gate)
            result=gate->lookupTriggerEnemy(id);
        if(!result)if(auto *gate=drop_sides[1].focus_gate)
            result=gate->lookupTriggerEnemy(id);
        return result;
    }
};
struct TriggerOwner {u8 before_key[0x54];TriggerEnemyKey key;};
struct TriggerContext {
    u8 prefix[8];TriggerOwner *owner;
    u8 before_panel[0x28-0xc];PanelOwner *panel;
};
struct TriggerCounter {
    int previous,current;float fraction;unsigned flags;
    void begin() {
        if(!(flags&1)) {
            previous=0;current=0;fraction=0.f;flags|=1;
        }
        previous=0;current=0;
    }
};
struct CardInf : TaskInf {
    Handle source,icons[3],highlight;
    int pending;
    TriggerCounter timer;
    char name[64];
    int index;unsigned flags;
    int score,limited,value,timingRecord;
    int state,lastState;
    double startedAt,elapsed;
    int encodedTiming;
    Vec position;
    u8 before_side[0xbc-0xb8];
    int side;
    TriggerContext *context;
    void f_4f6730();
    __declspec(dllexport) void encodeTiming(int,int);
    __declspec(dllexport) void settleTiming();
    void begin(int index,const char* title,int value,int unused);
};
static_assert(__builtin_offsetof(CardInf,source)==0x10 && __builtin_offsetof(CardInf,highlight)==0x20 &&
 __builtin_offsetof(CardInf,timer)==0x28 && __builtin_offsetof(CardInf,name)==0x38 &&
 __builtin_offsetof(CardInf,index)==0x78 && __builtin_offsetof(CardInf,flags)==0x7c &&
 __builtin_offsetof(CardInf,score)==0x80 && __builtin_offsetof(CardInf,state)==0x90 &&
 __builtin_offsetof(CardInf,startedAt)==0x98 && __builtin_offsetof(CardInf,encodedTiming)==0xa8 && __builtin_offsetof(CardInf,position)==0xac && __builtin_offsetof(CardInf,side)==0xbc &&
 __builtin_offsetof(CardInf,context)==0xc0);
static_assert(__builtin_offsetof(TriggerOwner,key)==0x54 && __builtin_offsetof(TriggerContext,panel)==0x28 &&
 __builtin_offsetof(Object,integers)+2*sizeof(int)==0x468);
struct TriggerBank {u8 prefix[0x360c];unsigned state;};
struct TriggerChoice {int index;unsigned pad0;int marker;unsigned pad1;int counter;};
extern "C" {TriggerBank *trigger_bank;TriggerChoice cfg_global;int level_index;}
TriggerEnemy *FocusGate::lookupTriggerEnemy(unsigned id) {
    if(id) {
        for(auto *node=enemies.first();node;node=enemies.advance())
            if(node->object->id==id){enemies.end();return node->object;}
        enemies.end();
    }
    return nullptr;
}
Object *Object::findTriggerChild(int id,int skip) {
    for(Link *n=&children();n;n=n->edges.next) {
        auto *o=n->object;
        if(!o||o==this)continue;
        if(o->script_id==id||id==-1) {
            if(!skip)return o;
            --skip;
        }
        if(o->children().edges.next)
            if(auto *found=o->findTriggerChild(id,skip))return found;
        if(script_id==-2&&!n->edges.next)return o;
    }
    return nullptr;
}
inline Object *Manager::resolveTrigger(Handle h) {
    // Keep the two invalid-slot exits separate from a failed list scan.
    Object *result;
    if (!h.v) {
        result = nullptr;
    } else {
        const u32 index = static_cast<unsigned short>(h.v);
        if (index == 0xffffu) {
            for (int g = 0; g < 2; ++g) {
                for (Link *p = sets[g].first.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
                for (Link *p = sets[g].second.head; p; p = p->edges.next) {
                    if (p->object->handle.v == h.v) {
                        return p->object;
                    }
                }
            }
            return nullptr;
        }
        if (!slots[index].occupied) {
            result = nullptr;
        } else {
            result = slots[index].handle.v == h.v ? &slots[index] : nullptr;
            return result;
        }
    }
    return result;
}

Object *Handle::findTriggerChild(int id,int skip) {
    Manager *m=animation;
    if(!m->lookup(*this)){v=0;return nullptr;}
    auto *o=m->resolveTrigger(*this);
    if(!o)v=0;
    return o->findTriggerChild(id,skip);
}
void CardInf::f_4f6730() {
    if(flags&1) {
        trigger_bank->state|=1;
        animation->support_4cb830(icons[0],1);
        animation->support_4cb830(icons[1],1);
        animation->support_4cb830(icons[2],1);
        flags&=~1u;
        source.dispose();
        auto &row=scene->rows[side];
        flags&=~0x20u;
        animation->support_4cb7a0(row.trigger_left,3);
        animation->support_4cb7a0(row.trigger_right,3);
        highlight.dispose();
        if(flags&0x80)notice.enqueue(69,0);
    }
}
void CardInf::begin(int which,const char *title,int points,int) {
    _fpreset();
    _control87(_PC_64,_MCW_PC);
    timer.begin();
    pending=-1;
    index=which;
    strcpy_s(name,sizeof(name),title);
    flags=(flags&~0x98u)|0x203u;
    auto &row=scene->rows[side];
    animation->support_4cb7a0(row.trigger_left,2);
    animation->support_4cb7a0(row.trigger_right,2);
    flags&=~0x60u;
    state=1;
    Handle h;
    auto *bank=secondary_resources->defaultBank;
    bank->support_4cb960(&h,bank->number,0,nullptr,0.f,-1,0,nullptr);
    icons[0]=h;
    bank=graphics.segmentBank;
    bank->support_4cb960(&h,bank->number,side+2,nullptr,0.f,-1,0,nullptr);
    icons[1]=h;
    Vec p((296.f/2.f+(side==0?16.f:328.f))*magnification,16.f*magnification,0.f);
    for(int i=0;i<2;++i)if(auto *o=animation->lookup(icons[i]))o->world=p;
    Manager *m=animation;
    auto *o=m->lookup(icons[1]);
    if(!o)icons[1].v=0;
    m->drawCaptionRight(o,0xffffff,0,0,0,title);
    notice.enqueue(33,0);
    bank=context->panel->effects;
    bank->support_4cb960(&h,bank->number,6,nullptr,0.f,-1,0,nullptr);
    highlight=h;
    if(context->owner->key.get())position=context->owner->key.get()->position;
    else position=Vec(0.f,0.f,0.f);
    if(auto *o=animation->lookup(highlight))o->world=position;
    highlight.findTriggerChild(4,0)->integers[2]=points;
    highlight.findTriggerChild(5,0)->integers[2]=points;
    value=points;
    static constexpr std::array<int,5> multipliers{500000,1000000,1500000,2000000,1000000};
    cfg_global.index=bounds::clamp(cfg_global.index,0,999);
    level_index=bounds::clamp(level_index,0,99999);
    score=multipliers[level_index]*cfg_global.index;
    limited=score;
    if(limited>=1000000000)limited=999999999;
    bank=context->panel->effects;
    bank->support_4cb960(&h,bank->number,13,nullptr,0.f,-1,0,nullptr);
    bank=drop_sides[side].focus_gate->effects;
    bank->support_4cb960(&h,bank->number,0,nullptr,0.f,-1,0,nullptr);
    source=h;
}
