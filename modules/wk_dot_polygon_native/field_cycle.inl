
Object *Handle::support_4d0990() {
    Object *o=animation->lookup(*this);
    if (!o)v=0;
    return o;
}
void Object::support_40e160(int frames,int mode,const Vec *from,const Vec *to) {
    path.frames=frames;
    path.method=mode;
    path.first=*from;
    path.last=*to;
    path.current=*from;
    start(path.time);
}
int Handle::support_40e220() {
    Object *o=animation->lookup(*this);
    if (!o)v=0;
    return o!=nullptr;
}
void FieldShot::support_4f4ee0() {
    if (!state)return;
    link.detach();
    owner->view->available.prepend(&link);
    state=0;
    start(end);
    start(duration);
    start(phase[0]);
    start(phase[1]);
    start(phase[2]);
    flags&=~0x341u;
    count=0;
    marker=0;
    trail.support_4cb3d0();
}
int FieldShot::test_contact(int check_only) {
    int response=0, aura_response=0;
    image.contact_flag=0;
    image.pos=Vec::origin;
    if (!(flags&2) || !(hit_size.x>0.f))return response;
    born.assign(1);
    if (owner->alert->enabled() && state==1) {
        aura_response=owner->alert->point_contact(&position,hit_size.x);
        if (aura_response>0)born.support_40e260(.5f);
    }
    if (aura_response!=-1 || cooldown) {
        auto *player=static_cast<ShootingPlayer *>(owner->player);
        if (!(flags&0x40)) {
            if (!(flags&0x10))response=player->support_549bd0(&position,&hit_size,check_only);
            else response=player->support_549e00(&position,hit_size.x,check_only);
        } else {
            if (!(flags&0x10)) {
                const Pair scaled{hit_size.x*hit_scale,hit_size.y*hit_scale};
                response=player->support_549bd0(&position,&scaled,check_only);
            } else response=player->support_549e00(&position,hit_scale*hit_size.x,check_only);
        }
        if (!response && aura_response)response=2;
        if (response!=1 || cooldown) {
            if (!response) {
                phase[2]++;
                if (phase[2].current>=60 && !bonus) {
                    bonus=owner->view->doubled?2:1;
                    phase[0].set(0);
                }
            } else if (response==2) {
                if (bonus && phase[0].support_40e130(graze_interval)) {
                    static_cast<ShootingPlayer *>(owner->player)->support_549fb0(&position,style);
                    phase[0].set(0);
                    --bonus;
                }
                phase[0]++;
                phase[1]++;
                phase[2].set(0);
                if (phase[1].current<=1)animation->support_4cb830(trail,2);
                image.contact_flag=1;
                image.red2=255;
                image.alpha2=255;
                image.green2=static_cast<u8>(bounds::clamp((104-phase[1].current)*2,96,255));
                image.blue2=128;
                const float jitter_y=rng4.symmetric(1.f);
                image.pos=Vec(rng4.symmetric(1.f),jitter_y,0.f);
                return response;
            }
            if (phase[1].current) animation->support_4cb830(trail,3);
            phase[1].set(0);
            return response;
        }
    }
    state=3;
    image.support_403fa0(1);
    if (trail.support_40e220())animation->support_4cb830(trail,1);
    if (effect>=0) {
        Handle created;
        auto *bank=owner->view->items;
        bank->support_4cb960(&created,bank->number,effect,&position,0.f,-1,0,nullptr);
        auto *object=created.support_4d0990();
        if (mode==1)object->support_40b810();
        const Vec displacement=(velocity*game_speed.rate)*10.f;
        object->support_40e160(30,6,&Vec::origin,&displacement);
        if (mode==2) {
            static_cast<CreditQueue *>(owner->panel)->create_field_impact(position,style);
        }
    }
    return response;
}
inline float ActorPlayer::aim_from(const Vec &from) const {
    const float y=position.y-from.y, x=position.x-from.x;
    if (y==0.f && x==0.f)return pi/2.f;
    return direction_atan(y,x);
}
float pattern_direction(int side,float current,const Vec &from,float mode,float spread) {
    if (-999990.f>=spread)spread=pi;
    if (-999990.f>=mode)return current;
    if (mode>=999990.f && mode<1999990.f) {
        const Vec &target=drop_sides[side].player->position;
        const float y=target.y-from.y,x=target.x-from.x;
        if (y==0.f && x==0.f)return pi/2.f+spread;
        return direction_atan(y,x)+spread;
    }
    if (mode>=2999990.f && mode<3999990.f) {
        current=drop_sides[side].player->aim_from(from);
        return current+rng1.unit()*spread;
    }
    if (mode>=3999990.f && mode<4999990.f)return current+rng1.unit()*spread;
    if (mode>=4999990.f) {
        const Enemy *source=enemies(side)->keys[0].get();
        return direction_atan(source->position.y-from.y,source->position.x-from.x);
    }
    return mode;
}
struct FieldVolley {
    unsigned kind_and_color[2];
    Vec origin;
    float direction,spacing,first_speed,last_speed,radial_offset;
    std::array<FieldDirective,24> commands;
    u8 to_columns[0x46c-0x28-24*sizeof(FieldDirective)];
    enum Pattern : short {
        AimedFan, FixedFan, AimedRing, FixedRing, AimedStagger, FixedStagger,
        RandomFan, RandomSpeedRing, RandomFanSpeed, AimedStack, FixedStack, Ellipse, SineSpeed
    };
    short columns,rows; Pattern mode;
    u8 to_flags[2];
    unsigned flags;
    int cue;
    int field_tag,first_command;
    u8 to_slow[1];
    bool scale_speed;
};
static_assert(__builtin_offsetof(FieldVolley,origin)==8 && __builtin_offsetof(FieldVolley,columns)==0x46c &&
              __builtin_offsetof(FieldVolley,flags)==0x474 && __builtin_offsetof(FieldVolley,scale_speed)==0x485);
extern "C" const int field_spaced_impacts[8]={6,10,14,18,22,26,30,36};
void FieldShot::set_appearance(int type,int color) {
    kind=short(type);
    theme=short(color);
    hit_size.x=hit_size.y=trajectory_set[type].radius;
    layer=trajectory_set[type].layer;
    image.support_404cf0();
    image.callback=1;
    image.actor_data=this;
    owner->view->items->support_4c19c0(&image,trajectory_set[type].animation);
    flags|=0x10;
    image.viewport=1;
    if (trajectory_set[type].trail) {
        Handle h;
        owner->view->items->support_4cb960(&h,trajectory_set[type].trail,trajectory_set[type].trail,&position,0.f,-1,0,nullptr);
        trail=h;
    }
    switch(trajectory_set[type].impact_family){
    case 0:effect=6+2*theme;break;
    case 1:effect=field_spaced_impacts[theme];break;
    case 2:effect=-1;flags|=0x10;break;
    case 3:effect=18;break;
    case 4:effect=8;break;
    case 5:effect=14;break;
    case 6: {
        const auto &palette=trajectory_set[kind].palette;
        effect=palette.rows[theme].impact;
        flags|=0x10;
        break;
    }
    }
}
// A field pulse can restyle an individual shot once it is older than twenty frames.
struct FieldStylePulse {
    u8 to_position[0x48];
    Vec position;
    u8 to_generation[0x5628-0x54];
    int generation;
    u8 to_owner[0x563c-0x562c];
    DropSide *owner;
    __declspec(dllexport) int update();
};
static_assert(__builtin_offsetof(FieldStylePulse,position)==0x48 &&
              __builtin_offsetof(FieldStylePulse,generation)==0x5628 &&
              __builtin_offsetof(FieldStylePulse,owner)==0x563c);
