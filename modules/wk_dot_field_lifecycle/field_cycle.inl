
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
        case 0x80:
            cooldown=item.arguments[0];
            break;
        case 0x100000:
            image.mode=item.arguments[0]==2?2:item.arguments[0]==1;
            break;
        case 0x20000000: {
            const float radius=item.values[0]<0.f ? trajectory_set[this->kind].radius : item.values[0];
            hit_size.x=hit_size.y=radius;
            break;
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
            Script::unsupported();
        }
        ++command_index;
    }
}
extern "C" double __cdecl runtime_sqrt(double);
bool FieldShot::apply_impulse(int slot,unsigned bit) {
    auto &phase=motion[slot];
    if (phase.elapsed.current>=phase.limit) {motion_bits&=~static_cast<unsigned __int64>(bit);return true;}
    flight_speed+=game_speed.rate*phase.acceleration;
    velocity+=phase.vector*game_speed.rate;
    if (absolute_value(velocity.x)>.0001f || absolute_value(velocity.y)>.0001f) {
        heading.rate=Math::wrap(direction_atan(velocity.y,velocity.x));
        flight_speed=float(runtime_sqrt(double(velocity.x*velocity.x + velocity.y*velocity.y)));
    }
    phase.elapsed++;
    return false;
}
int FieldShot::step_motion() {
    flags|=0x400;
    duration++;
    if (flags&8) {
        support_4f4ee0();
        return -1;
    }
    const float old_speed=game_speed.rate;
    if (state<1 || state>4 || (motion_bits & ~(13ull | (1ull<<21) | (1ull<<26) | (1ull<<32))))Script::unsupported();
    if (state==1 && !(flags&0x200))
        game_speed.rate=active.fraction*born.fraction;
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
            if (motion_bits&1ull) {
                auto &timer=motion[0].elapsed;
                if (timer.current<=16) {
                    const float extra=5.f-timer.fraction*5.f/16.f;
                    motion_polar(velocity,heading.rate,extra+flight_speed);
                    timer++;
                } else {
                    motion_bits ^= 1ull;
                    finished=true;
                }
            }
            if (motion_bits&4ull)finished=apply_impulse(1,4)||finished;
            if (motion_bits&(1ull<<21))finished=apply_impulse(10,1u<<21)||finished;
            if (motion_bits&8ull) {
                auto &turn=motion[2];
                if (turn.elapsed.current>=turn.limit) {
                    motion_bits &= ~8ull;
                    finished=true;
                } else {
                    heading.rate=Math::wrap(support_404320(heading.rate,turn.turn_rate*game_speed.rate));
                    flight_speed+=turn.acceleration*game_speed.rate;
                    motion_polar(velocity,heading.rate,flight_speed);
                    turn.elapsed++;
                }
            }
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
        if (lifetime <= 0) {
            const float half_width = sprite.w * hit_scale * .5f;
            const float half_height = sprite.h * hit_scale * .5f;
            if (position.x + half_width <= -148.f || position.x - half_width >= 148.f ||
                position.y + half_height <= -64.f || position.y - half_height >= 448.f) {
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
inline int FieldShot::f_4f55c0() {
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
int DropView::f_4f4c30() {
    animation->pool=side;
    auto *shot=support_40e0d0();
    visited=0;
    first[0]=first[1]=first[2]=first[3]=first[4]=first[5]=nullptr;
    last[0]=last[1]=last[2]=last[3]=last[4]=last[5]=nullptr;
    for (;shot;shot=next_shot()) {
        if (!pause_state || !(pause_state->flags&0x800)) {
            if ((shot->flags&0x100) && ((shot->state==2 && shot->end.current>=8) || shot->state==1)) {
                shot->test_contact(1);
            } else if (shot->f_4f55c0())continue;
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
__declspec(dllexport) int __cdecl f_4f4950(DropView *field) {
    if (pause_state && ((pause_state->flags | (pause_state->flags >> 2)) & 1))return 1;
    ++field->count;
    return field->f_4f4c30();
}
static_assert(__builtin_offsetof(DropView,first)==0x14 && __builtin_offsetof(DropView,visited)==0x44 &&
              __builtin_offsetof(DropView,available)==0x8156ac && __builtin_offsetof(DropView,count)==0x8156fc &&
              __builtin_offsetof(FieldShot,marker)==0x680 && __builtin_offsetof(FieldShot,next)==0x6b8 &&
              __builtin_offsetof(FieldShot,phase)==0xfd8 && __builtin_offsetof(FieldShot,duration)==0x105c &&
              __builtin_offsetof(FieldShot,count)==0x1070 && __builtin_offsetof(Object,integers)==0x460 &&
              __builtin_offsetof(Object,pos)==0x30 && __builtin_offsetof(Object,contact_flag)==0x4c6);
