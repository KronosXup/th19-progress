
extern "C" const int prices_toutetsu[4] = {100, 90, 90, 80};
class EXToutetsuInf : public EXOwner {
public:
    EXToutetsuInf() {}
    FieldWidth radius;int phase=0;Handle effect_handle{};int group=10,boost=0;unsigned generated=0;int limit=100,secondary=0;
    int initialize(int n)override{ EXOwner::initialize(n);left_id=0;right_id=1;return 0;}
    int set_target(const Vec *p) override;int begin_spell()override;bool special()const override{return boost>0;}
    int generate(ExSpawnArgs *input)override; int retire_children()override;
    __declspec(dllexport) int advance_wave()override;
};
static_assert(sizeof(EXToutetsuInf)==0x120 && __builtin_offsetof(EXToutetsuInf,generated)==0x114);
int EXToutetsuInf::advance_wave(){
    while (consume_wave(context->role_meter, prices_toutetsu)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 128.f);
        params.destination.y = spread_y(rng1, 32.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    Manager *pool = animation;
    Vec &center = origin;
    center = context->player->position;
    if (Object *sprite = pool->lookup(effect_handle))
        sprite->world = center;
    if (age.current >= 0) {
        if (age.current < (boost + 1) * 20) {
            const float distance = radius.support_402c30();
            context->view->erase_at(&center, distance, 0, 99999, 0);
            context->lasers->support_530c60(&center, distance, 0, 1);
            unsigned id;
            unsigned key = *context->actors->create_circle(&id, &center, distance, 0.f, 1, 25);
            drop_sides[(key & 0xf0000) != 0].actors->lookup(key)->flags |= 0x10;
        }
        age++;
        if (age.current > (boost + 1) * 20) {
            Clock &timer = age;
            timer.assign(-1);
            boost = 0;
        }
    }
    support_50d640();
    return 0;
}

// The remote aura position and timer are read by both of Orin's contact tests.
class AuraInf {
public:
    Clock age;
    Motion movement;
    Handle main_picture{};int player_side=0;DropSide* context=drop_sides;
    AuraInf(){clear_bytes(&age,0,sizeof(age));age.assign(0);movement.reset();}
    virtual ~AuraInf(){}
    virtual int bind(int which){age.assign(0);main_picture.v=0;player_side=which;context=&drop_sides[which];return 0;}
    virtual int activate(){return 0;}
    virtual int update(){return 0;}
    virtual int update_auxiliary(){return 0;}
    virtual int on_slot5(){return 0;}
    virtual int stop(){return 0;}
    virtual int point_contact(const Vec*,float){return 0;}
    virtual int box_contact(const Vec*,float,float,float){return 0;}
    virtual bool persists() const {return false;}
    virtual int clear_picture(){ main_picture.support_4cb3d0();return 0; }
};
static_assert(sizeof(AuraInf)==0x6c);
struct RemoteAura : AuraInf {
    FloatLine scale;float base_radius;
};
struct CircleFieldAura : RemoteAura {
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        float dy=movement.pos.y-p->y, dx=movement.pos.x-p->x;
        float reach=base_radius+r;
        return dx*dx+dy*dy<=reach*reach;
    }
};

class AuraPL16Inf : public CircleFieldAura {
 public:
 AuraPL16Inf(){clear_bytes(&scale,0,sizeof(scale));base_radius=0.f;}
 int activate() override;int update() override;
 int box_contact(const Vec*,float,float,float) override;
 int stop() override { main_picture.support_4cb3d0();return 0; }
};
static_assert(sizeof(AuraPL16Inf)==0xa0);
extern "C" __declspec(dllexport) AuraInf* place_pl16_aura(void*storage,int side){auto*r=::new(storage) AuraPL16Inf();r->bind(side);return r;}
class AuraReimuInf : public AuraInf {
public:
    FloatLine scale;float base_radius=0.f;
    AuraReimuInf(){clear_bytes(&scale,0,sizeof(scale));}
    int activate() override;
    int update() override;
    int stop() override {main_picture.support_4cb3d0();return 0;}
    __declspec(dllexport) int box_contact(const Vec*,float,float,float) override;
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        float dy=p->y-movement.pos.y, dx=p->x-movement.pos.x;
        return dx*dx+dy*dy<base_radius*base_radius+r*r;
    }
};
class AuraNazrinInf : public AuraInf {
public:
    FloatLine scale;float base_radius=0.f;
    AuraNazrinInf(){clear_bytes(&scale,0,sizeof(scale));}
    int activate() override;
    int update() override;
    int stop() override {main_picture.support_4cb3d0();return 0;}
    __declspec(dllexport) int box_contact(const Vec*,float,float,float) override;
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        const float y=movement.pos.y,x=movement.pos.x,extent=base_radius;float dy=y-p->y,dx=x-p->x;float reach=extent+r;return dx*dx+dy*dy<=reach*reach;
    }
};