int FieldStylePulse::update() {
    for (auto *s=owner->view->support_40e0d0();s;s=owner->view->next_shot()) {
        const float dy=s->position.y-position.y,dx=s->position.x-position.x;
        if (dy*dy+dx*dx<32.f*32.f && s->count!=generation && s->end.current>20) {
            s->count=generation;
            switch (s->kind) {
            case 0: case 1:s->set_appearance(4,s->theme);break;
            case 4: case 5:s->set_appearance(18,1);break;
            case 8:s->set_appearance(20,1);break;
            case 9:s->set_appearance(31,1);break;
            case 18:s->set_appearance(33,1);break;
            }
        }
    }
    owner->view->support_40e070();
    return 0;
}
// Callback 1 on the animation VM for a live field projectile.
extern "C" __declspec(dllexport) int __cdecl field_sprite(const Object *o,int slot) {
    const auto &shot=*static_cast<const FieldShot *>(o->actor_data);
    const auto &palette=trajectory_set[shot.kind].palette;
    if (palette.rows[0].sprites[0] < 0) return slot;
    return palette.rows[shot.theme].value(slot);
}
#include <ranges>
// The final storage element is the guard. The live range counts down to its sentinel.
template<class T,std::size_t N>
static auto first_slots(std::array<T,N> &slots,int count) {
    auto n=(std::min)(count,int(slots.size()));
    return std::ranges::subrange(std::counted_iterator(slots.begin(),n),std::default_sentinel);
}
// On a field reset the shared animation bank invalidates both active lists of each view.
void Manager::invalidate_bank(const Bank *bank) {
    if (!bank) return;
    auto mark=[bank](LinkPair &list) {
        for (auto *node=list.head;node;) {
            auto *next=node->edges.next;
            auto *o=node->object;
            if(o->file==bank->number || o->other_file==bank->number) o->state=1;
            node=next;
        }
    };
    for(auto &group:sets) {mark(group.first);mark(group.second);}
}
static_assert(__builtin_offsetof(DropView,storage)==0x60 && sizeof(FieldShot)==0x1088);
void DropView::fill_free_slots() {
    int index=0;
    for (auto &shot:first_slots(storage,2000)) {
        shot.link.initialize(&shot);
        shot.generation=index++;
        available.prepend(&shot.link);
    }
}
void DropView::reset_field() {
    animation->invalidate_bank(animation->resources[7]);
    clear_bytes(storage.data(),0,sizeof(storage));
    current=storage.data();
    storage.back().state=5;
    clear_bytes(generations.data(),0,sizeof(generations));
    available.reset(nullptr);
    fill_free_slots();
    shots.reset(nullptr);
    bound_width=bound_height=0.f;cleared=0;
    bonuses[0]=bonuses[1]=0;
    doubled=0;
}
struct InfiniteFieldLaser {
    Vec position,velocity;
    float angle,length,width,delta,offset,speed;
    int timing_a,timing_b,timing_c,timing_d;
    int effect,override_id,reserved;
    float argument;
    int style,resource,variant;
    unsigned flags;
    std::array<FieldDirective,24> commands;
    int group;
};
struct LineFieldLaser {
    Vec position;
    float angle,width,delta,first,last,speed;
    int resource,variant;
    float extra;
    int kind;
    unsigned flags;
    std::array<FieldDirective,24> commands;
    int group,script,mode;
};
static_assert(sizeof(InfiniteFieldLaser)==0x484 && __builtin_offsetof(InfiniteFieldLaser,commands)==0x60);
static_assert(sizeof(LineFieldLaser)==0x464 && __builtin_offsetof(LineFieldLaser,commands)==0x38);
void FieldShot::start_directives() {
    while (command_index<24) {
        if (command_index<0)Script::unsupported();
        const auto &item=directives[command_index];
        const unsigned encoded=item.kind;
        const unsigned __int64 kind=encoded&0x40000000u?
            static_cast<unsigned __int64>(encoded & ~0x40000000u)<<32 : encoded;
        if (!kind || (!item.timing && (motion_bits&~0x100ull)) || (static_cast<unsigned>(motion_bits)&encoded))return;
        switch (kind) {
        case 1:
            motion_bits|=kind;
            motion[0].elapsed.assign(0);
            motion[0].progress=0;
            break;
        case 2: {
            image.signal(7+static_cast<short>(item.arguments[0]));
            state=2;
            position.x-=velocity.x*4.f;
            position.y-=velocity.y*4.f;
            position.z-=velocity.z*4.f;
            break;
        }
        case 64: {
            auto &wall=motion[4];
            motion_bits|=64ull;
            wall.acceleration=item.values[0];
            const int sides=item.arguments[1];
            wall.anchor.x=(sides&32)?item.values[1]:296.f;
            wall.anchor.y=(sides&32)?item.values[2]:448.f;
            wall.repetitions=item.arguments[0];
            wall.limit=0; wall.turn_mode=sides;
            break;
        }
        case 16: {
            auto &turn=motion[3];
            motion_bits|=16ull;
            const float input=item.values[0],speed=item.values[1];
            turn.acceleration=speed>-999990.f?speed:flight_speed;
            const float direction=pattern_direction(side,heading.rate,position,input,item.values[2]);
            switch(item.arguments[2]) {
            case 0: case 1: case 4: turn.turn_rate=direction;break;
            case 2: turn.turn_rate=Math::wrap(owner->player->aim_from(motion[12].anchor)+direction);break;
            case 3: turn.turn_rate=Math::wrap(motion[12].turn_rate+direction);break;
            case 5: case 6: turn.turn_rate=rng1.symmetric(input);break;
            case 7:
                turn.turn_rate=input<=-999990.f?heading.rate:input>=990.f?owner->player->aim_from(position):input;
                turn.acceleration=flight_speed+rng1.symmetric(speed);
                break;
            }
            turn.elapsed.assign(0);
            turn.limit=item.arguments[0];turn.repetitions=item.arguments[1];
            turn.completed=0;turn.turn_mode=item.arguments[2];turn.turn_option=item.arguments[3];
            break;
        }
        case 0x80:
            cooldown=item.arguments[0];
            break;
        case 0x100000:
            image.mode=item.arguments[0]==2?2:item.arguments[0]==1;
            break;
        case 0x200: {
            const unsigned type=item.arguments[0], appearance=item.arguments[1];
            const short variant=short(appearance&0x7fff);
            if (type&0x8000) {
                image.support_404cf0();
                auto *manager=static_cast<EnemyManager *>(owner->focus_gate);
                manager->script_bank(type&0x7fff)->support_4c19c0(&image,variant);
                image.viewport=1;
                break;
            }
            if(type>=48)Script::unsupported();
            this->kind=short(type);theme=variant;
            const auto &replacement=trajectory_set[type];
            hit_size={replacement.radius,replacement.radius};
            layer=replacement.layer;
            image.support_404cf0();
            image.callback=1;
            image.actor_data=this;
            auto *bank=owner->view->items;
            bank->support_4c19c0(&image,replacement.animation);
            flags|=0x10;
            image.viewport=1;
            trail.support_4cb3d0();
            if(replacement.trail){
                Handle h;
                bank->support_4cb960(&h,replacement.trail,replacement.trail,&position,0.f,-1,0,nullptr);
                trail=h;
            }
            switch(replacement.impact_family){
                case 0: effect=2*variant+6;break;
                case 1:{static constexpr int spaced[]={6,10,14,18,22,26,30,36};
                    effect=variant<8?spaced[variant]:0;break;}
                case 2: effect=-1;break;
                case 3: effect=18;break;
                case 4: effect=8;break;
                case 5: effect=14;break;
                case 6: effect=variant<16?replacement.palette.rows[variant].impact:0;break;
                case 7: effect=263;break;
                case 8: effect=266;break;
                case 9: effect=269;break;
                case 10:effect=278;break;
            }
            if(appearance&0x8000)image.signal(2);
            break;
        }
        case 0x2000: {
            // A split uses two records; its child starts at an explicit instruction in the same program.
            FieldVolley launch;
            launch.origin=position;
            launch.radial_offset=0.f;launch.flags=0;launch.cue=0;launch.scale_speed=false;
            for (auto &reserved:launch.to_columns)reserved=0;
            launch.to_flags[0]=launch.to_flags[1]=launch.to_slow[0]=0;
            launch.mode=static_cast<FieldVolley::Pattern>(short(item.arguments[0]));
            launch.first_command=item.arguments[1];
            launch.columns=short(item.arguments[2]);launch.rows=short(item.arguments[3]);
            launch.field_tag=-1;
            if (++command_index>=24)Script::unsupported();
            const auto &child=directives[command_index];
            launch.direction=pattern_direction(side,heading.rate,position,item.values[0],child.values[3]);
            launch.spacing=item.values[1];
            launch.first_speed=item.values[2]<=-999990.f?flight_speed:item.values[2];
            launch.last_speed=item.values[3];
            launch.kind_and_color[0]=child.arguments[0];launch.kind_and_color[1]=child.arguments[1];
            launch.commands=directives;
            owner->view->emit_volley(launch);
            ++command_index;
            if (child.arguments[2])retire(0);
            continue;
        }
        case 0x8000:
            marker=item.arguments[0];
            break;
        case 0x40000: {
            const float angle=item.values[0];
            if (angle>=990.f) {
                const float offset=angle-999.f;
                const Angle aimed(offset+owner->player->aim_from(position));
                heading.rate=Angle(aimed.value).value;
            } else if (angle>=-990.f) {
                heading.rate=Angle(angle).value;
            }
            if (item.values[1]>=-990.f)flight_speed=item.values[1];
            motion_polar(velocity,heading.rate,flight_speed);
            break;
        }
        case 0x80000: {
            motion_bits|=kind;
            auto &drift=motion[9];
            motion_polar(drift.vector,item.values[0],item.values[1]);
            drift.vector.z=0.f;
            drift.turn_rate=item.values[0];
            drift.acceleration=item.values[1];
            drift.limit=item.arguments[0];
            drift.elapsed.assign(0);
            break;
        }
        case 0x1000: {
            auto &wrap=motion[6];
            motion_bits|=kind;
            wrap.repetitions=item.arguments[0];
            wrap.crossings=0;
            wrap.wrap_edges=item.arguments[1];
            break;
        }
        case 0x100:
            motion_bits|=kind;
            motion[11].elapsed.assign(item.arguments[0]);
            motion[11].limit=item.arguments[1];
            break;
        case 1ull<<33: {
            auto &guide=motion[7];
            motion_bits|=kind;
            guide.acceleration=item.values[0];
            guide.turn_rate=item.values[1];
            guide.vx=item.values[2];
            guide.elapsed.assign(0);
            guide.limit=item.arguments[0];
            break;
        }
        case 0x20000: {
            auto &path=motion[8];
            motion_bits|=kind;
            path.vector.x=item.values[0];
            path.vector.y=item.values[1];
            if (item.arguments[1]&0x100) path.vector+=position;
            path.acceleration=flight_speed;
            path.vector.z=0.f;
            path.limit=item.arguments[0];
            path.repetitions=item.arguments[1]&0xff;
            path.elapsed.assign(0);
            position_path.first=position;
            position_path.last=path.vector;
            position_path.a=position_path.b=Vec::origin;
            position_path.frames=path.limit;
            position_path.method=path.repetitions;
            start(position_path.time,0);
            break;
        }
        case 0x400000: {
            motion_bits|=kind;
            auto &scale=scale_interpolation;
            scale.first=item.values[0];scale.last=item.values[1];
            scale.a=scale.b=0.f;
            scale.frames=item.arguments[0];scale.method=item.arguments[1];
            scale.time.assign(0);
            flags|=0x40;
            break;
        }
        case 0x800000: {
            auto &anchor=motion[12];
            anchor.anchor=position;
            anchor.turn_rate=heading.rate;
            anchor.acceleration=flight_speed;
            break;
        }
        case 0x20000000: {
            const float radius=item.values[0]<0.f ? trajectory_set[this->kind].radius : item.values[0];
            hit_size.x=hit_size.y=radius;
            break;
        }
        case 0x1000000: {
            AttackSpec spawn;
            spawn.u=spawn.v=0;
            spawn.g=spawn.h=0;
            spawn.q=spawn.r=spawn.s=spawn.t=spawn.flags=0;
            spawn.position=position;
            spawn.amount=10000;
            spawn.ia=item.arguments[0];spawn.ib=item.arguments[1];
            spawn.ic=item.arguments[2];spawn.id=item.arguments[3];
            spawn.fa=item.values[0];spawn.fb=item.values[1];
            spawn.fc=item.values[2];spawn.fd=item.values[3];
            owner->focus_gate->post(item.script,&spawn);
            break;
        }
        case 0x8000000: {
            const int shape=item.arguments[0];
            if (shape!=0 && shape!=1)Script::unsupported();
            if (command_index+1>=24)Script::unsupported();
            const auto &extra=directives[command_index+1];
            const unsigned option=item.arguments[3];
            if (shape==1) {
                InfiniteFieldLaser p;
                clear_bytes(&p,0,sizeof p);
                p.commands=directives;p.position=position;
                p.flags=(option&0xfd)|2u;p.style=(option>>8)&255;
                p.resource=item.arguments[1];p.variant=item.arguments[2];
                const float a=item.values[0];
                p.angle=a<=-999990.f?heading.rate:
                    (a>=999990.f && a<1999990.f?owner->player->aim_from(position):a);
                p.speed=item.values[1]<=-999990.f?flight_speed:item.values[1];
                p.delta=item.values[2];p.width=item.values[3];
                ++command_index;
                p.timing_a=extra.arguments[0];p.timing_b=extra.arguments[1];
                p.timing_c=extra.arguments[2];p.timing_d=extra.arguments[3];
                p.offset=extra.values[0];p.argument=extra.values[1];
                p.effect=18;p.override_id=-1;
                owner->lasers->create_from(true,p);
            } else {
                LineFieldLaser p;
                clear_bytes(&p,0,sizeof p);
                p.commands=directives;p.position=position;
                p.resource=item.arguments[1];p.variant=item.arguments[2];
                p.angle=pattern_direction(side,heading.rate,position,item.values[0],extra.values[3]);
                p.speed=item.values[1]<=-999990.f?flight_speed:item.values[1];
                p.flags|=1;
                p.delta=item.values[2];p.width=item.values[3];
                ++command_index;
                p.group=extra.arguments[0];p.script=extra.arguments[1];p.kind=extra.arguments[2];
                p.first=extra.values[0];p.last=extra.values[1];p.extra=extra.values[2];
                owner->lasers->create_from(false,p);
            }
            ++command_index;
            if (shape==1?(option&0x10000)!=0:option!=0)retire(0);
            continue;
        }
        case 0x2000000:
            layer=item.arguments[0];
            break;
        case 4:
        case 1u<<21: {
            motion_bits|=kind;
            auto &linear=motion[kind==4?1:10];
            linear.acceleration=kind==4?item.values[0]:(item.values[0]-flight_speed)/float(item.arguments[0]);
            linear.turn_rate=pattern_direction(side,heading.rate,position,item.values[1],item.values[2]);
            linear.elapsed.assign(0);
            linear.limit=item.arguments[0];
            motion_polar(linear.vector,linear.turn_rate,linear.acceleration);
            if (command_index && field_tag>=0)notice.enqueue(field_tag,0);
            break;
        }
        case 8: {
            motion_bits|=kind;
            auto &turn=motion[2];
            turn.acceleration=item.values[0];
            turn.turn_rate=item.values[1];
            turn.elapsed.assign(0);
            turn.limit=item.arguments[0];
            if (command_index && field_tag>=0)notice.enqueue(field_tag,0);
            break;
        }
        case 1ull<<26:
        case 1ull<<32:
            if (item.arguments[0]>0) {
                motion_bits|=kind;
                motion[kind==(1ull<<26)?13:5].elapsed.assign(item.arguments[0]);
            }
            break;
        case 0x400:
            if (item.arguments[0]==1)effect=-1;
            retire(0);
            break;
        case 0x800:
            notice.queue_at(item.arguments[0],position.x);
            break;
        case 0x10000:
            if (item.arguments[1]>0) {
                if (!command_repeats)command_repeats=item.arguments[1];
                else if (command_repeats==1) {command_repeats=0;break;}
                else --command_repeats;
            }
            command_index=item.arguments[0];
            continue;
        default:
            break;
        }
        ++command_index;
    }
}
extern "C" double __cdecl runtime_sqrt(double);
__declspec(dllexport) float __vectorcall square_root(float value) {
    return static_cast<float>(runtime_sqrt(static_cast<double>(value)));
}
extern "C" double __cdecl runtime_magnitude(double value);
__declspec(dllexport) float __vectorcall scalar_magnitude(float value) {
    return static_cast<float>(runtime_magnitude(static_cast<double>(value)));
}
float __vectorcall Vec::length_xy() const { return square_root(x*x + y*y); }
float __vectorcall Vec::angle_xy() const { return direction_atan(y,x); }
float __vectorcall Pair::dot(const Pair &direction,const Pair &offset) {
    return direction.x*offset.x+direction.y*offset.y;
}
float __vectorcall Pair::cross(const Pair &other) const {return x*other.y-y*other.x;}
void __vectorcall Pair::normalized_from(const Pair &other) {
    const float length=square_root(other.x*other.x+other.y*other.y);
    if (length<.01f) {*this=other;return;}
    x=other.x/length;y=other.y/length;
}
int FieldShot::follow_player() {
    auto &guide=motion[7];
    if(guide.elapsed.current>=guide.limit) {
        motion_bits&=~(1ull<<33);
        return 1;
    }
    const float angle=Math::wrap(guide.turn_rate+owner->player->aim_from(position));
    Vec desired(0.f,0.f,0.f);
    motion_polar(desired,angle,guide.acceleration);
    velocity += (desired-velocity)*guide.vx;
    velocity.z=0.f;
    flight_speed=velocity.length_xy();
    heading.rate=Math::wrap(velocity.angle_xy());
    guide.elapsed++;
    return 0;
}
int FieldShot::advance_position_path() {
    auto &path=motion[8];
    if(path.elapsed.current>=path.limit) {
        motion_bits &= ~0x20000ull;
        position=path.vector;
        flight_speed=path.acceleration;
        motion_polar(velocity,heading.rate,flight_speed);
        velocity.z=0.f;
        return 1;
    }
    if(!path.elapsed.current)position_path.first=position;
    const Vec before=position;
    velocity=position_path.support_4037e0()-before;
    if(scalar_magnitude(velocity.x)>.0001f || scalar_magnitude(velocity.y)>.0001f)
        heading.rate=Math::wrap(velocity.angle_xy());
    velocity.z=0.f;
    path.elapsed++;
    return 0;
}
int FieldShot::advance_reentry() {
    auto &reentry=motion[11];
    reentry.elapsed--;
    if (reentry.limit) {
        const auto &sprite=animation->resources[image.other_file]->entries[image.index];
        const float width=sprite.w,height=sprite.h;
        if (position.beyond_sprite(width,height)) {
            const Pair direction=flight_direction();
            const float left=(-296.f-width)/2.f, right=(296.f+width)/2.f;
            const float top=224.f+(-448.f-height)/2.f, bottom=224.f+(448.f+height)/2.f;
            float left_best=-999.f,right_best=-999.f;
            const Pair corners[4]={{left,top},{right,top},{left,bottom},{right,bottom}};
            for (auto corner:corners) {
                Pair v={corner.x-position.x,corner.y-position.y};
                v.normalized_from(v);
                const float cross=direction.cross(v), forward=Pair::dot(direction,v);
                if (forward>=0.f) {
                    if (cross<=0.f && forward>left_best) left_best=forward;
                    if (cross>=0.f && forward>right_best) right_best=forward;
                }
            }
            if (left_best < -998.f || right_best < -998.f) {motion_bits^=0x100ull;return 1;}
        }
    }
    if (reentry.elapsed.current<=0) {motion_bits^=0x100ull;return 1;}
    return 0;
}
// The field bounds may be set by the stage or by this individual pattern.
static constexpr float neutral_rotation() { return 0.f; }
inline int FieldShot::hit_top() {
    const float height=owner->view->bound_height<=0.f?motion[4].anchor.y:owner->view->bound_height;
    if (448.f/2.f-height/2.f>position.y) {
        if (!(motion[4].turn_mode&16ull)) {
            heading.rate=Angle(-heading.rate).value;
            position.y=(448.f-height)-position.y;
        }
        return 1;
    }
    return 0;
}
inline int FieldShot::hit_bottom() {
    const float height=owner->view->bound_height<=0.f?motion[4].anchor.y:owner->view->bound_height;
    if (position.y>=448.f/2.f+height/2.f) {
        if (!(motion[4].turn_mode&16ull)) {
            heading.rate=Angle(-heading.rate).value;
            position.y=(448.f+height)-position.y;
        }
        return 1;
    }
    return 0;
}
inline int FieldShot::hit_right() {
    const float width=owner->view->bound_width<=0.f?motion[4].anchor.x:owner->view->bound_width;
    if (position.x>=width/2.f) {
        if (!(motion[4].turn_mode&16ull)) {
            heading.rate=Angle(-heading.rate-pi).value;
            auto *dest=&heading.rate;
            *dest=Angle(support_404320(*dest,neutral_rotation())).value;
            position.x=width-position.x;
        }
        return 1;
    }
    return 0;
}
inline int FieldShot::hit_left() {
    const float width=owner->view->bound_width<=0.f?motion[4].anchor.x:owner->view->bound_width;
    if (-width/2.f>position.x) {
        if (!(motion[4].turn_mode&16ull)) {
            heading.rate=Angle(-heading.rate-pi).value;
            auto *dest=&heading.rate;
            *dest=Angle(support_404320(*dest,neutral_rotation())).value;
            position.x=-width-position.x;
        }
        return 1;
    }
    return 0;
}
int FieldShot::apply_vector_drift() {
    auto &drift=motion[9];
    if (drift.elapsed.current>=drift.limit) {
        motion_bits &= ~9ull;
        return 1;
    } else {
        position.support_404a20(drift.vector.support_403b40(game_speed.support_404000()));
    }
    drift.elapsed.set(0);
    return 0;
}
int FieldShot::wrap_at_bounds() {
    auto sprite=[this]() -> const Entry & {return animation->resources[image.other_file]->entries[image.index];};
    const float width=sprite().w, height=sprite().h;
    if (!position.beyond_sprite(width,height))
        return 0;
    if ((motion[6].wrap_edges&1) && position.y<0.) position.y=(sprite().h+448.f)+position.y;
    else if ((motion[6].wrap_edges&2) && position.y>448.f) position.y-=sprite().h+448.f;
    else if ((motion[6].wrap_edges&4) && position.x<(-296.f/2.f)) position.x=(sprite().w+296.f)+position.x;
    else if ((motion[6].wrap_edges&8) && position.x>(296.f/2.f)) position.x-=sprite().w+296.f;
    else return 0;
    ++motion[6].crossings;
    if (field_tag>=0) notice.enqueue(field_tag,0);
    if (motion[6].crossings>=motion[6].repetitions) {
        motion_bits ^= 0x1000ull;
        return 1;
    }
    return 0;
}
int FieldShot::reflect_at_bounds() {
    auto outside=[&](float w,float h,float radius=0.f) -> int {
        return Vec::beyond_field(position,radius,radius,w,h);
    };
    if (!((owner->view->bound_width<=0.f && outside(motion[4].anchor.x,motion[4].anchor.y)) ||
          (owner->view->bound_width>0.f && outside(owner->view->bound_width,owner->view->bound_height)))) return 0;
    bool hit=false;
    if((motion[4].turn_mode&1ull) && hit_top())hit=true;
    if((motion[4].turn_mode&2ull) && hit_bottom())hit=true;
    if((motion[4].turn_mode&8ull) && hit_right())hit=true;
    if((motion[4].turn_mode&4ull) && hit_left())hit=true;
    if(motion[4].acceleration>-990.f)flight_speed=motion[4].acceleration;
    motion_polar(velocity,heading.rate,flight_speed);
    if(hit) {++motion[4].limit;if(field_tag>=0)notice.enqueue(field_tag,0);}
    if(motion[4].limit>=motion[4].repetitions) {motion_bits&=~64ull;return 1;}
    return 0;
}
int FieldShot::step_turn() {
    auto &turn=motion[3];
    float speed=flight_speed;
    if(turn.elapsed.current>=turn.limit) {
        if(field_tag>=0) notice.enqueue(field_tag,0);
        ++turn.completed;
        switch(turn.turn_mode) {
        case 0: case 5: heading.rate=Math::wrap(heading.rate+turn.turn_rate);break;
        case 1: case 6: heading.rate=Math::wrap(owner->player->aim_from(position)+turn.turn_rate);break;
        case 2: case 3: case 4: heading.rate=Math::wrap(turn.turn_rate);break;
        }
        speed=flight_speed=turn.acceleration;
        turn.elapsed.assign(0);
        if(turn.completed>=turn.repetitions) {
            motion_polar(velocity,heading.rate,speed);
            motion_bits&=~16ull;
            return 1;
        }
    } else speed-=turn.elapsed.fraction*flight_speed/float(turn.limit);
    motion_polar(velocity,heading.rate,speed);
    turn.elapsed++;
    return 0;
}
inline float planar_speed(const Vec& v) { return square_root(v.x*v.x + v.y*v.y); }
template<int Slot,unsigned Mask>
int FieldShot::accelerate() {
    const Clock& elapsed=motion[Slot].elapsed;
    const int limit=motion[Slot].limit;
    if (elapsed.current>=limit) {
        motion_bits &= ~static_cast<unsigned __int64>(Mask);
        return 1;
    }
    const float step=game_speed.rate;
    flight_speed += step*motion[Slot].acceleration;
    velocity += motion[Slot].vector*game_speed.rate;
    if (float(runtime_magnitude(double(velocity.x)))>.0001f ||
        float(runtime_magnitude(double(velocity.y)))>.0001f) {
        heading.rate=Math::wrap(float(runtime_atan2(double(velocity.y),double(velocity.x))));
        flight_speed=planar_speed(velocity);
    }
    motion[Slot].elapsed++;
    return 0;
}
template __declspec(dllexport) int FieldShot::accelerate<1,4>();
template __declspec(dllexport) int FieldShot::accelerate<10,0x200000>();
int FieldShot::boost_at_start() {
    if(motion[0].elapsed.current>16) {
        motion_bits^=1ull;
        return 1;
    }
    const float extra=5.f-motion[0].elapsed.fraction*5.f/16.f;
    motion_polar(velocity,heading.rate,extra+flight_speed);
    motion[0].elapsed++;
    return 0;
}
int FieldShot::curve_in_flight() {
    const Clock &elapsed=motion[2].elapsed;
    const int limit=motion[2].limit;
    if(elapsed.current>=limit) {
        motion_bits&=~8ull;
        return 1;
    }
    const float turn_step=game_speed.rate;
    heading.rate=Math::wrap(support_404320(heading.rate,turn_step*motion[2].turn_rate));
    const float speed_step=game_speed.rate;
    flight_speed+=speed_step*motion[2].acceleration;
    motion_polar(velocity,heading.rate,flight_speed);
    motion[2].elapsed++;
    return 0;
}
int FieldShot::step_motion() {
    flags|=0x400;
    duration++;
    if (flags&8) {
        support_4f4ee0();
        return -1;
    }
    const float old_speed=game_speed.rate;
    if (state<1 || state>4 || (motion_bits & ~(93ull | 0x80000ull | 0x1000ull | (1ull<<33) | 0x100ull | 0x20000ull | (1ull<<21) | (1ull<<22) | (1ull<<26) | (1ull<<32))))Script::unsupported();
    if (state==1 && !(flags&0x200))
        game_speed.rate=active.fraction*born.fraction;
    if (motion_bits&0x400000ull) {
        hit_scale=scale_interpolation.support_402c30();
        if (!scale_interpolation.frames) {
            motion_bits &= ~0x400000ull;
            if (hit_scale==1.f) flags &= ~0x40u;
        }
    }
    auto ready=[this]() {
        start(born,1);
        start(active,1);
        game_speed.rate=1.f;
        if (!image.integers[0])return false;
        state=1;
        return true;
    };
    if (state==2) {
        position+=Vec(velocity.x/2.f,velocity.y/2.f,velocity.z/2.f);
        ready();
    } else if (state==3 || state==4) {
        born.support_40e260(1.f);
        active.support_40e260(1.f);
        game_speed.rate=1.f;
        if (state==3)position+=Vec(velocity.x/2.f,velocity.y/2.f,velocity.z/2.f);
    }
    if (state==1) {
        // A completed directive permits the next command to start in this same tick.
        bool finished;
        bool waiting=false;
        do {
            finished=false;
            if (!(motion_bits & (1ull<<26))) {
                start_directives();
                if (state==2) {
                    if (!ready()) {waiting=true;break;}
                    finished=true;
                    continue;
                }
            }
            if (motion_bits&1ull)finished=boost_at_start()||finished;
            if (motion_bits&4ull)finished=accelerate<1,4>()||finished;
            if (motion_bits&(1ull<<21))finished=accelerate<10,0x200000>()||finished;
            if (motion_bits&8ull)finished=curve_in_flight()||finished;
            if (motion_bits&16ull) finished=step_turn()||finished;
            if (motion_bits&64ull) finished=reflect_at_bounds()||finished;
            if (motion_bits&(1ull<<33)) finished=follow_player()||finished;
            if (motion_bits&0x20000ull) finished=advance_position_path()||finished;
            if (motion_bits&0x80000ull) finished=apply_vector_drift()||finished;
            if (motion_bits&0x100ull) finished=advance_reentry()||finished;
            if (motion_bits&(1ull<<32)) {
                Clock &timer=motion[5].elapsed;
                if (timer.current>0) timer--;
                else { motion_bits ^= 1ull<<32; finished=true; }
            }
            if (motion_bits&(1ull<<26)) {
                Clock &timer=motion[13].elapsed;
                if (timer.current>0) { flags|=0x200; timer--; }
                else { motion_bits^=1ull<<26; flags&=~0x200u; finished=true; }
            }
        } while(finished);
        if (!waiting && !(flags&0x200))position+=Vec(velocity.x*game_speed.rate,velocity.y*game_speed.rate,velocity.z*game_speed.rate);
    }
    auto *bank=animation->resources[image.other_file];
    if (bank->entries) {
        const Entry &sprite = bank->entries[image.index];
        if (motion_bits&0x1000ull) wrap_at_bounds();
        if (!(motion_bits&0x100ull) && lifetime<=0) {
            const float width=sprite.w*hit_scale, height=sprite.h*hit_scale;
            if (position.beyond_spawn(width,height)) {
                support_4f4ee0();
                game_speed.rate = old_speed;
                return -1;
            }
        }
    } else if (image.index) {
        Script::unsupported();
    }
    if (cooldown)--cooldown;
    if (lifetime>0)--lifetime;
    if (!(flags&0x200) && image.advance()) {
        support_4f4ee0();
        game_speed.rate=old_speed;
        return -1;
    }
    game_speed.rate=old_speed;
    return 0;
}
inline int FieldShot::support_4f55c0() {
    if ((flags&0x400) || step_motion()==0) {
        const Handle current_trail=trail;
        if (current_trail.v) {
            if (auto *object=animation->lookup(current_trail))object->world=position;
        }
        switch (state) {
        case 2:
            if (end.current>=8 && test_contact(0)==1)break;
            [[fallthrough]];
        case 1:
            if (!(flags&0x200))test_contact(0);
            break;
        }
        flags&=~0x400u;
        return 0;
    }
    return -1;
}
inline Clock &Clock::operator++() {
    if (slot>=1)slot=0;
    float *speed=speed_slots[slot];
    previous=current;
    if(speed) {
        if (*speed>.99f && *speed<1.01f) {
            current=int(unsigned(current)+1u);
            fraction+=1.f;
        } else {
            const float next=*speed+fraction;
            current=static_cast<int>(next);
            fraction=next;
        }
    } else {
        current=int(unsigned(current)+1u);
        fraction+=1.f;
    }
    return *this;
}
// The camera and object rendering functions belong to the graphics component.
extern "C" {
extern int field_fog_enabled;
void __stdcall field_select_camera(int camera,int side);
void __fastcall field_flush(Manager *);
void __stdcall field_device_state(int state,int value);
}
static_assert(__builtin_offsetof(Object,secondary)==0x5c && __builtin_offsetof(Object,orient_to_path)==0x4cc && __builtin_offsetof(Manager,cached)==0x70c);
namespace FieldClearShape {
__declspec(noinline) bool intersects(float x1, float y1, float x2, float y2, float x3, float y3, float x4,
                                     float y4) {
    float a = (x1 - x2) * (y3 - y1) + (y1 - y2) * (x1 - x3);
    float b = (x1 - x2) * (y4 - y1) + (y1 - y2) * (x1 - x4);
    if (a * b > 0.f) {
        return false;
    }
    if (a == 0 && b == 0) {
        if (x2 < x1) {
            std::swap(x2, x1);
            std::swap(y2, y1);
        }
        if (x4 < x3) {
            std::swap(x4, x3);
            std::swap(y4, y3);
        }
        return x1 <= x4 && y1 <= y4 && x3 <= x2 && y3 <= y2;
    }
    float c = (x3 - x4) * (y1 - y3) + (y3 - y4) * (x3 - x1);
    float d = (x3 - x4) * (y2 - y3) + (y3 - y4) * (x3 - x2);
    if (c * d > 0.f) {
        return false;
    }
    return true;
}
struct Vertex {
    float x, y, z;
    inline Vertex() : x(0), y(0), z(0) {}
    inline Vertex(float u, float v, float w) : x(u), y(v), z(w) {}
    inline void rotate(const Vertex &source, float heading) {
        float s = wave_sin(heading);
        float c = wave_cos(heading);
        x = c * source.x - s * source.y;
        y = s * source.x + c * source.y;
    }
    inline void translate(const Vertex &center) {
        x += center.x;
        y += center.y;
        z += center.z;
    }
};
__declspec(noinline) bool inside_star(float x, float y, float cx, float cy, int n, float r1, float r2,
                                   float a) {
    Vertex line[2];
    const Pair point{x, y};
    Vertex center{cx, cy, 0.f};
    Vertex first{r1, 0.f, 0.f};
    Vertex second{r2, 0.f, 0.f};
    const int total = 2 * n;
    for (int i = 0; i < total; ++i) {
        line[0].rotate((i & 1) == 0 ? first : second, a);
        a = Math::wrap(a + pi * 2.f / float(n) / 2.f);
        line[1].rotate((i & 1) ? first : second, a);
        line[0].translate(center);
        line[1].translate(center);
        if (intersects(line[0].x, line[0].y, line[1].x, line[1].y, point.x, point.y, cx, cy))
            return false;
    }
    return true;
}

bool inside_polygon(float x,float y,const Vertex& center,int count,float radius,float angle) {
    Vertex edge[2];const Vertex axis{radius,0.f,0.f};
    for(int i=0;i<count;++i) {
        edge[0].rotate(axis,angle);
        angle=Math::wrap(angle+2.f*pi/float(count));
        edge[1].rotate(axis,angle);
        edge[0].translate(center);edge[1].translate(center);
        if(intersects(edge[0].x,edge[0].y,edge[1].x,edge[1].y,x,y,center.x,center.y))return false;
    }
    return true;
}
bool touches_polygon(float x,float y,float radius,float cx,int points,float cy,float extent,float angle) {
    float dx=x-cx,dy=y-cy;
    if(dx*dx+dy*dy<=radius*radius) return true;
    Vec towards(cx-x,cy-y,0.f);
    const float length=float(runtime_sqrt(double(towards.x*towards.x+towards.y*towards.y+towards.z*towards.z)));
    if(!(absolute_value(length)<.01f)) {towards.x/=length;towards.y/=length;}
    return inside_polygon(x+towards.x*radius,y+towards.y*radius,Vertex(cx,cy,0.f),points,extent,angle);
}
bool touches_star(float x,float y,float radius,float cx,int points,float cy,float r1,float r2,float angle) {
    float dx=x-cx,dy=y-cy;
    if(dx*dx+dy*dy<=radius*radius) return true;
    Vec towards(cx-x,cy-y,0.f);
    const float length=float(runtime_sqrt(double(towards.x*towards.x+towards.y*towards.y+towards.z*towards.z)));
    if(!(absolute_value(length)<.01f)) {towards.x/=length;towards.y/=length;}
    return inside_star(x+towards.x*radius,y+towards.y*radius,cx,cy,points,r1,r2,angle);
}
}
FieldShot *DropView::erase_sector(const Vec *center,float radius,float angle,int points,int reward,int limit,int mode) {
    auto *shot=owner->view->support_40e0d0();
    while(shot) {
        if(shot->state==2 || shot->state==1) {
            if(!shot->cooldown && FieldClearShape::touches_polygon(shot->position.x,shot->position.y,shot->hit_size.x,center->x,points,center->y,radius,angle)) {
                shot->mode=mode;
                shot->retire(reward);
                --limit;
                ++removed;
                if(limit<=0) {owner->view->support_40e070();return shot;}
            }
        }
        shot=owner->view->support_40e0a0();
    }
    owner->view->support_40e070();
    return nullptr;
}
FieldShot *DropView::erase_star(const Vec *center,float first,float second,float angle,int points,int reward,int limit,int mode) {
    auto *shot=owner->view->support_40e0d0();
    while(shot) {
        if(shot->state==2 || shot->state==1) {
            if(!shot->cooldown && FieldClearShape::touches_star(shot->position.x,shot->position.y,shot->hit_size.x,center->x,points,center->y,first,second,angle)) {
                shot->mode=mode;
                shot->retire(reward);
                --limit;
                ++removed;
                if(limit<=0) {owner->view->support_40e070();return shot;}
            }
        }
        shot=owner->view->support_40e0a0();
    }
    owner->view->support_40e070();
    return nullptr;
}
FieldShot *DropView::erase_ellipse(const Vec *center,float major,float minor,float angle,int reward,int limit,int mode) {
    auto *shot=owner->view->support_40e0d0();
    while(shot) {
        if(shot->state==2 || shot->state==1) {
            if(!shot->cooldown && overlaps_ellipse(shot->position.x,shot->position.y,shot->hit_size.x/2.f,center->x,center->y,major,minor,angle)) {
                shot->mode=mode;
                shot->retire(reward);
                --limit;
                ++removed;
                if(limit<=0) {owner->view->support_40e070();return shot;}
            }
        }
        shot=owner->view->support_40e0a0();
    }
    owner->view->support_40e070();
    return nullptr;
}
inline int DropView::draw_layer(int layer) {
    for (auto *shot=first[layer];shot;shot=shot->next) {
        shot->image.world=shot->position;
        if (shot->image.orient_to_path) shot->image.set_rotation(Math::wrap(shot->heading.rate+pi/2.f));
        if (shot->flags&0x40) {
            shot->image.secondary={shot->hit_scale,shot->hit_scale};
            shot->image.size_dirty=1;
        }
        animation->render_object(&shot->image);
    }
    return 1;
}
inline int DropView::draw_layers() {
    auto *manager=animation;
    const int view=side+5;
    if (manager->cached!=view) {
        field_select_camera(0,side);
        if (field_fog_enabled) {
            field_flush(animation);
            field_fog_enabled=0;
            field_device_state(28,0);
        }
        manager->cached=view;
    }
    for (int layer=0;layer<6;++layer) draw_layer(layer);
    return 1;
}
extern "C" __declspec(dllexport) int __cdecl render_field_layer(DropView *field) {
    if (pause_state && (pause_state->flags&4)) return 1;
    return field->draw_layers();
}
int DropView::support_4f4c30() {
    animation->pool=side;
    auto *shot=support_40e0d0();
    visited=0;
    first[0]=first[1]=first[2]=first[3]=first[4]=first[5]=nullptr;
    last[0]=last[1]=last[2]=last[3]=last[4]=last[5]=nullptr;
    for (;shot;shot=next_shot()) {
        if (!pause_state || !(pause_state->flags&0x800)) {
            if ((shot->flags&0x100) && ((shot->state==2 && shot->end.current>=8) || shot->state==1)) {
                shot->test_contact(1);
            } else if (shot->support_4f55c0())continue;
        }
        if (!(shot->flags&0x200)) {
            const int layer=shot->layer;
            if (first[layer]) {
                if (last[layer])last[layer]->next=shot;
            } else first[layer]=shot;
            last[shot->layer]=shot;
            shot->next=nullptr;
        }
        ++visited;
        ++shot->end;
    }
    shots.cursor[shots.depth]=nullptr;
    if(shots.depth>0)--shots.depth;
    return 1;
}
__declspec(dllexport) int __cdecl support_4f4950(DropView *field) {
    if (pause_state && ((pause_state->flags | (pause_state->flags >> 2)) & 1))return 1;
    ++field->count;
    return field->support_4f4c30();
}
static_assert(__builtin_offsetof(DropView,first)==0x14 && __builtin_offsetof(DropView,visited)==0x44 &&
              __builtin_offsetof(DropView,available)==0x8156ac && __builtin_offsetof(DropView,count)==0x8156fc &&
              __builtin_offsetof(FieldShot,marker)==0x680 && __builtin_offsetof(FieldShot,next)==0x6b8 &&
              __builtin_offsetof(FieldShot,phase)==0xfd8 && __builtin_offsetof(FieldShot,duration)==0x105c &&
              __builtin_offsetof(FieldShot,count)==0x1070 && __builtin_offsetof(Object,integers)==0x460 &&
              __builtin_offsetof(Object,pos)==0x30 && __builtin_offsetof(Object,contact_flag)==0x4c6);

