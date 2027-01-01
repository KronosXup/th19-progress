inline unsigned create_region(ActorPool *owner, const Vec &origin, float radius) {
    return owner->create_circle(&origin, radius, 0.f, 1, 10).value;
}

int BombSanaeInf::update() {
    age++;
    auto *profile = side->profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=side->profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    auto &protected_time = pilot()->protection;
    if (!(protected_time.flags&1)) {
        protected_time.current=0;
        protected_time.fraction=0.f;
        protected_time.slot=0;
        protected_time.flags|=1;
    }
    auto *pool=animation;
    protected_time.current=40;
    protected_time.fraction=40.f;
    protected_time.previous=39;
    if (auto *o=pool->lookup(emission)) o->world=motion.position;
    const float radius=scale.support_402c30();
    const float height=second.support_402c30();
    if (auto *o=animation->lookup(main)) {
        o->stretch.x=radius;
        o->stretch.y=height;
    }
    if (auto *o=animation->lookup(main)) o->world=motion.position;
    extent=radius;
    side->view->erase_at(&motion.position,radius,0,99999,0);
    side->lasers->support_530c60(&motion.position,radius,0,1);
    unsigned key=create_region(side->actors,motion.position,radius);
    drop_sides[(key&0xf0000)!=0].actors->lookup(key)->flags|=0x10;
    return 0;
}

int BombSeiranInf::update() {
    age++;
    auto *profile = side->profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=side->profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    auto &protected_time = pilot()->protection;
    if (!(protected_time.flags&1)) {
        protected_time.current=0;
        protected_time.fraction=0.f;
        protected_time.slot=0;
        protected_time.flags|=1;
    }
    auto *pool=animation;
    protected_time.current=40;
    protected_time.fraction=40.f;
    protected_time.previous=39;
    if (auto *o=pool->lookup(emission)) o->world=side->player->position;
    const float radius=scale.support_402c30();
    const float height=second.support_402c30();
    auto *manager=animation;
    if (auto *o=manager->lookup(main)) {
        o->stretch.x=radius;
        o->stretch.y=height;
    }
    if (auto *o=manager->lookup(main)) o->world=motion.position;
    extent=radius;
    side->view->erase_at(&motion.position,radius,0,99999,0);
    side->lasers->support_530c60(&motion.position,radius,0,1);
    unsigned key=create_region(side->actors,motion.position,radius);
    drop_sides[(key&0xf0000)!=0].actors->lookup(key)->flags|=0x10;
    return 0;
}

int BombReimuInf::update() {
    age++;
    auto *profile = side->profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=side->profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    pilot()->protection.assign(40);
    auto *pool=animation;
    if (auto *o=pool->lookup(emission)) o->world=pilot()->position;
    const float radius=scale.support_402c30();
    const float height=second.support_402c30();
    if (auto *o=animation->lookup(main)) {
        o->stretch.x=radius;
        o->stretch.y=height;
    }
    motion.position=pilot()->position;
    if (auto *o=animation->lookup(main)) o->world=motion.position;
    extent=radius;
    side->view->erase_at(&motion.position,radius,0,99999,0);
    side->lasers->support_530c60(&motion.position,radius,0,1);
    unsigned key=create_region(side->actors,motion.position,radius);
    drop_sides[(key&0xf0000)!=0].actors->lookup(key)->flags|=0x10;
    return 0;
}

extern "C" __declspec(dllexport) BombBaseInf *construct_SanaeBomb(void *storage) { return ::new (storage) BombSanaeInf; }

extern "C" __declspec(dllexport) BombBaseInf *construct_SeiranBomb(void *storage) { return ::new (storage) BombSeiranInf; }

extern "C" __declspec(dllexport) BombBaseInf *construct_ReimuBomb(void *storage) { return ::new (storage) BombReimuInf; }

int BombSanaeInf::retire() {
    signal_main();
    destroy_object();
    return_bomb_storage(this);
    return 0;
}

int BombSeiranInf::retire() {
    signal_main();
    destroy_object();
    return_bomb_storage(this);
    return 0;
}

int BombReimuInf::retire() {
    signal_main();
    destroy_object();
    return_bomb_storage(this);
    return 0;
}