class AuraOrinInf : public AuraInf {
public:
 FloatLine scale;float base_radius=0.f;
 int remaining=0;FloatLine pulse;Handle satellite{};float current_radius=0.f;Vec center{};
 unsigned char extra[0x124-0xe8];
 AuraOrinInf(){clear_bytes(&scale,0,sizeof(scale));clear_bytes(&pulse,0,sizeof(pulse));}
 int activate() override;
 int update() override;
 int update_auxiliary() override;
 int stop() override {main_picture.support_4cb3d0();return 0;}
 int point_contact(const Vec*,float) override;
 int box_contact(const Vec*,float,float,float) override;
 bool persists()const override {return remaining>0;}
 int clear_picture()override { main_picture.support_4cb3d0();satellite.support_4cb3d0();return 0; }
};
static_assert(sizeof(AuraOrinInf)==0x124 && __builtin_offsetof(AuraOrinInf,remaining)==0xa0 && __builtin_offsetof(AuraOrinInf,satellite)==0xd4);
extern "C" __declspec(dllexport) AuraInf* place_orin_aura(void*storage,int which){auto *r=::new(storage) AuraOrinInf();r->bind(which);return r;}

class AuraYachieInf : public AuraInf {
public:
 FloatLine scale;float base_radius=0.f;unsigned field_state=0;Angle lean{0.f};
 AuraYachieInf(){clear_bytes(&scale,0,sizeof(scale));}
 int activate() override;
 int update() override;int point_contact(const Vec*,float) override;
 int box_contact(const Vec*,float,float,float) override;
 int stop() override {main_picture.support_4cb3d0();return 0;}
};
static_assert(sizeof(AuraYachieInf)==0xa8 && __builtin_offsetof(AuraYachieInf,lean)==0xa4);
extern "C" __declspec(dllexport) AuraInf* place_yachie_aura(void*storage,int seat){auto *r=::new(storage) AuraYachieInf();r->bind(seat);return r;}

template<int Points> struct CompanionField {
 FloatLine scale;float radius;unsigned state;Angle direction;
 Handle satellites[2];Vec centers[Points];
 inline int clear(Handle &main){main.support_4cb3d0();satellites[0].support_4cb3d0();satellites[1].support_4cb3d0();return 0;}
};
static_assert(sizeof(CompanionField<2>)==0x5c);

class AuraMamizouInf:public AuraInf {
 public: CompanionField<3> field;
 AuraMamizouInf(){clear_bytes(&field,0,sizeof(field));}
 int activate() override;int update() override;int point_contact(const Vec*,float) override;int box_contact(const Vec*,float,float,float) override;int stop() override {return field.clear(main_picture);}
};
static_assert(sizeof(AuraMamizouInf)==212 && __builtin_offsetof(AuraMamizouInf,field.satellites)==0xa8);
extern "C" __declspec(dllexport) AuraInf* place_mamizou_aura(void*storage,int side){auto*r=::new(storage) AuraMamizouInf();r->bind(side);return r;}

class AuraPL15Inf:public AuraInf {
 public: CompanionField<2> field; 
 AuraPL15Inf(){clear_bytes(&field,0,sizeof(field));}
 int activate() override;int update() override;int point_contact(const Vec*,float) override;int box_contact(const Vec*,float,float,float) override;int stop() override {return field.clear(main_picture);}
};
static_assert(sizeof(AuraPL15Inf)==200 && __builtin_offsetof(AuraPL15Inf,field.satellites)==0xa8);
extern "C" __declspec(dllexport) AuraInf* place_pl15_aura(void*storage,int side){auto*r=::new(storage) AuraPL15Inf();r->bind(side);return r;}