int DropView::emit_volley(const FieldVolley &v) {
    const float aim=owner->player->aim_from(v.origin);
    for (int row=0;row<v.rows;++row) {
        for (int column=0;column<v.columns;++column) {
            const int outcome=emit_one(v,column,row,aim);
            if (outcome==0)continue;
            if (outcome==1)goto done;
        }
    }
done:
    if (v.flags&0x20)notice.queue_at(v.cue,v.origin.x);
    return 0;
}
int DropView::emit_one(const FieldVolley &v,int column,int row,float aim) {
    auto *head=available.head.edges.next;
    if (!head)return 1;
    FieldShot *s=head->object;
    s->link.detach();
    shots.prepend(&s->link);
    s->side=side;
    s->owner=&drop_sides[side];
    start(s->born,1);start(s->active,1);
    float speed=v.first_speed;
    if (v.rows>1)speed-=(speed-v.last_speed)*float(row)/float(v.rows-1);
    s->size=speed;
    if (v.scale_speed && s->owner->profile->slow_shots)speed*=.85f;
    float angle=0.f;
    switch(v.mode) {
    case FieldVolley::AimedFan: case FieldVolley::FixedFan: {
        float fan;
        if (v.columns&1)fan=float((column+1)/2)*v.spacing;
        else fan=float(column/2)*v.spacing+v.spacing*.5f;
        fan+=0.f;
        if (column&1)fan*=-1.f;
        if (v.mode==FieldVolley::AimedFan)fan+=aim;
        angle=fan+v.direction;
        break;
    }
    case FieldVolley::AimedRing: case FieldVolley::FixedRing:
    case FieldVolley::AimedStagger: case FieldVolley::FixedStagger: {
        const float pi=3.1415927410125732f;
        float phase=(v.mode==FieldVolley::AimedRing || v.mode==FieldVolley::AimedStagger)?aim+0.f:0.f;
        if (v.mode>=FieldVolley::AimedStagger)phase=pi/float(v.columns)+phase;
        float arc=(2.f*pi)*float(column)/float(v.columns)+phase;
        angle=(float(row)*v.spacing+v.direction)+arc;
        break;
    }
    case FieldVolley::RandomFan: {
        angle=rng1.symmetric(v.spacing)+v.direction;
        break;
    }
    case FieldVolley::RandomSpeedRing: case FieldVolley::RandomFanSpeed: {
        if (v.mode==FieldVolley::RandomFanSpeed)angle=rng1.symmetric(v.spacing)+v.direction;
        speed=rng1.scaled(v.last_speed)+v.first_speed;
        if (v.mode==FieldVolley::RandomSpeedRing) {
            const float two_pi=6.2831854820251465f;
            float arc=(two_pi*float(column))/float(v.columns)+0.f;
            angle=(float(row)*v.spacing+v.direction)+arc;
        }
        break;
    }
    case FieldVolley::AimedStack: case FieldVolley::FixedStack: {
        const float arc=6.2831854820251465f*float(column)/float(v.columns);
        const bool odd=(v.rows&1)!=0;
        const int pair=odd?row+1:row;
        float spoke=float(pair/2)*v.spacing;
        if (!odd)spoke+=v.spacing*.5f;
        spoke+=arc;
        if (v.rows>1)speed=float(pair&0xfffe)*(v.last_speed-v.first_speed)/float(v.rows-1)+v.first_speed;
        if (row&1)spoke*=-1.f;
        if (v.mode==FieldVolley::AimedStack)spoke+=aim;
        angle=spoke+v.direction;
        break;
    }
    case FieldVolley::Ellipse: case FieldVolley::SineSpeed: {
        constexpr float pi=3.1415927410125732f;
        float arc=(2.f*pi)*float(column)/float(v.columns);
        if (v.mode==FieldVolley::Ellipse) {
            float x=float(runtime_cos(double(arc)))*v.first_speed;
            float y=float(runtime_sin(double(arc)))*v.last_speed;
            speed=float(runtime_sqrt(double(y*y+x*x)));
            angle=direction_atan(y,x)+v.direction;
        } else {
            arc+=pi/float(v.columns);
            angle=(arc+v.direction)+0.f;
            speed*=1.f-absolute_value(float(runtime_sin(double(arc))))*v.last_speed;
        }
        break;
    }
    default: break;
    }
    s->flight_speed=speed;
    s->heading.rate=Math::wrap(Math::wrap(angle+0.f));
    s->position=v.origin;
    if (v.radial_offset!=0.f) {
        Vec offset{};
        motion_polar(offset,s->heading.rate,v.radial_offset);
        s->position.x+=offset.x;s->position.y+=offset.y;
    }
    s->flags|=1;
    s->position.z=.1f;
    s->state=1;
    start(s->end);start(s->duration);
    s->cooldown=0;
    s->hit_scale=1.f;s->scale_interpolation.frames=0;
    if (spawn_safe_distance2>0.f) {
        const float dx=s->position.x-owner->player->position.x;
        const float dy=s->position.y-owner->player->position.y;
        if (spawn_safe_distance2>dy*dy+dx*dx) {s->support_4f4ee0();return -1;}
    }
    motion_polar(s->velocity,angle,speed);
    s->motion_bits=v.flags;
    const unsigned type=v.kind_and_color[0], color=v.kind_and_color[1];
    if (type>=48)Script::unsupported();
    s->theme=short(color);s->kind=short(type);
    s->flags=(s->flags&~0xcu)|2u;
    s->count=0;
    s->graze_interval=doubled?60:120;
    start(s->phase[0]);start(s->phase[1]);start(s->phase[2]);
    s->bonus=doubled?2:1;
    s->image.support_404cf0();
    s->image.callback=1;
    s->image.actor_data=s;
    const auto &spec=trajectory_set[type];
    items->support_4c19c0(&s->image,spec.animation);
    s->flags|=0x10;
    s->image.viewport=1;
    if (spec.trail) {
        Handle h;
        owner->view->items->support_4cb960(&h,owner->view->items->number,spec.trail,&s->position,0.f,-1,0,nullptr);
        s->trail=h;
    }
    s->style=0xffd08080;
    s->specification=&spec;
    switch (spec.impact_family) {
        case 0: s->effect=6+2*int(color);break;
        case 1: {
            static constexpr int loosely_spaced[]={6,10,14,18,22,26,30,36};
            if(color>=8)Script::unsupported();
            s->effect=loosely_spaced[color]; break;
        }
        case 2: s->effect=-1; break;
        case 3: s->effect=18; break;
        case 4: s->effect=8; break;
        case 5: break;
        case 6:
            if(color>=16)Script::unsupported();
            s->effect=spec.palette.rows[color].impact;
            s->style=spec.palette.rows[color].tint;
            break;
        case 7: s->effect=263;break;
        case 8: s->effect=266;break;
        case 9: s->effect=269;break;
        case 10:s->effect=278;break;
        default: break;
    }
    s->mode=0;s->layer=spec.layer;s->field_tag=v.field_tag;s->lifetime=5;
    s->hit_size={spec.radius,spec.radius};s->spawn_flags=v.flags;s->spawn_reserved=0;
    s->motion_bits=0;s->command_repeats=0;s->command_index=v.first_command;
    std::memcpy(s->directives.data(),v.commands.data(),v.commands.size()*sizeof(FieldDirective));
    if (s->command_index<0 || s->command_index>=24)Script::unsupported();
    const auto &first=s->directives[s->command_index];
    if (first.kind==2) {
        const short code=short(first.arguments[0]);
        if (code!=1)s->image.support_403fa0(7+code);
        s->state=2;
        s->position.x-=4.f*s->velocity.x;s->position.y-=4.f*s->velocity.y;s->position.z-=4.f*s->velocity.z;
        ++s->command_index;
    } else s->image.signal(2);
    s->start_directives();
    s->image.advance();
    return 0;
}

