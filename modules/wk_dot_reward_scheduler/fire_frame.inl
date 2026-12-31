struct PlayerButtons {u8 before[0x29c];unsigned held;};
struct PlayerAssignment {u8 leading[0x2e30];int for_side[2];};
extern "C" {extern PlayerAssignment *assignment; extern PlayerButtons *button_sets[4];}
inline unsigned input_held(int pad,unsigned mask){return pad>=0 && button_sets[pad] ? button_sets[pad]->held&mask : 0;}
int AttackPool::support_54e930(){
    if(!context->alert->shot_latch && !context->role_meter->spawner->support_417210())return 0;
    return 1;
}
bool EXOwner::support_417210() const{return age.current>=0;}
int Profile::support_42fc70(){
    int numerator=power=bounds::clamp(power,0,400);
    int denominator=power_step=bounds::clamp(power_step,100,400);
    return numerator/denominator;
}
void AttackPool::support_430050(int n){a.assign(n);}
void Clock::support_415bf0(int amount){move(float(-amount));}
int AttackPool::support_54e490(){
    if(pause_state->flags&0x80000)return 0;
    const int input=assignment->for_side[side];
    if(input_held(input,1))unknown|=2;
    if(!static_cast<BombPilot*>(context->player)->focused){
        if(input_held(input,0x40)){
            if(direction.value>-pi*3.f/4.f)direction.increment((-pi*3.f/4.f-direction.value)*.08f);
        }else if(input_held(input,0x80)){
            if(direction.value<-pi/4.f)direction.increment((-pi/4.f-direction.value)*.08f);
        }else if(input_held(input,0x20)){
            direction.increment((-pi/2.f-direction.value)*.08f);
            if(heading_weight<1.f)heading_weight+=.05f;
        }else if(input_held(input,0x10)){
            direction.increment((-pi/2.f-direction.value)*.08f);
            if(heading_weight>-.3f)heading_weight-=.05f;
        }else direction.increment((-pi/2.f-direction.value)*.05f);
        if(!input_held(input,0x10)&&!input_held(input,0x20))heading_weight*=.9f;
    }
    if(context->player->state!=1||context->alert->shot_latch){
        shot_sequence=0;shot_flags=0;return 0;
    }
    if(context->role_meter->spawner->support_417210())return 0;
    if(a.current<0&&input_held(input,1)&&!(unknown&4)){
        if(b.current<0)b.set(0);
        support_430050(0);
    }
    if(a.current>=0){
        if(a.current!=a.previous){
            int group=context->profile->support_42fc70();
            support_54f990(a.current,b.current,group);
            int first=a.current,second=b.current;
            for(auto *node=context->watch->root.edges.next;node;node=node->edges.next)node->object->shot_tick(first,second);
        }
        if(a.current>=14){
            if(input_held(input,1)&&!(unknown&4))a.support_415bf0(14);
            else a.set(-1);
        }else a++;
    }
    if(b.current>=0){
        if(b.current>=119){
            if(input_held(input,1)&&!(unknown&4))b.support_415bf0(119);
            else b.set(-1);
        }else b++;
    }
    return 0;
}
int AttackPool::support_54f7c0(){
    unknown&=~2;
    if(!scene->overlay && drop_sides[0].focus_gate && drop_sides[0].focus_gate->shot_tick_enabled &&
       !(pause_state->flags&0x80) && c.current>=20 && ((~(context->player->action_flags>>2))&1) && !(context->player->action_flags&0xd0)) support_54e490();
    else {
        a.assign(-1);b.assign(-1);shot_sequence=0;shot_flags=0;
        stop_channel(30);stop_channel(55);
    }
    int count=0;
    for(auto *node=active.begin_scan();node;node=active.next_scan()){
        node->object->support_54df10();++count;
    }
    active.end_scan();unknown&=~1;reserved=count;c++;
    return 0;
}