extern "C" double __cdecl runtime_abs(double);
class AuraMarisaInf : public AuraInf {
public:
 FloatLine scale;float base_radius=0.f;
 AuraMarisaInf(){clear_bytes(&scale,0,sizeof(scale));}
 int activate() override;int update() override;
 int point_contact(const Vec*,float) override;int box_contact(const Vec*,float,float,float) override;
 int stop() override {main_picture.support_4cb3d0();return 0;}
};
static_assert(sizeof(AuraMarisaInf)==0xa0);
extern "C" __declspec(dllexport) AuraInf* place_marisa_aura(void*storage,int side){auto*r=::new(storage) AuraMarisaInf();r->bind(side);return r;}
inline float absolute_value(float value) { return value<0.f?-value:value; }
bool intersects_aura_circle(float x, float y, float w, float h, float heading, float px, float py,
                                   float r) {
    px -= x;
    py -= y;
    heading = -heading;
    const float sine = wave_sin(heading), cosine = wave_cos(heading);
    const float y0 = py, x0 = px;
    const float vertical = x0 * sine + y0 * cosine;
    const float horizontal = x0 * cosine - y0 * sine;
    Pair p{horizontal, vertical};
    if (absolute_value(p.x) <= w / 2 + r && absolute_value(p.y) <= h / 2) {
        return true;
    }
    if (absolute_value(p.x) <= w / 2 && absolute_value(p.y) <= h / 2 + r) {
        return true;
    }
    if (square(p.x - w / 2) + square(p.y - h / 2) < square(r)) {
        return true;
    }
    if (square(p.x + w / 2) + square(p.y - h / 2) < square(r)) {
        return true;
    }
    if (square(p.x - w / 2) + square(p.y + h / 2) < square(r)) {
        return true;
    }
    return square(p.x + w / 2) + square(p.y + h / 2) < square(r);
}