// Both sides own independent field instances. Destruction runs before the heap lock.
class ComponentStorage {
public:
    __declspec(dllexport) __declspec(noinline) void release_field(StageComponent *object);
};
extern "C" { ComponentStorage *field_storage; }
void ComponentStorage::release_field(StageComponent *object) {
    if (object) {
        object->~StageComponent();
        ScopedLock guard(allocation_guard);
        ::operator delete(object);
    }
}
extern "C" __declspec(dllexport) void __fastcall release_side_field(int side) {
    if (drop_sides[side].view) {
        field_storage->release_field(drop_sides[side].view);
        drop_sides[side].view=nullptr;
    }
}

namespace FieldJobs {
struct ScreenEffect; struct Disposable;
using Handler = int(__cdecl *)(void *);
struct Task;
struct LinkOwner;
struct ChainLink {
    Task *task;
    ChainLink *next, *prev;
    LinkOwner *owner;
    __declspec(noinline) void unlink();
    inline void detach();
    inline ChainLink *find(Task *value) {
        for (auto *p = this; p; p = p->next) {
            if (p->task == value) {
                return p;
            }
        }
        return nullptr;
    }
    inline void add_after(ChainLink *value) {
        if (next) {
            value->next = next;
            next->prev = value;
        }
        next = value;
        value->prev = this;
    }
};
struct LinkOwner {
    ChainLink head;
    ChainLink *tail;
    inline void erase(ChainLink *node);
};
static_assert(__builtin_offsetof(LinkOwner, tail) == 0x10);
struct Task {
    int priority;
    u32 flags;
    Handler update, on_add;
    int(__cdecl *auxiliary)(Disposable *);
    ChainLink link;
    void *argument;
    inline Task() {
        priority = 0;
        flags = 0;
        argument = nullptr;
        link.task = this;
        link.prev = nullptr;
        link.next = nullptr;
        link.owner = nullptr;
    }
};
// The two sentinels have the same link offsets as regular nodes.
struct Manager {
    Task update, draw;
    inline void remove_guarded(Task *);
    ChainLink *current;
    u32 paused;
    __declspec(dllexport) __declspec(noinline) void remove(Task *);
};
static_assert(sizeof(Task) == 0x28 && sizeof(Manager) == 0x58);
extern "C" { Manager *field_chain_manager; }
inline void ChainLink::detach() {
    if (next) {
        next->prev = prev;
    }
    if (prev) {
        prev->next = next;
    }
    next = nullptr;
    prev = nullptr;
    owner = nullptr;
}
inline void LinkOwner::erase(ChainLink *node) {
    if (tail == node) {
        tail = node->prev;
    }
    node->detach();
}
void ChainLink::unlink() {
    if (owner) {
        owner->erase(this);
    } else {
        detach();
    }
}
namespace Chain {
// Resource lifetime ends before the callback is attached.
inline Task *create() {
    debug_memory_resource resource;
    std::pmr::polymorphic_allocator<Task> pool(&resource);
    return pool.new_object<Task>();
}
__declspec(dllexport) __declspec(noinline) Task *__stdcall create_entry(Handler fn) {
    Task *e = create();
    e->flags |= 1;
    e->update = fn;
    e->on_add = nullptr;
    e->auxiliary = nullptr;
    return e;
}
inline int insert(Manager *manager, bool draw, Task *e, int priority) {
    int result = 0;
    if (e->on_add) {
        result = e->on_add(e->argument);
        e->on_add = nullptr;
    }
    acquire(chain_lock);
    e->priority = priority;
    // Equal priorities insert before existing tasks.
    auto *prev = draw ? &manager->draw.link : &manager->update.link;
    while (prev->next && prev->next->task->priority < priority) {
        prev = prev->next;
    }
    prev->add_after(&e->link);
    leave(&chain_lock);
    return result;
}
__declspec(dllexport) __declspec(noinline) int __stdcall insert_draw(Task *e, int priority) {
    return insert(field_chain_manager, true, e, priority);
}
__declspec(dllexport) __declspec(noinline) int __stdcall insert_update(Task *e, int priority) {
    return insert(field_chain_manager, false, e, priority);
}
} // namespace Chain
void Manager::remove(Task *e) {
    if (!e) {
        return;
    }
    ChainLink *item = update.link.find(e);
    if (!item) {
        item = draw.link.find(e);
    }
    if (!item) {
        return;
    }
    if (current == item) {
        current = item->next;
    }
    if (!item->prev) {
        return;
    }
    item->unlink();
    e->update = nullptr;
    if (e->flags & 1) {
        e->on_add = nullptr;
        e->auxiliary = nullptr;
        return_storage(e);
    }
}

}
// Post-load phase of 4F6470. start_loaded accepts the actual bank; file I/O belongs to the resource manager.
int DropView::start_loaded(int seat,Bank *bank) {
    items=bank;
    if(!items) return -1;
    drop_sides[seat].view=this;
    owner=&drop_sides[seat];
    side=seat;
    animation->pool=seat;
    current=storage.data();
    storage.back().state=5;
    auto *step=FieldJobs::Chain::create_entry(reinterpret_cast<FieldJobs::Handler>(&support_4f4950));
    step->flags &=~2u;
    step->argument=this;
    FieldJobs::Chain::insert_update(step,37);
    update_task=step;
    auto *draw=FieldJobs::Chain::create_entry(reinterpret_cast<FieldJobs::Handler>(&render_field_layer));
    draw->flags &=~2u;
    draw->argument=this;
    FieldJobs::Chain::insert_draw(draw,41);
    draw_task=draw;
    available.reset(nullptr); shots.reset(nullptr);
    fill_free_slots();
    return 0;
}

