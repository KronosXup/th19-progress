extern "C" double role_square_root(double);
// The ECL result type matters: a few operand codes have different integer and floating meanings.
static inline float planar_distance(const Vec&at,const Vec&p){const float y=at.y-p.y,x=at.x-p.x;const float sum=x*x+y*y;return float(role_square_root(sum));}
unsigned ScriptRng::next(){ScopedLock locked(script_rng_lock);const unsigned long long product=static_cast<unsigned long long>(seed)*48271u;seed=static_cast<unsigned>(product%0x7fffffffu);last=seed;return last%range;}
float __vectorcall ScriptRng::unit(){return float(next())/(float(range)-1.f);}
float __vectorcall ScriptRng::symmetric(){return float(next())/(float(range)/2.f-1.f)-1.f;}
static int clamp_field(int &v,int low,int high){return v=std::clamp(v,low,high);}
float SideTime::angle_from_player(const Vec *source) const {const Vec &from=*source;const Vec &to=position;const float y=to.y-from.y,x=to.x-from.x;return (y==0.f&&x==0.f)?ecl_motion_pi/2.f:vector_bearing(y,x);}
static int count_live(ArrivalManager *mgr,unsigned flag){
    int n=0;for(auto *p=mgr->enemies.first_scan();p;p=mgr->enemies.advance_scan()){
      auto &a=p->item->enemy;
      if(flag ? (a.status_flags&flag)!=0 : ((a.render_flags&0x31)==0 && a.start_timer.current<=0))++n;
    }mgr->enemies.finish_scan();return n;
}
int StageBonus::bonus_value(){const int cap=script_bonus_max;return script_bonus_amount=std::clamp(script_bonus_amount,0,cap);}
int RoleStageState::stage_phase(){return bonus.spawn_group_number=std::clamp(bonus.spawn_group_number,0,99999);}
int RoleStageState::stage_time(){return spawn_rank_limit=std::clamp(spawn_rank_limit,0,999);}
int RoleStageState::stage_activity(){return script_stage_age=std::clamp(script_stage_age,-1,9999);}
int ScriptMeter::meter_rank(){return mode=std::clamp(mode,0,19);}
int ScriptMeter::meter_value(){return level=std::clamp(level,0,400);}
int ArrivalManager::manager_count(){return count_live(this,0);}
int SpawnContext::resolve_int(int id){
    const auto track=[&](){return side->manager->tracked(0);};
    switch(id){
    // Random values
    case -10000: return script_rng.next()&0x7fffffffu;
    case -9999: return script_rng.unit();
    case -9987: return script_rng.symmetric();
    // Actor and player positions
    case -9997: return enemy.world.pos.x;
    case -9996: return enemy.world.pos.y;
    case -9995: return enemy.controlled[0].pos.x;
    case -9994: return enemy.controlled[0].pos.y;
    case -9993: return enemy.controlled[1].pos.x;
    case -9992: return enemy.controlled[1].pos.y;
    case -9991: return side->time->position.x;
    case -9990: return side->time->position.y;
    case -9965: return side->time->position.x;
    case -9964: return side->time->position.y;
    case -9988: return enemy.contact_clock.current;
    case -9986: return (enemy.status_flags>>8)&1u;
    // Motion deltas, headings and velocities
    case -9977: return enemy.world.pos.x-enemy.previous_world.pos.x;
    case -9976: return enemy.world.pos.y-enemy.previous_world.pos.y;
    case -9975: return enemy.controlled[0].delta.x;
    case -9974: return enemy.controlled[0].delta.y;
    case -9973: return enemy.controlled[1].delta.x;
    case -9972: return enemy.controlled[1].delta.y;
    case -9971: return enemy.controlled[0].heading;
    case -9970: return enemy.controlled[1].heading;
    case -9958: return vector_bearing(enemy.world.delta.y,enemy.world.delta.x);
    case -9969: return enemy.controlled[0].speed;
    case -9968: return enemy.controlled[1].speed;
    case -9967: return enemy.controlled[0].radius;
    case -9966: return enemy.controlled[1].radius;
    // Target, score and attack configuration
    case -9963: return track()->enemy.world.pos.x;
    case -9962: return track()->enemy.world.pos.y;
    case -9961: return enemy.handles[0].f_4d0990()->identifier;
    case -9959: return enemy.spawn_group_index;
    case -9885: return role_stage.stage_phase();
    case -9957: return 1;
    case -9954: return enemy.spawn_parameter3;
    case -9953: return role_stage.stage_phase()==0;
    case -9952: return role_stage.stage_phase()==1;
    case -9951: return role_stage.stage_phase()==2;
    case -9950: return role_stage.stage_phase()==3;
    // Stage progress and enemy population
    case -9949: return side->manager->script_stage[0];
    case -9948: return side->manager->script_stage[1];
    case -9947: return side->manager->script_stage[2];
    case -9946: return side->manager->count;
    case -9908: return side->manager->manager_count();
    case -9889: {
        auto *manager=side->manager;
        auto first=[&](){
            if(manager->enemies.cursors[manager->enemies.level]){
                if(++manager->enemies.level>=4)manager->enemies.level=3;
            }
            auto *n=manager->enemies.head.next;
            if(n) manager->enemies.cursors[manager->enemies.level]=n->next;
            else manager->enemies.cursors[manager->enemies.level]=nullptr;
            return n;
        };
        auto step=[&](){auto *n=manager->enemies.cursors[manager->enemies.level];if(n)manager->enemies.cursors[manager->enemies.level]=n->next;return n;};
        int total=0;
        for(auto *node=first();node;node=step())if(node->item->enemy.status_flags&0x10000000)++total;
        manager->enemies.cursors[manager->enemies.level]=nullptr;if(manager->enemies.level>0)--manager->enemies.level;return total;
    }
    case -9945: return side->meter->meter_rank();
    case -9944: { const Vec &at=enemy.world.pos,&p=side->time->position;return planar_distance(at,p); }
    case -9931: return last_arrival;
    case -9930: return side->meter->meter_value();
    case -9927: return script_settings->mode==0 && script_special_flag!=0;
    // Tracked actor registers and movement
    case -9943: return track()?track()->enemy.spawn_inherited.integers[0]:0;
    case -9942: return track()?track()->enemy.spawn_inherited.integers[1]:0;
    case -9941: return track()?track()->enemy.spawn_inherited.integers[2]:0;
    case -9940: return track()?track()->enemy.spawn_inherited.integers[3]:0;
    case -9939: return track()?int(track()->enemy.spawn_inherited.floats[0]):0;
    case -9938: return track()?int(track()->enemy.spawn_inherited.floats[1]):0;
    case -9937: return track()?int(track()->enemy.spawn_inherited.floats[2]):0;
    case -9936: return track()?int(track()->enemy.spawn_inherited.floats[3]):0;
    case -9911: if(auto *tracked=track()){const Vec &velocity=track()->enemy.world.delta;return int(vector_bearing(velocity.y,velocity.x));}return 0;
    case -9910: if(track())return int(track()->enemy.controlled[0].speed);return 0;
    // Caller reference
    case -9909: return enemy.parent_id;
    // Inherited script registers
    case -9985: return enemy.spawn_inherited.integers[0];
    case -9984: return enemy.spawn_inherited.integers[1];
    case -9983: return enemy.spawn_inherited.integers[2];
    case -9982: return enemy.spawn_inherited.integers[3];
    case -9981: return enemy.spawn_inherited.floats[0];
    case -9980: return enemy.spawn_inherited.floats[1];
    case -9979: return enemy.spawn_inherited.floats[2];
    case -9978: return enemy.spawn_inherited.floats[3];
    case -9935: return enemy.spawn_inherited.floats[4];
    case -9934: return enemy.spawn_inherited.floats[5];
    case -9933: return enemy.spawn_inherited.floats[6];
    case -9932: return enemy.spawn_inherited.floats[7];
    // Stage variables and actor identity
    case -9926: return side->manager->script_integers[0];
    case -9925: return side->manager->script_integers[1];
    case -9924: return side->manager->script_integers[2];
    case -9923: return side->manager->script_integers[3];
    case -9922: return side->manager->script_floats[0];
    case -9921: return side->manager->script_floats[1];
    case -9920: return side->manager->script_floats[2];
    case -9919: return side->manager->script_floats[3];
    case -9918: return side->manager->script_floats[4];
    case -9917: return side->manager->script_floats[5];
    case -9916: return side->manager->script_floats[6];
    case -9915: return side->manager->script_floats[7];
    case -9914: return enemy.id;
    // Rank, special state and opponent field
    case -9907: return role_stage.stage_activity();
    case -9906: return (enemy.status_flags>>3)&1u;
    case -9905: return role_stage.stage_time();
    case -9904: return role_stage.script_alternate_score = std::clamp(role_stage.script_alternate_score,0,99999);
    case -9899: return -1;
    case -9898: return side->shot_visual->shot_mode;
    case -9896: return side->manager->script_timeout;
    case -9895: return script_globals[0];
    case -9894: return script_globals[1];
    case -9893: return script_globals[2];
    case -9892: return script_globals[3];
    case -9887: return side->manager->extended_values[0];
    case -9886: return side->manager->extended_values[1];
    case -9884: return arrival_sides[1-side_index].time->position.x;
    case -9883: return arrival_sides[1-side_index].time->position.y;
    case -9882: return side_index;
    default: return 0;
    }
}
float SpawnContext::resolve_float(int id){
    const auto track=[&](){return side->manager->tracked(0);};
    switch(id){
    // Random values
    case -10000: return script_rng.next()&0x7fffffffu;
    case -9999: return script_rng.unit();
    case -9987: return script_rng.symmetric();
    case -9998: return script_rng.symmetric()*ecl_motion_pi;
    // Actor and player positions
    case -9997: return enemy.world.pos.x;
    case -9996: return enemy.world.pos.y;
    case -9995: return enemy.controlled[0].script_x().f;
    case -9994: return enemy.controlled[0].pos.y;
    case -9993: return enemy.controlled[1].script_x().f;
    case -9992: return enemy.controlled[1].pos.y;
    case -9991: return side->time->position.x;
    case -9990: return side->time->position.y;
    case -9965: return side->time->position.x;
    case -9964: return side->time->position.y;
    case -9989: return side->time->angle_from_player(&enemy.world.pos);
    case -9988: return enemy.contact_clock.fraction;
    case -9986: return (enemy.status_flags>>8)&1u;
    // Inherited script registers
    case -9985: return enemy.spawn_inherited.integers[0];
    case -9984: return enemy.spawn_inherited.integers[1];
    case -9983: return enemy.spawn_inherited.integers[2];
    case -9982: return enemy.spawn_inherited.integers[3];
    case -9981: return enemy.spawn_inherited.floats[0];
    case -9980: return enemy.spawn_inherited.floats[1];
    case -9979: return enemy.spawn_inherited.floats[2];
    case -9978: return enemy.spawn_inherited.floats[3];
    case -9935: return enemy.spawn_inherited.floats[4];
    case -9934: return enemy.spawn_inherited.floats[5];
    case -9933: return enemy.spawn_inherited.floats[6];
    case -9932: return enemy.spawn_inherited.floats[7];
    // Tracked actor registers and movement
    case -9943: return track()?float(track()->enemy.spawn_inherited.integers[0]):0.f;
    case -9942: return track()?float(track()->enemy.spawn_inherited.integers[1]):0.f;
    case -9941: return track()?float(track()->enemy.spawn_inherited.integers[2]):0.f;
    case -9940: return track()?float(track()->enemy.spawn_inherited.integers[3]):0.f;
    case -9939: return track()?track()->enemy.spawn_inherited.floats[0]:0;
    case -9938: return track()?track()->enemy.spawn_inherited.floats[1]:0;
    case -9937: return track()?track()->enemy.spawn_inherited.floats[2]:0;
    case -9936: return track()?track()->enemy.spawn_inherited.floats[3]:0;
    case -9911: {float direction;if(track()){const Vec &velocity=track()->enemy.world.delta;direction=vector_bearing(velocity.y,velocity.x);}else direction=0.f;return direction;}
    case -9910: return track()?track()->enemy.controlled[0].speed:0.f;
    // Motion deltas, headings and velocities
    case -9977: return enemy.world.script_x().f-enemy.previous_world.script_x().f;
    case -9976: return enemy.world.pos.y-enemy.previous_world.pos.y;
    case -9975: return enemy.controlled[0].delta.x;
    case -9974: return enemy.controlled[0].delta.y;
    case -9973: return enemy.controlled[1].delta.x;
    case -9972: return enemy.controlled[1].delta.y;
    case -9971: return enemy.controlled[0].script_heading().f;
    case -9970: return enemy.controlled[1].script_heading().f;
    case -9958: return vector_bearing(enemy.world.delta.y,enemy.world.delta.x);
    case -9969: return enemy.controlled[0].speed;
    case -9968: return enemy.controlled[1].speed;
    case -9967: return enemy.controlled[0].radius;
    case -9966: return enemy.controlled[1].radius;
    // Target, score and attack configuration
    case -9963: return track()?track()->enemy.world.pos.x:0.f;
    case -9962: return track()?track()->enemy.world.pos.y:128.f;
    case -9960: return float(role_stage.bonus.bonus_value())/200.f;
    case -9959: return enemy.spawn_group_index;
    case -9885: return role_stage.stage_phase();
    case -9957: return 1;
    case -9956: return side->time->angle_from_player(&enemy.controlled[0].pos);
    case -9955: return side->time->angle_from_player(&enemy.controlled[1].pos);
    case -9954: return enemy.spawn_parameter3;
    case -9953: return role_stage.stage_phase()==0;
    case -9952: return role_stage.stage_phase()==1;
    case -9951: return role_stage.stage_phase()==2;
    case -9950: return role_stage.stage_phase()==3;
    // Stage progress and enemy population
    case -9949: return side->manager->script_stage[0];
    case -9948: return side->manager->script_stage[1];
    case -9947: return side->manager->script_stage[2];
    case -9946: return side->manager->count;
    case -9908: return side->manager->manager_count();
    case -9945: return side->meter->meter_rank();
    case -9944: { const Vec &at=enemy.world.pos,&p=side->time->position;return planar_distance(at,p); }
    case -9931: return last_arrival;
    case -9930: return side->meter->meter_value();
    case -9927: return static_cast<float>(float(script_settings->mode==0) && script_special_flag ? 1 : 0);
    // Caller reference
    case -9909: return enemy.parent_id;
    // Stage variables and actor identity
    case -9926: return side->manager->script_integers[0];
    case -9925: return side->manager->script_integers[1];
    case -9924: return side->manager->script_integers[2];
    case -9923: return side->manager->script_integers[3];
    case -9922: return side->manager->script_floats[0];
    case -9921: return side->manager->script_floats[1];
    case -9920: return side->manager->script_floats[2];
    case -9919: return side->manager->script_floats[3];
    case -9918: return side->manager->script_floats[4];
    case -9917: return side->manager->script_floats[5];
    case -9916: return side->manager->script_floats[6];
    case -9915: return side->manager->script_floats[7];
    case -9914: return enemy.id;
    // Rank, special state and opponent field
    case -9907: return role_stage.stage_activity();
    case -9906: return (enemy.status_flags>>3)&1u;
    case -9905: return role_stage.stage_time();
    case -9899: return -1;
    case -9898: return side->shot_visual->shot_mode;
    case -9888: {auto &m=*arrival_sides[1-side_index].meter;const int cap=m.maximum;return float(m.amount=std::clamp(m.amount,0,cap))/200.f;}
    case -9887: return side->manager->extended_values[0];
    case -9886: return side->manager->extended_values[1];
    case -9884: return arrival_sides[1-side_index].time->position.x;
    case -9883: return arrival_sides[1-side_index].time->position.y;
    case -9882: return side_index;
    default: return 0;
    }
}