int AuraReimuInf::box_contact(const Vec* at,float heading,float height,float width){
    const float r=base_radius,y=movement.pos.y,x=movement.pos.x;
    const float py=at->y,px=at->x;
    return intersects_aura_circle(px,py,width,height,heading,x,y,r);
}
int AuraReimuInf::activate() {
    main_picture.support_4cb3d0();Handle next;auto* bank=context->player->bank;
    create_at_layer(bank,&next,bank->number,{15,-1});main_picture=next;
    scale.frames=20;scale.method=4;scale.first=1.f;
    scale.last=float(context->profile->read_bonus())*64.f/100.f;scale.time.assign(0);
    movement.pos=context->player->position;return 0;
}
int AuraNazrinInf::box_contact(const Vec* at,float heading,float height,float width){
    const float r=base_radius,y=movement.pos.y,x=movement.pos.x;
    const float py=at->y,px=at->x;
    return intersects_aura_circle(px,py,width,height,heading,x,y,r);
}
static inline void prepare_charge(FloatLine &ramp,int frames,int curve){ramp.frames=frames;ramp.method=curve;ramp.first=1.f;}
int AuraNazrinInf::activate() {
    main_picture.support_4cb3d0();Handle next;auto* bank=context->player->bank;
    create_at_layer(bank,&next,bank->number,{10,-1});main_picture=next;
    prepare_charge(scale,30,6);
    const int strength=context->profile->read_bonus();scale.last=float(strength)*32.f/100.f;reset_clock(scale.time);
    movement.pos=context->player->position;reset_clock(age);return 0;
}
int AuraReimuInf::update(){
    const float size=scale.support_402c30();
    if(auto *sprite=animation->lookup(main_picture)){sprite->stretch.x=size;sprite->stretch.y=size;}
    movement.pos=context->player->position;
    if(auto *sprite=animation->lookup(main_picture))sprite->world=movement.pos;
    base_radius=size;age++;return 0;
}
static_assert(sizeof(AuraReimuInf)==0xa0);
extern "C" __declspec(dllexport) AuraInf *create_reimu_aura(int side) {
    debug_memory_resource resource;
    void *slot=resource.allocate(sizeof(AuraReimuInf),alignof(AuraReimuInf));
    AuraInf *result=::new(slot) AuraReimuInf();result->bind(side);return result;
}
extern "C" __declspec(dllexport) AuraInf *place_reimu_aura(void *slot,int side) {
    AuraInf *result=::new(slot) AuraReimuInf();result->bind(side);return result;
}
inline Pair ellipse_rotate(float x, float y, float angle) {
    float sn = wave_sin(angle), cs = wave_cos(angle);
    return {x * cs - y * sn, y * cs + x * sn};
}
inline void ellipse_polar(Pair *dst, float angle, float a, float b) {
    dst->x = float(runtime_cos(double(angle)) * double(a));
    dst->y = float(runtime_sin(double(angle)) * double(b));
}
inline bool ellipse_contains(float x, float y, float cx, float cy, float a, float b, float angle) {
    Pair p = ellipse_rotate(x - cx, y - cy, -angle);
    return p.y * p.y / (b * b) + p.x * p.x / (a * a) <= 1.f;
}
__declspec(noinline) bool overlaps_ellipse(float px, float py, float r, float x, float y, float a, float b,
                                   float angle) {
    float larger = a > b ? a : b, smaller = b > a ? a : b;
    if (r < smaller && ellipse_contains(px, py, x, y, a - r, b - r, angle))
        return true;
    Pair p = ellipse_rotate(px - x, py - y, -angle);
    const float dx = p.x, dy = p.y;
    if (r > larger && (r - larger) * (r - larger) >= dx * dx + dy * dy)
        return true;
    if (r < 1.f || larger < 1.f)
        return false;
    Pair sample{};
    float theta = -pi;
    if (r > larger) {
        int count = int(a + b) / 4;
        if (count < 8)
            count = 8;
        for (int i = 0; i < count; i++) {
            ellipse_polar(&sample, theta, a, b);
            theta += pi * 2.f / float(count);
            float xx = dx - sample.x, yy = dy - sample.y;
            if (r * r >= xx * xx + yy * yy)
                return true;
        }
    } else {
        int count = int(r / 4.f);
        if (count < 8)
            count = 8;
        for (int i = 0; i < count; i++) {
            ellipse_polar(&sample, theta, r, r);
            theta += pi * 2.f / float(count);
            if (ellipse_contains(dx + sample.x, dy + sample.y, 0.f, 0.f, a, b, 0.f))
                return true;
        }
    }
    return false;
}

struct EllipseFieldAura : RemoteAura {
    u8 to_axes[0xcc-sizeof(RemoteAura)];
    float minor_axis,major_axis;
};
struct AunFieldAura : EllipseFieldAura {
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        return overlaps_ellipse(p->x,p->y,r,movement.pos.x,movement.pos.y,major_axis,minor_axis,-pi/2.f);
    }
};
struct SakiFieldAura : EllipseFieldAura {
    float angle_phase,heading;
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        return overlaps_ellipse(p->x,p->y,r,movement.pos.x,movement.pos.y,major_axis,minor_axis,heading);
    }
};
static_assert(__builtin_offsetof(EllipseFieldAura,minor_axis)==0xcc && __builtin_offsetof(SakiFieldAura,heading)==0xd8);