static_assert(__builtin_offsetof(Object,deferred)==0x55c && __builtin_offsetof(Object,position)==0x2c);
void Object::release_vm_storage() noexcept {
    if (buffer) return_storage(buffer);
    buffer=nullptr; size=0; handle.v=0; position=-1;
    if(deferred) for (;;) {}
}
void FieldJobs::Manager::remove_guarded(FieldJobs::Task *task) {
    if(task) {
        ScopedLock guard(chain_lock);
        remove(task);
    }
}
DropView::~DropView() {
    drop_sides[side].view=nullptr;
    FieldJobs::field_chain_manager->remove_guarded(update_task);
    FieldJobs::field_chain_manager->remove_guarded(draw_task);
    animation->invalidate_bank(animation->resources[7]);
    for (auto it=storage.rbegin();it!=storage.rend();++it) it->image.release_vm_storage();
}
void DropView::close(){this->~DropView();}

static_assert(__builtin_offsetof(CombatAssets,shared)==0x35fc &&
              __builtin_offsetof(CombatAssets,field_state)==0x360c);
static_assert(__builtin_offsetof(AttackStatus,time)==0x24 && __builtin_offsetof(AttackStatus,position)==0xac
  && __builtin_offsetof(AttackStatus,owner)==0xc0 && __builtin_offsetof(EnemyManager,keys)==0x54);
