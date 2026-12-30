inline void disable_wave(Clock &age) {
    if(!(age.flags&1)) {
        age.current=0;
        age.fraction=0;
        age.slot=0;
        age.flags|=1;
    }
    age.current=-1;
    age.fraction=-1.f;
    age.previous=-2;
}
static_assert(sizeof(RegionRecipe)==0x78 && __builtin_offsetof(RoleMeter,position)==0x1d4);
struct EXWave : EXOwner {
    unsigned unknown;
    int group,boost,generated;
    __declspec(dllexport) int f_424000();
    __declspec(dllexport) int f_426ba0();
    __declspec(dllexport) int f_42cb50();
};
static_assert(__builtin_offsetof(EXWave,generated)==0xe0 && __builtin_offsetof(EXOwner,age)==0x88);
extern "C" { int level_index; }


extern "C" const int prices_saki[4]={100,90,90,80};
int EXWave::f_424000() {
    for(;;) {
        auto *meter=context->role_meter;
        level_index=bounds::clamp(level_index,0,99999);
        if(meter->charge<prices_saki[level_index])break;
        level_index=bounds::clamp(level_index,0,99999);
        meter->charge-=prices_saki[level_index];
        if(meter->count>=meter->cap)break;
        ++meter->count;
        ExSpawnArgs params;
        params.clear();
        params.side=side;
        params.source=context->role_meter->position;
        float v=float(rng1.next());
        params.destination.x=(v/(float(rng1.range)/2.f-1.f)-1.f)*128.f;
        v=float(rng1.next());
        params.destination.y=v/(float(rng1.range)-1.f)*32.f;
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if(age.current>=0) {
        if(!boost) {
            if(age.current<50)static_cast<ShootingPlayer *>(context->player)->shots.f_54f990(age.current,age.current,group);
            age++;
            if(age.current>60)disable_wave(age);
        } else {
            if(age.current<60)static_cast<ShootingPlayer *>(context->player)->shots.f_54f990(age.current,age.current,group);
            age++;
            if(age.current>70) {
                disable_wave(age);
                boost=0;
            }
        }
    }
    f_50d640();
    return 0;
}
extern "C" const int prices_suika[4]={100,90,90,80};
int EXWave::f_426ba0() {
    for(;;) {
        auto *meter=context->role_meter;
        level_index=bounds::clamp(level_index,0,99999);
        if(meter->charge<prices_suika[level_index])break;
        level_index=bounds::clamp(level_index,0,99999);
        meter->charge-=prices_suika[level_index];
        if(meter->count>=meter->cap)break;
        ++meter->count;
        ExSpawnArgs params;
        params.clear();
        params.side=side;
        params.source=context->role_meter->position;
        float v=float(rng1.next());
        params.destination.x=(v/(float(rng1.range)/2.f-1.f)-1.f)*128.f;
        v=float(rng1.next());
        params.destination.y=v/(float(rng1.range)-1.f)*32.f;
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if(age.current>=0) {
        if(!boost) {
            if(age.current<80)static_cast<ShootingPlayer *>(context->player)->shots.f_54f990(age.current,age.current,group);
            age++;
            if(age.current>90)disable_wave(age);
        } else {
            if(age.current<180)static_cast<ShootingPlayer *>(context->player)->shots.f_54f990(age.current,age.current,group);
            age++;
            if(age.current>190) {
                disable_wave(age);
                boost=0;
            }
        }
    }
    f_50d640();
    return 0;
}
extern "C" const int prices_pl17[4]={100,90,90,80};
int EXWave::f_42cb50() {
    for(;;) {
        auto *meter=context->role_meter;
        level_index=bounds::clamp(level_index,0,99999);
        if(meter->charge<prices_pl17[level_index])break;
        level_index=bounds::clamp(level_index,0,99999);
        meter->charge-=prices_pl17[level_index];
        if(meter->count>=meter->cap)break;
        ++meter->count;
        ExSpawnArgs params;
        params.clear();
        params.side=side;
        params.source=context->role_meter->position;
        float v=float(rng1.next());
        params.destination.x=(v/(float(rng1.range)/2.f-1.f)-1.f)*140.f;
        v=float(rng1.next());
        params.destination.y=v/(float(rng1.range)-1.f)*224.f;
        context->role_meter->spawner->generate(&params);
        ++generated;
    }
    if(age.current>=0) {
        if(!boost) {
            if(age.current<100)static_cast<ShootingPlayer *>(context->player)->shots.f_54f990(age.current,age.current,group);
            age++;
            if(age.current>110)disable_wave(age);
        } else {
            if(age.current<200)static_cast<ShootingPlayer *>(context->player)->shots.f_54f990(age.current,age.current,group);
            age++;
            if(age.current>210) {
                disable_wave(age);
                boost=0;
            }
        }
    }
    f_50d640();
    return 0;
}