class AuraToutetsuInf : public AuraInf {
 public: FloatLine growth;float radius=0.f;unsigned state=0;Angle bearing{0.f};
 AuraToutetsuInf(){clear_bytes(&growth,0,sizeof(growth));}
 int activate() override;int update() override;int stop() override{main_picture.support_4cb3d0();return 0;}
 int point_contact(const Vec*,float) override;
 int box_contact(const Vec*,float,float,float) override;
};
static_assert(sizeof(AuraToutetsuInf)==0xa8 && __builtin_offsetof(AuraToutetsuInf,bearing)==0xa4);
extern "C" __declspec(dllexport) AuraInf* place_toutetsu_aura(void*p,int side){auto*x=::new(p)AuraToutetsuInf();x->bind(side);return x;}
class AuraTsukasaInf : public AuraInf {
 public: FloatLine growth;float radius=0.f;unsigned state=0;Angle bearing{0.f};
 inline void apply_heading(Manager& graphics, float theta, float scale){movement.heading.value=theta;graphics.set_size(main_picture,scale);}
 inline void publish_position(float reach,Manager& graphics){radius=reach;graphics.move_sprite(main_picture,movement.pos);graphics.rotate_sprite(main_picture,movement.heading.value);}
 AuraTsukasaInf(){clear_bytes(&growth,0,sizeof(growth));}
 int activate() override;int update() override;int stop() override{main_picture.support_4cb3d0();return 0;}
 int point_contact(const Vec*,float) override;
 int box_contact(const Vec*,float,float,float) override;
};
static_assert(sizeof(AuraTsukasaInf)==0xa8 && __builtin_offsetof(AuraTsukasaInf,bearing)==0xa4);
extern "C" __declspec(dllexport) AuraInf* place_tsukasa_aura(void*p,int side){auto*x=::new(p)AuraTsukasaInf();x->bind(side);return x;}
struct RanFieldAura : RemoteAura {
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        if (intersects_aura_circle(movement.pos.x,movement.pos.y,base_radius,base_radius*7.f,0.f,p->x,p->y,r))return 1;
        return intersects_aura_circle(movement.pos.x,movement.pos.y,base_radius*7.f,base_radius,0.f,p->x,p->y,r);
    }
};
struct TsukasaFieldAura : RemoteAura {
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        return intersects_aura_circle(movement.pos.x,movement.pos.y,base_radius*4.f,base_radius,movement.heading.value,p->x,p->y,r);
    }
};
struct OrinFieldAura : AuraOrinInf {
    __declspec(dllexport) bool persists() const override { return remaining>0; }
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        if (remaining) {
            float dx=p->x-center.x, dy=p->y-center.y;
            float radius=current_radius+r;
            if (dx*dx+dy*dy<=radius*radius)return -2;
        }
        return intersects_aura_circle(movement.pos.x,movement.pos.y,base_radius*2.f,base_radius,0.f,p->x,p->y,r);
    }
};

inline bool circle_zone(const Vec &center,const Vec &point,float extent,float radius) {
    const float dy=center.y-point.y, dx=center.x-point.x;
    const float reach=extent+radius;
    return dx*dx+dy*dy <= reach*reach;
}
template<int CounterCount> struct TwinOrbField : RemoteAura {
    unsigned counters[CounterCount];
    Handle left,right;
    Vec first,second;
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        return circle_zone(movement.pos,*p,base_radius,r) ||
               circle_zone(first,*p,base_radius,r) ||
               circle_zone(second,*p,base_radius,r);
    }
};
struct MamizouFieldAura : TwinOrbField<2> {
    Vec third;
    __declspec(dllexport) int point_contact(const Vec *p,float r) override {
        return circle_zone(*p,first,r,base_radius) ||
               circle_zone(*p,second,r,base_radius) ||
               circle_zone(*p,third,r,base_radius);
    }
};
using SuikaFieldAura = TwinOrbField<1>;
using PL15FieldAura = TwinOrbField<2>;
template struct TwinOrbField<1>;
template struct TwinOrbField<2>;
static_assert(sizeof(RemoteAura)==0xa0);
static_assert(__builtin_offsetof(SuikaFieldAura,first)==0xac && __builtin_offsetof(PL15FieldAura,first)==0xb0 &&
              __builtin_offsetof(MamizouFieldAura,third)==0xc8);
inline bool AlertSource::enabled() const {
    return phases[0].current>0 || (aura && aura->persists());
}
int AlertSource::point_contact(const Vec *p,float r) const {
    return enabled()?aura->point_contact(p,r):0;
}
static_assert(__builtin_offsetof(RemoteAura,movement)==0x18 && __builtin_offsetof(RemoteAura,base_radius)==0x9c);
static_assert(__builtin_offsetof(AlertSource, phases)+__builtin_offsetof(Clock,current) == 0x18 && sizeof(AlertSource)==0xd0 && __builtin_offsetof(AlertSource,side)==0xc8 &&
              __builtin_offsetof(AlertSource, aura) == 0x8c &&
              __builtin_offsetof(AuraOrinInf, satellite) == 0xd4 &&
              __builtin_offsetof(AuraOrinInf, center) == 0xdc);