int AttackStatus::tick() {
    if (!(flags&1)) return 1;
    ++active_ticks;
    if (time.current>=60 && !(flags&0x200)) combat->field_state &= ~1u;
    if (time.current>=300 && !(flags&8)) {
        int decay=(base_value-base_value/3)/(deadline-300);
        progress=(progress-decay)/10*10;
    }
    time++;
    if (time.current>=120) {
        if (!(flags&4)) {
            if ((!(flags&0x100) && owner->player->position.y<96.f) || ((flags&0x100) && owner->player->position.y>448.f-96.f)) {
                for (int i=0;i<3;++i) animation->support_4cb830(icons[i],3);
                flags|=4;
            }
        } else if ((!(flags&0x100) && owner->player->position.y>128.f) || ((flags&0x100) && owner->player->position.y<448.f-128.f)) {
            for (int i=0;i<3;++i) animation->support_4cb830(icons[i],2);
            flags&=~4u;
        }
    }
    if (static_cast<EnemyManager *>(owner->focus_gate)->keys[0].get()) {
        const Vec &at=static_cast<EnemyManager *>(owner->focus_gate)->keys[0].get()->position;
        position+=(at-position)*.05f;
    }
    if (auto *sprite=animation->lookup(marker)) sprite->world=position;
    if ((flags&0x20) && owner->attack_mode->value!=1) flags&=~0x20u;
    return 1;
}
extern "C" __declspec(dllexport) int __cdecl attack_status_tick(AttackStatus *s){return s->tick();}
extern "C" __declspec(dllexport) int __cdecl attack_status_draw(AttackStatus *){return 1;}
int AttackStatus::attach(int seat) {
    side=seat;owner=&drop_sides[seat];drop_sides[seat].status=this;
    auto *step=FieldJobs::Chain::create_entry(reinterpret_cast<FieldJobs::Handler>(&attack_status_tick));
    step->flags&=~2u;step->argument=this;FieldJobs::Chain::insert_update(step,39);update_task=step;
    auto *draw=FieldJobs::Chain::create();
    draw->update=reinterpret_cast<FieldJobs::Handler>(&attack_status_draw);
    draw->on_add=nullptr; draw->auxiliary=nullptr; draw->argument=this;
    draw->flags=(draw->flags & ~2u)|1u;FieldJobs::Chain::insert_draw(draw,12);draw_task=draw;
    reset_clock(time);
    return 0;
}
AttackStatus::~AttackStatus(){
    icons[0].support_4cb3d0();
    icons[1].support_4cb3d0();
    icons[2].support_4cb3d0();
    FieldJobs::field_chain_manager->remove_guarded(update_task);
    FieldJobs::field_chain_manager->remove_guarded(draw_task);
}