// The three original creation callbacks allocate the concrete object, erase its
// storage, construct it and invoke its own first-slot initialization for the seat.
template<class T> BombBaseInf* __cdecl create_bomb(int seat) {
    BombBaseInf* bomb;
    {
        debug_memory_resource memory;
        void *storage=memory.allocate(sizeof(T),alignof(T));
        clear_bytes(storage,0,sizeof(T));
        bomb=::new (storage) T;
    }
    if(bomb) bomb->begin(seat);
    return bomb;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombReimuInf>(int);
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombMarisaInf>(int);
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombSanaeInf>(int);
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombAunInf>(int);
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombSeiranInf>(int);
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombSakiInf>(int);

int BombToutetsuInf::retire(){signal_main();destroy_object();return_bomb_storage(this);return 0;}
int BombToutetsuInf::update(){
    pilot()->protection.assign(40);
    motion.tick_frame();
    age++;
    auto *profile = world().profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=world().profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    follow_pilot();
    const float radius=scale.support_402c30();
    if (auto *object=animation->lookup(main)) object->world=motion.position;
    if (auto *object=animation->lookup(main)) { object->stretch.x=radius; object->stretch.y=30.f; }
    motion.tick_frame();
    field_radius=radius;
    world().view->erase_at(&motion.position,radius,0,99999,0);
    world().lasers->support_530c60(&motion.position,field_radius,0,1);
    unsigned key=create_region(world().actors,motion.position,field_radius);
    drop_sides[(key&0xf0000)!=0].actors->lookup(key)->flags|=0x10;
    return 0;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombToutetsuInf>(int);

int BombOrinInf::retire(){signal_main();destroy_object();return_bomb_storage(this);return 0;}
int BombOrinInf::update(){
    motion.tick_frame();
    age++;
    auto *profile = side->profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=side->profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    if(age.current<60) motion.speed+=.05f;
    else if(motion.speed>0.f) motion.speed-=.035f;
    pilot()->protection.assign(40);
    if(auto *sprite=animation->lookup(emission))sprite->world=side->player->position;
    const float radius=scale.support_402c30();
    Manager *display=animation;
    if(auto *s=display->lookup(main)){s->stretch.x=radius;s->stretch.y=radius;}
    if(auto *s=display->lookup(main))s->world=motion.position;
    const float orientation=motion.heading;
    if(auto *s=display->lookup(main))s->set_rotation(orientation);
    extent=radius;
    Vec size(2.0f*radius,radius,0.f);
    side->view->erase_rect(&motion.position,&size,motion.heading,0,0);
    side->lasers->rectangle(&motion.position,&size,motion.heading,0,1);
    unsigned region=side->actors->rectangle(&motion.position,size.x,size.y,motion.heading,1,20).value;
    drop_sides[(region&0xf0000)!=0].actors->lookup(region)->flags|=0x10;
    return 0;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombOrinInf>(int);

int BombTsukasaInf::retire(){signal_main();destroy_object();return_bomb_storage(this);return 0;}
int BombTsukasaInf::update(){
    Clock &t=pilot()->protection;
    float &value=t.writable_fraction();
    t.current=40;t.previous=39;value=40.f;
    motion.tick_frame();
    age++;
    auto *profile = side->profile;
    profile->meter = charge.support_403250();
    profile->meter = bounds::clamp(profile->meter,0,2500);
    if (age.current>=duration) {
        if (age.current==duration) {
            animation->support_4cb830(emission,1);
            animation->support_4cb830(main,1);
            make_flash(1,15,6,6,0,103,side_index);
            stop_channel(49);
            notice.enqueue(44,0);
        }
        if (age.current>=duration+10) {
            auto *p=side->profile;
            p->reserve=bounds::clamp(p->reserve,0,2500);
            p->meter=p->reserve;
            p->meter=bounds::clamp(p->meter,0,2500);
            return 1;
        }
        return 0;
    }
    motion.position.y-=1.f;
    if(auto *sprite=animation->lookup(emission))sprite->world=side->player->position;
    const float radius=scale.support_402c30();
    if(auto *s=animation->lookup(main)){s->stretch.x=radius;s->stretch.y=radius;}
    if(auto *s=animation->lookup(main))s->world=motion.position;
    const float orientation=motion.heading;
    if(auto *s=animation->lookup(main))s->set_rotation(orientation);
    extent=radius;
    Vec size(4.0f*radius,radius,0.f);
    side->view->erase_rect(&motion.position,&size,motion.heading,0,0);
    side->lasers->rectangle(&motion.position,&size,motion.heading,0,1);
    unsigned region=side->actors->rectangle(&motion.position,size.x,size.y,motion.heading,1,20).value;
    drop_sides[(region&0xf0000)!=0].actors->lookup(region)->flags|=0x10;
    return 0;
}
template __declspec(dllexport) BombBaseInf* __cdecl create_bomb<BombTsukasaInf>(int);