int EXOrinInf::begin_spell() {
    notice.enqueue(30, int((side == 0 ? -100.f : 100.f) * 1000.f / 192.f));
    auto *aura = static_cast<AuraOrinInf *>(context->alert->aura);
    Bank *bank = aura->context->player->bank;
    Handle next;
    create_at_layer(bank, &next, bank->number, {12, -1});
    aura->satellite = next;
    FloatLine &line = aura->pulse;
    line.frames = 60;
    line.method = 4;
    line.first = 1.f;
    line.last = 500.f;
    line.current = 1.f;
    reset_clock(line.time);
    aura->center = aura->context->player->position;
    aura->remaining = 60;
    Clock &phase = alternate;
    phase.assign(1);
    return 0;
}

extern "C" const int prices_pl16[4] = {100, 90, 90, 80};
inline const float &field_scale() { return magnification; }
inline void project_point(Vec &dest, const Vec &source, int index) {
    float shift = index == 0 ? -296.f / 2.f - 8.f : 296.f / 2.f + 8.f;
    dest.x = source.x + 320.f + shift;
    dest.y = source.y + 16.f;
    dest.z = 0.f;
    dest.x *= field_scale();
    dest.y *= field_scale();
}
inline Vec between(const Vec &first, const Vec &second, float t) {
    Vec result = first;
    result += (second - first) * t;
    return result;
}
int EXPL16Inf::advance_wave() {
    while (consume_wave(context->role_meter, prices_pl16)) {
        ExSpawnArgs params;
        params.prepare_wave();
        params.side = side;
        params.source = context->role_meter->position;
        params.destination.x = spread_x(rng1, 150.f);
        params.destination.y = 448.f - spread_y(rng1, 260.f);
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if (age.current >= 0) {
        if (!boost) {
            if (age.current < 50)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 60) {
                Clock &timer = age;
                timer.assign(-1);
            }
        } else {
            const float t = float(age.current) / 60.f;
            Vec first, second;
            project_point(first, context->player->position, side);
            project_point(second, drop_sides[1 - side].player->position, 1 - side);
            Vec position;
            position = between(first, second, t);
            if (Object *sprite = animation->lookup(effect_handle))
                sprite->world = position;
            if (age.current < 50)
                static_cast<ShootingPlayer *>(context->player)
                    ->shots.support_54f990(age.current, age.current, group);
            age++;
            if (age.current > 60) {
                Clock &timer = age;
                timer.assign(-1);
                boost = 0;
            }
        }
    }
    support_50d640();
    return 0;
}

int EXToutetsuInf::set_target(const Vec *pos) {
    if (!boost && age.current<0) {
        effect_handle.support_4cb3d0();
        Handle result;
        Bank *bank=context->player->bank;
        create_at_layer(bank,&result,bank->number,{9,-1});
        effect_handle=result;
        start_attack_clock(age);
        origin=*pos;
        radius.frames=10;
        radius.method=4;
        radius.first=1.f;
        radius.last=64.f;
        radius.current=1.f;
        start(radius.time,0);
        notice.enqueue(44,int((side==0?-100.f:100.f)*1000.f/192.f));
    }
    return 0;
}

int EXToutetsuInf::begin_spell() {
    if (!boost) {
    boost=1;
    effect_handle.support_4cb3d0();
    Handle result;
    Bank *bank=context->player->bank;
    create_at_layer(bank,&result,bank->number,{10,-1});
    effect_handle=result;
    start_attack_clock(age);
    radius.frames=50;
    radius.method=0;
    radius.first=64.f;
    radius.last=260.f;
    radius.current=64.f;
    start(radius.time,0);
    notice.enqueue(45,int((side==0?-100.f:100.f)*1000.f/192.f));
    return 0;
    }
    return -1;
}