void StageComponent::suspend_tasks() {
    if(update_task) update_task->flags|=2;
    if(draw_task) draw_task->flags|=2;
}
void StageComponent::resume_tasks() {
    if(update_task) update_task->flags&=~2u;
    if(draw_task) draw_task->flags&=~2u;
}
void AttackStatus::suspend_tasks() {
    if(update_task) update_task->flags|=2;
    if(draw_task) draw_task->flags|=2;
}

extern "C" __declspec(dllexport) void __fastcall release_card(int seat) {
    auto *card=drop_sides[seat].status;
    if(card) {
        card->~AttackStatus();
        return_storage(card);
    }
    drop_sides[seat].status=nullptr;
}
void TriggerRow::support_515200() {
    int i = 0;
    for (; i < owner->profile->used_slots(); ++i) {
        entries[i].support_4cb500(20);
        entries[i].support_4cb500(2);
    }
    if (drop_sides[index].attack_mode && drop_sides[index].attack_mode->value == 1 && i < 7) {
        entries[i].support_4cb500(7);
        ++i;
    }
    if (owner->profile->pending_slots() > 0 && i < 7) {
        entries[i].support_4cb500(2);
        entries[i].support_4cb500(17 + owner->profile->pending_slots());
        ++i;
    }
    for (; i < 7; ++i)
        entries[i].support_4cb500(3);
}

BombBaseInf::~BombBaseInf() {
    main.support_4cb3d0();
    emission.support_4cb3d0();
    side->attack_mode->phase=0;
    side->attack_mode->value=0;
    if(scene) scene->rows[side_index].support_515200();
}

AreaBomb *AreaBomb::release_storage(unsigned flags) {
    this->BombBaseInf::~BombBaseInf();
    if (flags & 1) ::operator delete(this,sizeof(AreaBomb));
    return this;
}
